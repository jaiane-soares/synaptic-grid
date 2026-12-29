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
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Se preferir ativar o ambiente virtual no PowerShell e o Windows bloquear scripts,
use este comando no mesmo terminal antes da ativação. Ele vale apenas para o
processo atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
. .\.venv\Scripts\Activate.ps1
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
.\.venv\Scripts\python.exe -m pytest -q
```

## Proximas fases

1. Motor de simulacao 3x3 (concluido).
2. Renderer isometrico em Canvas (concluido).
3. Integração NEAT-Python (treinamento evolutivo implementado).
4. Benchmarks fixed-time, rule-based e NEAT (implementado).
5. Persistencia dos resultados em SQLite (implementada); refinamentos finais da visualizacao.

## Motor de simulacao

O backend inicial possui uma grade de 3x3 cruzamentos, semaforos com verde,
amarelo e tempo de seguranca, veiculos e geracao deterministica de trafego.

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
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

## Treinamento NEAT

O backend usa NEAT-Python para evoluir redes reais com oito entradas normalizadas
e duas saídas de preferência de fase. A função de fitness recompensa veículos
atendidos e penaliza o tempo total de espera e os veículos restantes:

```text
fitness = atendidos * 10 - espera_total * 2 - veiculos_restantes * 3
```

Inicie o backend e o frontend e use o painel **Treinamento NEAT**, ou a API:

```powershell
Invoke-RestMethod -Method Post "http://127.0.0.1:8001/api/training/start?generations=3&scenario=light&seed=7"
Invoke-RestMethod "http://127.0.0.1:8001/api/training/status"
Invoke-RestMethod -Method Post "http://127.0.0.1:8001/api/training/stop"
```

O status inclui geração, melhor e médio fitness, espécies, tamanho da população
e histórico por geração. Parar o treinamento conclui a geração que já está
sendo avaliada. O melhor genoma é salvo localmente em
`backend/data/best_genome.pkl`.

## Benchmark de estratégias

Treine pelo menos uma geração na sessão atual do backend e compare os controladores
com o mesmo cenário, seed e duração:

```powershell
Invoke-RestMethod -Method Post "http://127.0.0.1:8001/api/benchmarks/run?scenario=moderate&seed=1&steps=1200&dt=0.1"
```

O benchmark retorna veículos atendidos, veículos restantes, percentual atendido,
espera total e média por veículo, vazão por minuto e fitness para fixed-time,
rule-based e NEAT. A interface também permite executar a comparação após o treino.
O genoma disponível para benchmark é o melhor treinado na sessão atual do backend.

## Histórico de experimentos

Depois de treinar uma rede NEAT, informe um nome no painel **Experimentos e
comparação** e escolha **Executar e salvar**. O servidor executa as três
estratégias e grava o experimento no SQLite local (`backend/data/experiments.sqlite3`),
incluindo cenário, seed, duração, métricas do treinamento, ID do genoma e
resultados medidos. Os experimentos salvos continuam disponíveis após reiniciar
o backend.

Também é possível consultar o histórico e um registro específico pela API:

```powershell
Invoke-RestMethod "http://127.0.0.1:8001/api/experiments?limit=20"
Invoke-RestMethod "http://127.0.0.1:8001/api/experiments/<id>"
```

