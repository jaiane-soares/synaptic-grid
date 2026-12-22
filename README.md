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
cd backend
py -3.12 -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install -e .
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Em outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

## Desenvolvimento

Para verificar o frontend:

```powershell
cd frontend
npm run check
```

Para verificar o backend:

```powershell
cd backend
. .\.venv\Scripts\Activate.ps1
pytest -q
```

## Proximas fases

1. Motor de simulacao 3x3 (concluido).
2. Renderer isometrico em Canvas (concluido).
3. Integração NEAT-Python.
4. Benchmarks fixed-time, rule-based e NEAT.
5. Persistencia, testes e visualizacao completa.

## Motor de simulacao

O backend inicial possui uma grade de 3x3 cruzamentos, semaforos com verde,
amarelo e tempo de seguranca, veiculos e geracao deterministica de trafego.

```powershell
cd backend
. .\.venv\Scripts\Activate.ps1
pytest -q
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Endpoints principais:

- `GET /api/simulation/status`
- `POST /api/simulation/start`
- `POST /api/simulation/pause`
- `POST /api/simulation/reset?scenario=light&seed=42`
- `POST /api/simulation/speed?speed=2`

Os cenarios disponiveis sao `light`, `moderate` e `heavy`. A mesma seed gera
o mesmo conjunto inicial de veiculos.

## Visualizacao isometrica

A tela principal usa HTML Canvas 2D com arquitetura em camadas:

- `CityRenderer`: composição da cena.
- `BuildingRenderer`: edifícios com fachadas laterais e telhados.
- `EnvironmentRenderer`: vegetação urbana.
- `TrafficLightRenderer`: estados reais dos semáforos.
- `AnalyticsOverlay`: indicadores visuais dos cruzamentos.
- `camera.ts`: projeção isométrica e controle de câmera.

Com o backend ativo, iniciar a interface:

```powershell
cd frontend
npm run dev
npm run build
```

O frontend consome `/api/simulation/status`, inicia, pausa e reinicia pela API,
avança os passos da simulação e envia a velocidade selecionada. O zoom e a
centralização da câmera são controlados diretamente pela interface.

