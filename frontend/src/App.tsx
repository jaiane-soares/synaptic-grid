import { useEffect, useState } from "react";

type Health = {
  status: string;
  project: string;
};

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8001/api/health")
      .then((response) => {
        if (!response.ok) throw new Error("API indisponivel");
        return response.json();
      })
      .then(setHealth)
      .catch(() => setHealth(null));
  }, []);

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
        <canvas
          aria-label="Area de visualizacao da cidade"
          className="city-canvas"
        />
        <aside className="control-panel">
          <p className="panel-label">Sistema</p>
          <h2>Inicializacao concluida</h2>
          <p>
            O backend e o frontend estao preparados para receber o motor de
            simulacao, o NEAT e o renderer isometrico.
          </p>
        </aside>
      </section>
    </main>
  );
}
