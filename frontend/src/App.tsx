import { useEffect, useRef, useState } from "react";
import { CityRenderer } from "./simulation/CityRenderer";
import type { CameraState } from "./simulation/camera";
import type {
  BenchmarkStatus,
  SimulationStatus,
  TrainingStatus,
} from "./types/simulation";

const API_URL = "http://127.0.0.1:8001";

type Health = {
  status: string;
  project: string;
};

export default function App() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [health, setHealth] = useState<Health | null>(null);
  const [status, setStatus] = useState<SimulationStatus | null>(null);
  const [training, setTraining] = useState<TrainingStatus | null>(null);
  const [trainingError, setTrainingError] = useState<string | null>(null);
  const [benchmark, setBenchmark] = useState<BenchmarkStatus | null>(null);
  const [benchmarkError, setBenchmarkError] = useState<string | null>(null);
  const [benchmarkRunning, setBenchmarkRunning] = useState(false);
  const [generations, setGenerations] = useState(10);
  const [scenario, setScenario] = useState<"light" | "moderate" | "heavy">("moderate");
  const [analytics, setAnalytics] = useState(true);
  const [camera, setCamera] = useState<CameraState>({
    zoom: 1,
    offsetX: 0,
    offsetY: 20,
  });
  const rendererRef = useRef<CityRenderer | null>(null);
  if (!rendererRef.current) rendererRef.current = new CityRenderer();
  const renderOptionsRef = useRef({ camera, analytics, status });
  renderOptionsRef.current = { camera, analytics, status };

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
        const response = await fetch(`${API_URL}/api/training/status`);
        if (!response.ok) return;
        const payload = await response.json();
        if (active) setTraining(payload);
      } catch {
        if (active) setTraining(null);
      }
    };
    refresh();
    const interval = window.setInterval(refresh, 1000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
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
    const renderer = rendererRef.current;
    if (!canvas || !renderer) return;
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
        renderer.draw(
          context,
          canvas.clientWidth,
          canvas.clientHeight,
          renderOptionsRef.current,
        );
      }
      animationFrame = requestAnimationFrame(render);
    };
    render();

    return () => {
      observer.disconnect();
      cancelAnimationFrame(animationFrame);
    };
  }, []);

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

  const startTraining = async () => {
    setTrainingError(null);
    try {
      const response = await fetch(
        `${API_URL}/api/training/start?generations=${generations}&scenario=${scenario}&seed=1`,
        { method: "POST" },
      );
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail ?? "Nao foi possivel iniciar o treino");
      }
      setTraining(payload);
    } catch (error) {
      setTrainingError(error instanceof Error ? error.message : "Falha ao iniciar o treino");
    }
  };

  const stopTraining = async () => {
    setTrainingError(null);
    try {
      const response = await fetch(`${API_URL}/api/training/stop`, { method: "POST" });
      if (!response.ok) throw new Error("Nao foi possivel parar o treino");
      setTraining(await response.json());
    } catch (error) {
      setTrainingError(error instanceof Error ? error.message : "Falha ao parar o treino");
    }
  };

  const runBenchmark = async () => {
    setBenchmarkError(null);
    setBenchmarkRunning(true);
    try {
      const response = await fetch(
        `${API_URL}/api/benchmarks/run?scenario=${scenario}&seed=1`,
        { method: "POST" },
      );
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail ?? "Nao foi possivel executar o benchmark");
      }
      setBenchmark(payload);
    } catch (error) {
      setBenchmarkError(
        error instanceof Error ? error.message : "Falha ao executar o benchmark",
      );
    } finally {
      setBenchmarkRunning(false);
    }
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
            <div><dt>Veiculos</dt><dd>{status?.vehicle_count ?? 0}</dd></div>
            <div><dt>Parados</dt><dd>{status?.stopped_count ?? 0}</dd></div>
            <div><dt>Espera media</dt><dd>{status?.average_wait?.toFixed(1) ?? "0.0"} s</dd></div>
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

          <section className="training-panel">
            <p className="panel-label">Treinamento NEAT</p>
            <div className="training-config">
              <label>
                Geracoes
                <input
                  type="number"
                  min={1}
                  max={100}
                  value={generations}
                  onChange={(event) =>
                    setGenerations(Math.max(1, Math.min(100, Number(event.target.value) || 1)))
                  }
                  disabled={training?.running}
                />
              </label>
              <label>
                Trafego
                <select
                  value={scenario}
                  onChange={(event) => {
                    const value = event.target.value;
                    if (value === "light" || value === "moderate" || value === "heavy") {
                      setScenario(value);
                    }
                  }}
                  disabled={training?.running}
                >
                  <option value="light">Leve</option>
                  <option value="moderate">Moderado</option>
                  <option value="heavy">Intenso</option>
                </select>
              </label>
            </div>
            <div className="training-actions">
              <button onClick={startTraining} disabled={training?.running}>
                Treinar
              </button>
              <button onClick={stopTraining} disabled={!training?.running}>
                Parar
              </button>
            </div>
            <dl className="training-metrics">
              <div>
                <dt>Estado</dt>
                <dd>
                  {training?.stop_requested
                    ? "Parando"
                    : training?.running
                      ? "Executando"
                      : "Parado"}
                </dd>
              </div>
              <div>
                <dt>Geracao</dt>
                <dd>{training?.generation ?? 0}/{training?.target_generations ?? 0}</dd>
              </div>
              <div>
                <dt>Melhor fitness</dt>
                <dd>{training?.best_fitness?.toFixed(2) ?? "--"}</dd>
              </div>
              <div>
                <dt>Media fitness</dt>
                <dd>{training?.mean_fitness?.toFixed(2) ?? "--"}</dd>
              </div>
              <div><dt>Especies</dt><dd>{training?.species ?? 0}</dd></div>
              <div><dt>Populacao</dt><dd>{training?.population_size ?? 0}</dd></div>
            </dl>
            {(trainingError || training?.error) && (
              <p className="training-error" role="alert">
                {trainingError ?? training?.error}
              </p>
            )}
          </section>

          <section className="benchmark-panel">
            <p className="panel-label">Comparacao de estrategias</p>
            <button
              className="benchmark-run"
              onClick={runBenchmark}
              disabled={
                benchmarkRunning ||
                training?.running === true ||
                training?.best_fitness == null
              }
            >
              {benchmarkRunning ? "Executando..." : "Executar benchmark"}
            </button>
            {training?.best_fitness == null && (
              <p className="benchmark-hint">Treine uma geracao NEAT antes de comparar.</p>
            )}
            {benchmarkError && (
              <p className="training-error" role="alert">{benchmarkError}</p>
            )}
            {benchmark && (
              <div className="benchmark-results" aria-live="polite">
                <p className="benchmark-meta">
                  Trafego {benchmark.scenario} · {benchmark.steps} passos
                </p>
                {benchmark.results.map((result) => (
                  <dl className="benchmark-result" key={result.strategy}>
                    <dt>{result.strategy}</dt>
                    <dd>
                      Atendidos {result.served_count}/{result.initial_vehicles}
                      {" · "}{result.served_percentage.toFixed(1)}%
                    </dd>
                    <dd>
                      Espera media {result.average_wait_per_vehicle.toFixed(1)} s
                    </dd>
                    <dd>
                      Vazao {result.throughput_per_minute.toFixed(1)} veic/min
                    </dd>
                  </dl>
                ))}
              </div>
            )}
          </section>
        </aside>
      </section>
    </main>
  );
}
