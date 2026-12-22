# NEAT City

Laboratorio visual de simulacao urbana onde redes neurais evoluem por NEAT para controlar semaforos e reduzir congestionamentos.

## Arquitetura inicial

- `backend/`: API FastAPI, motor de simulacao, motor NEAT e benchmarks.
- `frontend/`: interface React/TypeScript com canvas isometrico e dashboards.
- `experiments/`: resultados exportaveis e melhores genomas.
- `docs/`: arquitetura, design e documentacao operacional.

## Requisitos

- Python 3.12+
- Node.js 20+

## Primeira execucao

```powershell
cd C:\Users\jaian\neat-city\backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Em outro terminal:

```powershell
cd C:\Users\jaian\neat-city\frontend
npm install
npm run dev
```

## Proximas fases

1. Motor de simulacao 3x3.
2. Renderer isometrico em Canvas.
3. Integração NEAT-Python.
4. Benchmarks fixed-time, rule-based e NEAT.
5. Persistencia, testes e visualizacao completa.

