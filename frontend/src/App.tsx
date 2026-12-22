import { useEffect, useRef, useState } from "react";
import { CityRenderer } from "./simulation/CityRenderer";
import type { CameraState } from "./simulation/camera";
import type { SimulationStatus } from "./types/simulation";

const API_URL = "http://127.0.0.1:8001";

type Health = {
  status: string;
  project: string;
};

export default function App() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [health, setHealth] = useState<Health | null>(null);
  const [status, setStatus] = useState<SimulationStatus | null>(null);
  const [analytics, setAnalytics] = useState(true);
  const [camera, setCamera] = useState<CameraState>({
    zoom: 1,
    offsetX: 0,
    offsetY: 20,
  });

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((response) => {
        if (!response.ok) throw new Error("API indisponivel");
        return response.json();
      })
      .then(setHealth)
      .catch(() => setHealth(null));
  }, []);

  useEffect(() => {
    let active = true;
    const refresh = async () => {
      try {
        const response = await fetch(`${API_URL}/api/simulation/status`);
        if (!response.ok) return;
        const payload = await response.json();
        if (active) setStatus(payload);
      } catch {
        if (active) setStatus(null);
      }
    };
    refresh();
    const interval = window.setInterval(refresh, 250);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const renderer = new CityRenderer();
    let animationFrame = 0;
    const resize = () => {
      const bounds = canvas.getBoundingClientRect();
      const pixelRatio = window.devicePixelRatio || 1;
      canvas.width = Math.floor(bounds.width * pixelRatio);
      canvas.height = Math.floor(bounds.height * pixelRatio);
      const context = canvas.getContext("2d");
      if (!context) return;
      context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    };
    resize();

    const observer = new ResizeObserver(resize);
    observer.observe(canvas);

    const render = () => {
      const context = canvas.getContext("2d");
      if (context) {
        renderer.draw(context, canvas.clientWidth, canvas.clientHeight, {
          camera,
          analytics,
          status,
        });
      }
      animationFrame = requestAnimationFrame(render);
    };
    render();

    return () => {
      observer.disconnect();
      cancelAnimationFrame(animationFrame);
    };
  }, [camera, analytics, status]);

  useEffect(() => {
    if (!status?.running) return;
    const interval = window.setInterval(() => {
      fetch(`${API_URL}/api/simulation/step?dt=0.1`, { method: "POST" }).catch(() => undefined);
    }, 100);
    return () => window.clearInterval(interval);
  }, [status?.running]);

  const sendControl = async (path: string, method = "POST") => {
    await fetch(`${API_URL}${path}`, { method }).catch(() => undefined);
  };

  const changeZoom = (delta: number) => {
    setCamera((current) => ({
      ...current,
      zoom: Math.max(0.65, Math.min(1.8, current.zoom + delta)),
    }));
  };

  const setSpeed = async (speed: number) => {
    await sendControl(`/api/simulation/speed?speed=${speed}`);
  };

  return (
    <main className="shell">
      <header>
        <div>
          <p className="eyebrow">Laboratorio urbano inteligente</p>
          <h1>NEAT CITY</h1>
        </div>
        <span className={health ? "status online" : "status"}>
          {health ? "API conectada" : "Aguardando API"}
        </span>
      </header>

      <section className="workspace">
        <div className="canvas-shell">
          <canvas
            ref={canvasRef}
            aria-label="Area isometrica da cidade"
            className="city-canvas"
          />
          <div className="camera-controls" aria-label="Controles da camera">
            <button onClick={() => changeZoom(0.1)} title="Aumentar zoom">+</button>
            <button onClick={() => changeZoom(-0.1)} title="Reduzir zoom">-</button>
            <button
              onClick={() => setCamera({ zoom: 1, offsetX: 0, offsetY: 20 })}
              title="Centralizar cidade"
            >
              Centralizar
            </button>
          </div>
          <button
            className={analytics ? "analytics-toggle active" : "analytics-toggle"}
            onClick={() => setAnalytics((current) => !current)}
          >
            Camada analitica
          </button>
        </div>

        <aside className="control-panel">
          <p className="panel-label">Sistema</p>
          <h2>{status?.running ? "Simulacao ativa" : "Simulacao pausada"}</h2>

          <dl className="metrics">
            <div><dt>Veiculos</dt><dd>{status?.vehicleCount ?? 0}</dd></div>
            <div><dt>Parados</dt><dd>{status?.stoppedCount ?? 0}</dd></div>
            <div><dt>Espera media</dt><dd>{status?.averageWait?.toFixed(1) ?? "0.0"} s</dd></div>
            <div><dt>Tempo</dt><dd>{status?.elapsed?.toFixed(1) ?? "0.0"} s</dd></div>
          </dl>

          <div className="simulation-actions">
            <button onClick={() => sendControl("/api/simulation/start")}>Iniciar</button>
            <button onClick={() => sendControl("/api/simulation/pause")}>Pausar</button>
            <button onClick={() => sendControl("/api/simulation/reset?scenario=moderate&seed=1")}>
              Reiniciar
            </button>
          </div>

          <p className="panel-label">Velocidade</p>
          <div className="speed-actions">
            {[0.5, 1, 2, 4].map((speed) => (
              <button
                key={speed}
                className={status?.speed === speed ? "active" : ""}
                onClick={() => setSpeed(speed)}
              >
                {speed}x
              </button>
            ))}
          </div>
        </aside>
      </section>
    </main>
  );
}
