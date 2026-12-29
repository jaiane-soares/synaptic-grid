# NEAT CITY
## Documento de instruções para desenvolvimento autônomo

**Projeto:** NEAT City: Intelligent Traffic Evolution  
**Categoria:** Artificial Intelligence Engineering / Neuroevolution / Smart Cities  
**Objetivo:** Desenvolver uma plataforma visual de simulação urbana na qual redes neurais artificiais evoluem por meio do algoritmo NEAT para aprender a controlar semáforos e otimizar o fluxo de trânsito.

---

# 1. VISÃO GERAL DO PROJETO

Você será responsável por projetar, desenvolver, testar e concluir o NEAT City.

O NEAT City não deve ser apenas uma demonstração de algoritmo ou um jogo. Ele deve ser um laboratório visual de inteligência artificial, no qual seja possível observar redes neurais evoluindo e desenvolvendo estratégias de controle de tráfego urbano.

O sistema deverá simular uma cidade com:

- Ruas e avenidas.
- Cruzamentos.
- Semáforos.
- Veículos com diferentes comportamentos.
- Congestionamentos.
- Fluxo variável de veículos.
- Diferentes condições de tráfego.
- Uma população de redes neurais responsáveis pelas decisões dos semáforos.

O algoritmo NEAT deverá evoluir progressivamente para encontrar estratégias de controle capazes de reduzir congestionamentos, tempo de espera e atrasos.

**Princípio fundamental:** o projeto precisa ter uma inteligência artificial funcional por trás da simulação. Não é permitido simular artificialmente a evolução apenas para produzir gráficos ou animações.

# 2. OBJETIVOS PRINCIPAIS

O projeto deverá cumprir cinco objetivos:

1. Implementar uma simulação urbana funcional.
2. Implementar o algoritmo NEAT para controle inteligente dos semáforos.
3. Permitir treinamento e avaliação de diferentes gerações.
4. Apresentar visualmente o comportamento da cidade em tempo real.
5. Comparar os resultados da inteligência artificial com estratégias tradicionais de controle de tráfego.

Ao final, deverá ser possível visualizar uma cidade funcionando, iniciar o treinamento, observar a evolução das gerações e executar a melhor rede neural encontrada.

# 3. STACK TECNOLÓGICA

Utilize as seguintes tecnologias como padrão inicial.

## Backend e inteligência artificial

- Python 3.12 ou superior.
- NEAT-Python.
- NumPy.
- FastAPI.
- Pydantic.
- WebSocket para comunicação em tempo real.
- Pytest para testes automatizados.

## Frontend

- React.
- TypeScript.
- Vite.
- HTML Canvas ou uma solução equivalente para renderização da cidade.
- CSS moderno.
- Recharts para gráficos e visualização dos indicadores.

## Persistência

- SQLite inicialmente.
- Arquivos JSON para configurações e resultados exportáveis.
- Persistência dos melhores genomas e histórico de treinamento.

Evite adicionar tecnologias desnecessárias. A prioridade é ter uma arquitetura compreensível, modular e funcional.

# 4. ARQUITETURA DO SISTEMA

Separe a aplicação em três grandes responsabilidades.

### 4.1 Simulation Engine

Responsável pelo ambiente urbano.

Deve controlar:

- Geração de veículos.
- Movimentação dos veículos.
- Rotas.
- Cruzamentos.
- Semáforos.
- Colisões.
- Filas de veículos.
- Tempo de espera.
- Eventos da simulação.

O motor de simulação não deve depender diretamente do React ou da interface gráfica.

### 4.2 NEAT Engine

Responsável pela evolução das redes neurais.

Deve controlar:

- Criação da população inicial.
- Configuração das redes neurais.
- Avaliação de fitness.
- Seleção de indivíduos.
- Mutação.
- Reprodução.
- Especiação.
- Evolução das gerações.
- Salvamento dos melhores genomas.

O algoritmo deverá utilizar a implementação real do NEAT-Python.

### 4.3 Visualization Engine

Responsável por apresentar os dados e a simulação visualmente.

Deve receber informações do backend e representar:

- Estado dos semáforos.
- Movimentação dos veículos.
- Filas nos cruzamentos.
- Congestionamentos.
- Evolução das gerações.
- Indicadores de desempenho.

A visualização não poderá ser responsável por determinar as decisões da IA.

# 5. SIMULAÇÃO DA CIDADE

## 5.1 Estrutura urbana

Implemente inicialmente uma cidade em grade 3x3 de cruzamentos.

A cidade deverá possuir:

- Nove cruzamentos.
- Ruas horizontais e verticais.
- Faixas de tráfego.
- Veículos em circulação.
- Semáforos em cada cruzamento.
- Entradas e saídas da cidade.

A arquitetura deverá permitir aumentar posteriormente a quantidade de cruzamentos.

A representação deverá ser bidimensional, com perspectiva superior (top-down).

## 5.2 Veículos

Implemente veículos com movimentação individual.

Cada veículo deverá possuir:

- Identificador.
- Posição.
- Velocidade.
- Direção.
- Destino.
- Rota.
- Tempo de espera.
- Estado atual.

Os veículos deverão respeitar:

- Semáforos.
- Distância de segurança.
- Limites de velocidade.
- Outros veículos.
- Regras de circulação.

Não permita que os veículos atravessem uns aos outros ou passem por semáforos fechados.

## 5.3 Geração de tráfego

O sistema deverá permitir gerar diferentes intensidades de tráfego.

Implemente pelo menos três cenários:

**Tráfego leve**
- Poucos veículos.
- Ruas relativamente vazias.
- Baixa demanda nos cruzamentos.

**Tráfego moderado**
- Quantidade intermediária de veículos.
- Filas ocasionais.
- Fluxo relativamente constante.

**Tráfego intenso**
- Grande quantidade de veículos.
- Filas maiores.
- Possibilidade de congestionamento.

A geração deverá utilizar sementes aleatórias controláveis (random seeds), permitindo repetir experimentos nas mesmas condições.

## 5.4 Ciclo dos semáforos

Cada cruzamento deverá possuir um controlador de semáforo.

Implemente:

- Verde.
- Amarelo.
- Vermelho.
- Tempo mínimo de sinal verde.
- Tempo de transição.
- Tempo de segurança entre fases.

O NEAT não poderá ignorar as regras de segurança.

A IA deverá escolher a fase desejada, enquanto uma máquina de estados independente será responsável por executar as transições seguras.

# 6. IMPLEMENTAÇÃO DO NEAT

Esta é a parte central do projeto.

Não substitua o algoritmo NEAT por regras condicionais ou decisões aleatórias.

## 6.1 Funcionamento

Implemente uma população de redes neurais.

Cada indivíduo deverá representar uma estratégia de controle de tráfego.

A população deverá passar por sucessivas gerações, sendo avaliada com base no desempenho apresentado durante a simulação.

O sistema deverá permitir acompanhar:

- Número da geração.
- Tamanho da população.
- Melhor fitness.
- Fitness médio.
- Melhor indivíduo.
- Evolução do desempenho.

## 6.2 Entradas da rede neural

Utilize informações normalizadas do cruzamento controlado.

Entradas iniciais sugeridas:

1. Quantidade de veículos aguardando no sentido norte.
2. Quantidade de veículos aguardando no sentido sul.
3. Quantidade de veículos aguardando no sentido leste.
4. Quantidade de veículos aguardando no sentido oeste.
5. Tempo de espera acumulado no eixo norte-sul.
6. Tempo de espera acumulado no eixo leste-oeste.
7. Ocupação das vias de saída.
8. Estado atual do semáforo.

Os valores deverão ser normalizados para evitar escalas desproporcionais.

## 6.3 Saídas da rede neural

Utilize duas saídas:

- Preferência pela fase norte-sul.
- Preferência pela fase leste-oeste.

A saída com maior ativação representará a fase desejada.

A decisão deverá respeitar o tempo mínimo de sinal verde e as transições seguras.

## 6.4 Compartilhamento dos genomas

Para a primeira versão, utilize uma arquitetura de parâmetros compartilhados:

A mesma rede neural poderá controlar os diferentes cruzamentos, recebendo as informações locais de cada um.

Isso permitirá evoluir uma política de controle reutilizável para toda a cidade.

A avaliação de cada indivíduo deverá considerar o desempenho da cidade inteira, não apenas um cruzamento isolado.

## 6.5 Função de fitness

A função de fitness deverá recompensar:

- Redução do tempo médio de espera.
- Redução do tamanho das filas.
- Maior quantidade de veículos atendidos.
- Redução do congestionamento.
- Melhor aproveitamento das vias.

Deverá penalizar:

- Veículos excessivamente parados.
- Filas persistentes.
- Bloqueios de cruzamentos.
- Violações das regras de segurança.

A fórmula inicial deverá ser documentada e justificada.

Não utilize somente a quantidade de veículos que atravessaram os cruzamentos como critério de avaliação.

O objetivo é encontrar uma estratégia equilibrada.

## 6.6 Evolução

Configure o NEAT para utilizar:

- População inicial.
- Mutação de pesos.
- Mutação de conexões.
- Adição de nós.
- Crossover.
- Especiação.
- Critério de encerramento.

Permita configurar o número de gerações e a quantidade de indivíduos.

# 7. SISTEMA DE BENCHMARK

Uma inteligência artificial precisa demonstrar que realmente oferece algum benefício.

Implemente três estratégias de controle:

**1. Fixed-Time Control**

Semáforos com intervalos fixos.

**2. Rule-Based Control**

Semáforos controlados por regras programadas, considerando o tamanho das filas e o tempo de espera.

**3. NEAT Control**

Semáforos controlados pela melhor rede neural evoluída.

Todos deverão ser avaliados nas mesmas condições de tráfego, utilizando as mesmas sementes aleatórias.

O sistema deverá comparar:

- Tempo médio de espera.
- Tempo total de espera.
- Quantidade de veículos atendidos.
- Tamanho médio das filas.
- Maior fila registrada.
- Tempo médio de percurso.
- Indicadores de congestionamento.

Os resultados deverão ser apresentados em gráficos.

Não apresente resultados fictícios ou previamente definidos como se fossem resultados reais do algoritmo.

# 8. INTERFACE VISUAL

A interface é uma parte fundamental do projeto.

O NEAT City deve parecer um laboratório de pesquisa em inteligência artificial, com uma interface moderna, organizada e visualmente interessante.

Evite uma aparência de jogo infantil.

Utilize uma estética tecnológica, com referências a dashboards de monitoramento urbano, centros de controle e plataformas de análise de dados.

## 8.1 Dashboard principal

A tela inicial deverá apresentar:

- Nome NEAT CITY.
- Estado atual da simulação.
- Número da geração.
- Melhor fitness.
- Fitness médio.
- Total de veículos.
- Tempo médio de espera.
- Indicador de congestionamento.

Inclua controles para:

- Iniciar simulação.
- Pausar.
- Reiniciar.
- Acelerar.
- Reduzir velocidade.
- Iniciar treinamento.
- Encerrar treinamento.

## 8.2 Mapa da cidade

A cidade deverá ocupar a maior área visual da aplicação.

Desenvolva uma representação 2D detalhada.

Elementos visuais obrigatórios:

- Ruas.
- Calçadas.
- Faixas de trânsito.
- Cruzamentos.
- Semáforos.
- Veículos animados.
- Indicação de direção.
- Filas de veículos.

Utilize cores para identificar o estado do tráfego.

Sugestão:

- Verde: fluxo livre.
- Amarelo: tráfego moderado.
- Vermelho: congestionamento.

Os semáforos deverão apresentar visualmente suas cores e estados reais.

Os veículos devem se movimentar de maneira contínua, sem teletransportes entre posições.

## 8.3 Painel de evolução

Crie uma área dedicada ao treinamento NEAT.

Apresente:

- Geração atual.
- Fitness médio por geração.
- Melhor fitness por geração.
- Número de espécies.
- Número de indivíduos.
- Melhor genoma encontrado.

Crie gráficos que sejam atualizados durante o treinamento.

O usuário deverá conseguir observar se o desempenho está melhorando, estabilizando ou piorando.

## 8.4 Visualização da rede neural

Implemente uma visualização gráfica da rede neural do melhor indivíduo.

A visualização deverá apresentar:

- Neurônios de entrada.
- Neurônios ocultos.
- Neurônios de saída.
- Conexões entre neurônios.
- Pesos das conexões.
- Conexões ativadas e desativadas.

Permita visualizar como a topologia da rede evolui entre gerações.

Não invente topologias: a representação deverá ser construída a partir dos dados reais dos genomas.

## 8.5 Painel de comparação

Crie uma área em que seja possível comparar os três controladores.

Utilize gráficos de barras e linhas para apresentar os resultados.

O usuário deverá conseguir identificar qual estratégia apresentou melhor desempenho em cada indicador.

## 8.6 Histórico de experimentos

Permita salvar e consultar experimentos anteriores.

Cada experimento deverá armazenar:

- Nome.
- Data.
- Configuração do ambiente.
- Intensidade de tráfego.
- Random seed.
- Número de gerações.
- Melhor fitness.
- Resultados dos benchmarks.
- Identificador do genoma utilizado.

# 9. DESIGN E EXPERIÊNCIA DO USUÁRIO

Diretrizes visuais:

- Interface moderna e minimalista.
- Preferência por dark mode.
- Tipografia legível.
- Hierarquia visual clara.
- Gráficos com animações discretas.
- Transições suaves.
- Componentes reutilizáveis.
- Boa responsividade.

A cidade deverá ser o elemento de maior destaque.

Os indicadores e gráficos devem complementar a visualização, sem competir com ela.

Não utilize emojis como substitutos de ícones ou elementos gráficos da aplicação.

Não utilize imagens estáticas para representar os veículos ou o comportamento da IA. A cidade deve ser renderizada dinamicamente.

# 10. API E COMUNICAÇÃO

Implemente uma API utilizando FastAPI.

Endpoints iniciais sugeridos:

- `GET /api/simulation/status`
- `POST /api/simulation/start`
- `POST /api/simulation/pause`
- `POST /api/simulation/reset`
- `POST /api/simulation/speed`
- `POST /api/training/start`
- `POST /api/training/stop`
- `GET /api/training/status`
- `GET /api/training/history`
- `GET /api/experiments`
- `GET /api/experiments/{id}`
- `POST /api/experiments`

Utilize WebSocket para transmitir atualizações da simulação e do treinamento.

Evite enviar informações desnecessárias a cada atualização. Crie estruturas de dados específicas para o estado visual da cidade.

O frontend deverá conseguir consumir os dados sem conhecer os detalhes internos do NEAT.

# 11. ORGANIZAÇÃO DO CÓDIGO

Estruture o projeto de maneira modular.

Estrutura sugerida:

```text
neat-city/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── simulation/
│   │   │   ├── city.py
│   │   │   ├── intersection.py
│   │   │   ├── traffic_light.py
│   │   │   ├── vehicle.py
│   │   │   ├── traffic_generator.py
│   │   │   └── traffic_rules.py
│   │   │
│   │   ├── ai/
│   │   │   ├── neat_controller.py
│   │   │   ├── fitness.py
│   │   │   ├── population.py
│   │   │   ├── evaluator.py
│   │   │   └── genome_visualizer.py
│   │   │
│   │   ├── benchmarks/
│   │   ├── experiments/
│   │   └── main.py
│   │
│   ├── config/
│   │   └── neat_config.ini
│   │
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── simulation/
│   │   ├── charts/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── types/
│   │
│   └── package.json
│
├── experiments/
├── docs/
├── README.md
└── .gitignore
```

A estrutura pode ser ajustada durante o desenvolvimento, desde que as responsabilidades permaneçam separadas.

# 12. TESTES E VALIDAÇÃO

Implemente testes automatizados para:

- Movimentação dos veículos.
- Respeito aos semáforos.
- Transições de fases.
- Geração de tráfego.
- Cálculo de filas.
- Cálculo de fitness.
- Funcionamento do controlador NEAT.
- Evolução da população.
- Comunicação com a API.
- Persistência dos experimentos.

Também valide os seguintes cenários:

1. Cidade com tráfego leve.
2. Cidade com tráfego moderado.
3. Cidade com tráfego intenso.
4. Cruzamentos com filas desbalanceadas.
5. Aumento repentino de veículos.
6. Repetição de experimentos com a mesma seed.

A simulação não poderá permitir colisões ou violações de semáforos por falhas do controlador.

# 13. DOCUMENTAÇÃO

O README deverá explicar:

- O que é o NEAT City.
- Qual problema o projeto pretende resolver.
- O que é neuroevolução.
- Como funciona o NEAT.
- Como o algoritmo controla os semáforos.
- Como funciona a função de fitness.
- Como executar a aplicação.
- Como iniciar um treinamento.
- Como interpretar os resultados.
- Como executar os benchmarks.

Inclua imagens e GIFs da simulação funcionando.

Documente também as limitações do modelo: a simulação é uma abstração computacional do trânsito, não um modelo validado para implantação em cidades reais.

# 14. ETAPAS DE DESENVOLVIMENTO

Execute o projeto seguindo estas etapas.

**FASE 1 — Estrutura e planejamento**

- Criar a estrutura inicial.
- Configurar Python e React.
- Criar a API.
- Definir os modelos de dados.
- Documentar a arquitetura.

Critério de conclusão: aplicação executável com backend e frontend conectados.

**FASE 2 — Motor de simulação**

- Criar a cidade 3x3.
- Implementar cruzamentos.
- Implementar semáforos.
- Implementar veículos.
- Implementar geração de tráfego.
- Implementar regras de movimentação.

Critério de conclusão: cidade funcional, com veículos circulando e respeitando as regras de trânsito.

**FASE 3 — Visualização**

- Construir o mapa 2D.
- Animar os veículos.
- Representar os semáforos.
- Implementar indicadores.
- Conectar o frontend ao estado real da simulação.

Critério de conclusão: cidade visualmente funcional e atualizada em tempo real.

**FASE 4 — Inteligência artificial**

- Configurar NEAT-Python.
- Definir entradas e saídas.
- Implementar a função de fitness.
- Implementar avaliação da população.
- Implementar evolução das gerações.
- Salvar o melhor genoma.

Critério de conclusão: redes neurais reais controlando os semáforos e evoluindo por gerações.

**FASE 5 — Benchmark e análise**

- Implementar controle de tempo fixo.
- Implementar controle baseado em regras.
- Implementar comparação com NEAT.
- Criar métricas.
- Gerar gráficos de resultados.

Critério de conclusão: resultados comparáveis e reproduzíveis.

**FASE 6 — Finalização**

- [x] Implementar histórico de experimentos.
- Finalizar visualização da rede neural.
- Corrigir problemas.
- [x] Executar testes automatizados.
- [x] Melhorar documentação.
- Preparar demonstração final.

Critério de conclusão: aplicação completa, executável e documentada.

# 15. REGRAS DE DESENVOLVIMENTO PARA O AGENTE

Estas instruções são obrigatórias durante toda a execução.

1. Não entregue apenas protótipos visuais.
2. Não utilize dados fictícios para simular o funcionamento da IA.
3. Não substitua o NEAT por lógica condicional.
4. Não implemente todas as funcionalidades em um único arquivo.
5. Não crie componentes visuais sem integração com dados reais quando eles representarem funcionalidades do sistema.
6. Não ignore testes e validações.
7. Não considere uma funcionalidade concluída apenas porque sua interface está pronta.
8. Mantenha a documentação atualizada.
9. Utilize nomes claros para classes, funções e variáveis.
10. Priorize código legível, modular e de fácil manutenção.

Antes de implementar cada etapa:

- Analise a arquitetura existente.
- Identifique dependências.
- Defina as tarefas necessárias.
- Implemente em partes pequenas.
- Execute testes.
- Corrija problemas antes de avançar.

Não reescreva módulos funcionais sem uma justificativa técnica.

Se encontrar uma limitação técnica, explique o problema, apresente uma alternativa e implemente a solução mais adequada.

Não interrompa o desenvolvimento após criar a estrutura inicial ou uma primeira demonstração. Continue até cumprir os critérios de conclusão.

# 16. DEFINIÇÃO DE PRONTO (DEFINITION OF DONE)

O projeto somente será considerado concluído quando:

- [ ] A cidade 3x3 estiver funcionando.
- [ ] Os veículos estiverem se movimentando corretamente.
- [ ] Os semáforos respeitarem as regras de segurança.
- [ ] O NEAT estiver evoluindo redes neurais reais.
- [ ] As redes neurais estiverem controlando os cruzamentos.
- [ ] A função de fitness estiver funcionando.
- [ ] O treinamento puder ser iniciado e acompanhado.
- [ ] A melhor rede neural puder ser salva e reutilizada.
- [ ] A interface apresentar a cidade em tempo real.
- [ ] Os gráficos apresentarem dados reais.
- [ ] A topologia da rede neural puder ser visualizada.
- [ ] Os três controladores puderem ser comparados.
- [x] Os experimentos puderem ser armazenados.
- [x] Os testes automatizados estiverem passando.
- [x] O README explicar a execução e a arquitetura.
- [ ] A aplicação puder ser iniciada seguindo as instruções documentadas.

# 17. RESULTADO ESPERADO

O resultado final deverá ser uma plataforma interativa de inteligência artificial.

Ao abrir o NEAT City, o usuário deverá visualizar uma cidade em funcionamento.

Ele poderá iniciar um treinamento e observar as gerações de redes neurais sendo avaliadas.

Com o passar das gerações, poderá acompanhar as mudanças de desempenho, comparar estratégias e observar como a melhor rede neural controla os semáforos.

O projeto deverá demonstrar conceitos reais de:

- Artificial Intelligence.
- Neuroevolution.
- Neural Networks.
- Genetic Algorithms.
- Optimization.
- Simulation Engineering.
- Software Architecture.
- Real-time Data Visualization.

**A entrega final não é apenas uma cidade com semáforos inteligentes. É um laboratório experimental no qual o usuário consegue observar, testar e compreender o processo de evolução de uma inteligência artificial.**

---

# INSTRUÇÃO FINAL AO AGENTE

Comece analisando este documento e transformando-o em um plano de implementação técnico.

Primeiro, apresente a arquitetura proposta, as principais decisões técnicas e a divisão das tarefas.

Depois, inicie o desenvolvimento.

Você possui autonomia para tomar decisões de implementação, desde que respeite os objetivos, as restrições e os critérios de conclusão deste documento.

Trabalhe de maneira incremental, teste cada etapa e mantenha o projeto executável durante o desenvolvimento.

**Não declare o projeto concluído até que todas as funcionalidades obrigatórias estejam implementadas, integradas e validadas.**