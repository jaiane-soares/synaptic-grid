# 8. INTERFACE VISUAL E RENDERIZAÇÃO DA CIDADE

## 8.1 Direção artística

A cidade deverá ser desenvolvida utilizando **HTML Canvas 2D**, integrado ao React e TypeScript.

A direção visual será baseada em uma cidade urbana isométrica, com estética arquitetônica sofisticada.

O objetivo é construir uma cidade que pareça uma maquete arquitetônica digital interativa, e não um mapa convencional de trânsito.

Referências estéticas:
- Simuladores urbanos.
- Maquetes arquitetônicas.
- Ilustrações isométricas.
- Visualizações de planejamento urbano.
- Dashboards de cidades inteligentes.

Não utilizar estética infantil, desenhos excessivamente simplificados ou aparência de protótipo escolar.

## 8.2 Perspectiva e câmera

Utilizar projeção isométrica 2D.

A cidade deverá apresentar profundidade visual por meio de:
- Fachadas laterais dos edifícios.
- Telhados.
- Sombras.
- Diferenças de altura.
- Árvores e elementos urbanos.
- Sobreposição correta de objetos.

Implementar controles de câmera:
- Zoom.
- Movimentação horizontal e vertical.
- Centralização da cidade.
- Ajuste automático da visualização.
- Possibilidade de selecionar cruzamentos.

A renderização deverá respeitar a ordem de profundidade dos elementos, evitando que veículos, edifícios e objetos se sobreponham incorretamente.

## 8.3 Arquitetura urbana

Construir uma cidade visualmente rica, com:

- Edifícios residenciais.
- Prédios comerciais.
- Edifícios corporativos.
- Pequenas lojas.
- Praças.
- Árvores.
- Jardins.
- Calçadas.
- Faixas de pedestres.
- Postes de iluminação.
- Placas de trânsito.
- Estacionamentos.

Os edifícios deverão possuir características arquitetônicas distintas.

Não utilizar apenas retângulos genéricos como representação de prédios.

Criar variações de fachadas, janelas, alturas, cores e formatos.

A cidade deverá possuir uma identidade visual coerente.

## 8.4 Ruas e infraestrutura

As ruas deverão ser desenhadas em perspectiva isométrica.

Implementar:
- Avenidas principais.
- Ruas secundárias.
- Cruzamentos.
- Faixas de rolamento.
- Faixas de pedestres.
- Divisórias de pista.
- Calçadas.
- Semáforos.
- Sinalização horizontal.

A estrutura urbana deverá respeitar a lógica da simulação de trânsito.

A geometria visual deverá corresponder às posições e direções utilizadas pelo motor de simulação.

Exibir um único poste compacto por cruzamento, com os estados N/S e E/W identificados. Manter as faixas de pedestres curtas e discretas, apenas nas entradas dos cruzamentos.

## 8.5 Veículos animados

Os veículos deverão ser renderizados em Canvas 2D.

Implementar modelos visuais distintos:
- Carros.
- Ônibus.
- Caminhões.

Cada veículo deverá possuir:
- Formato próprio.
- Cor.
- Orientação.
- Posição.
- Animação de movimentação.

A orientação visual deverá acompanhar a direção real do veículo.

Os veículos deverão respeitar as faixas, os semáforos e a distância de segurança.

A movimentação deverá ser suave e contínua.

Projetar os vértices da carroceria a partir das coordenadas e dimensões no plano da rua, usando a mesma transformação isométrica da malha viária. Não representar o veículo somente como um retângulo rotacionado no espaço da tela.

Não utilizar teletransporte entre posições.

## 8.6 Semáforos

Os semáforos deverão ser representados visualmente na cidade.

Implementar:
- Vermelho.
- Amarelo.
- Verde.

O estado visual deverá ser atualizado a partir do estado real do controlador de trânsito.

Destacar visualmente os semáforos controlados pelo NEAT.

Permitir selecionar um cruzamento para visualizar suas informações.

## 8.7 Visualização de congestionamentos

Implementar uma camada visual de análise de tráfego.

Utilizar cores para representar a intensidade do congestionamento.

- Verde: fluxo livre.
- Amarelo: tráfego moderado.
- Vermelho: congestionamento intenso.

Essa camada deverá utilizar dados reais da simulação.

Permitir ativar e desativar a visualização analítica sem interromper a simulação.

## 8.8 Arquitetura técnica do Canvas

Separar a renderização em módulos:

- CityRenderer.
- RoadRenderer.
- BuildingRenderer.
- VehicleRenderer.
- TrafficLightRenderer.
- EnvironmentRenderer.
- AnalyticsOverlay.
- CameraController.

Utilizar uma arquitetura baseada em camadas.

A renderização deverá ser independente da lógica de trânsito e da implementação do NEAT.

Utilizar `requestAnimationFrame` para animação.

Evitar redesenhos e cálculos desnecessários.

Preparar a aplicação para lidar com uma quantidade elevada de veículos sem comprometer a fluidez.

## 8.9 Assets visuais

Priorizar elementos desenhados por código ou assets vetoriais e sprites personalizados.

Caso sejam utilizados sprites, eles deverão seguir a mesma perspectiva isométrica e identidade visual.

Não misturar elementos com perspectivas diferentes.

Não utilizar imagens estáticas para representar a cidade inteira.

A cidade deverá ser construída dinamicamente, permitindo que veículos e semáforos mudem de estado durante a simulação.

## 8.10 Resultado visual esperado

A tela principal deverá apresentar uma cidade isométrica detalhada, com edifícios arquitetonicamente distintos, ruas organizadas, paisagismo e veículos em movimento.

A cidade deverá ser o principal elemento visual da aplicação.

Os gráficos, indicadores e informações sobre o NEAT deverão complementar a experiência sem prejudicar a visualização urbana.