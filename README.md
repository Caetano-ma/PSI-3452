# PSI-3452: Carregador de célula fotovoltaica (CI CMOS 130 nm)

CI de *energy harvesting* que carrega uma bateria Li-ion de 1 célula a partir de uma única célula fotovoltaica de silício amorfo (luz interna, 0,4–0,8 V). O projeto se inspira no TI bq25504, com blocos simplificados para serem projetados à mão em nível de transistor.

Este repositório contém a **prova de conceito em SPICE** de cada bloco, feita com ferramentas livres (ngspice + PDK SkyWater SKY130). O projeto final será feito no Cadence Virtuoso.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| [`1_cold_start/`](1_cold_start/) | Seleção de fonte (VBAT/TRIGGER), regulador de VDD ≈ 1,8 V e detector de escuro. Inclui o esquemático dividido em blocos e o **guia de validação para o Virtuoso** ([`validacao/`](1_cold_start/validacao/)) |
| [`2_oscilador/`](2_oscilador/) | Anel *current-starved* + gerador de pulso (f ≈ 53 kHz, t_on ≈ 750 ns) |
| [`3_referencia_de_tensao/`](3_referencia_de_tensao/) | Referência de 2 transistores (VREF ≈ 133 mV, ~14 pA) |
| [`4_comparador/`](4_comparador/) | Comparador contínuo de ~12 nA (OTA + 2º estágio + Schmitt trigger) |
| [`5_battery_threshold_control/`](5_battery_threshold_control/) | Limites de 4,2/4,1 V e 3,0/3,1 V com divisor externo e histerese |
| [`6_boost/`](6_boost/) | Boost em DCM com f e t_on fixos (emulação de resistor ≈ MPPT), Schottky externo |
| [`7_integracao/`](7_integracao/) | Os 4 blocos interligados, simulações do sistema completo e balanço de energia |
| [`sim/`](sim/) | Netlists, testbenches e scripts que geram as figuras (ver [`sim/README.md`](sim/README.md)) |
| [`docs/`](docs/) | Especificação inicial e diagrama de blocos, histórico v1 → v2 e instalação das ferramentas |

Cada pasta de módulo tem:
- o esquemático (`esquematico.png`; no Cold-Start, `esquematico_blocos.png`, dividido nas 3 células testadas em `validacao/`);
- os gráficos dos sinais relevantes;
- um `LEIA-ME.md` explicando cada figura;
- um `bibliografia.md` com a referência cujo diagrama embasa o circuito.

## Estado atual: v2

A v2 traz melhorias de saldo de energia:
- detector de escuro;
- Schottky externo;
- divisor de 100 MΩ;
- VDD de 1,8 V;
- oscilador de ~53 kHz.

Com 8 h de luz cheia e 16 h de escuro, o saldo diário dobrou (de +23 para +46 µAh); a comparação está em [`7_integracao/balanco_de_energia_v1_v2.png`](7_integracao/balanco_de_energia_v1_v2.png). Os resultados, os problemas encontrados e as pendências de cada versão estão em [`docs/historico_v1_v2.md`](docs/historico_v1_v2.md).

**Próxima etapa:** passar os blocos para o Cadence Virtuoso, começando pelo Cold-Start ([guia de validação](1_cold_start/validacao/LEIA-ME.md)).

## Documentos

| Arquivo | Conteúdo |
|---|---|
| [`docs/especificacao_inicial.md`](docs/especificacao_inicial.md) | Especificação de blocos, pinos e lógica de controle que deu origem ao projeto |
| [`docs/diagrama_de_blocos.svg`](docs/diagrama_de_blocos.svg) | Diagrama de blocos original |
| [`docs/historico_v1_v2.md`](docs/historico_v1_v2.md) | Arquiteturas, resultados, problemas corrigidos e pendências da v1 e da v2 |
| [`docs/registro_do_projeto.md`](docs/registro_do_projeto.md) | Diário do projeto: cada iteração, decisões, problemas (como a falta de transistor nativo no PDK do Virtuoso) e lições, base do relatório final |
| [`docs/ambiente_de_simulacao.md`](docs/ambiente_de_simulacao.md) | Instalação e uso do ngspice, do PDK SKY130 e do Qucs-S |

## Como reproduzir

1. Instale o ngspice (testado com a versão 47) e o PDK SKY130 ([`docs/ambiente_de_simulacao.md`](docs/ambiente_de_simulacao.md)).
2. Siga [`sim/README.md`](sim/README.md): ajuste o caminho do PDK, rode os testbenches e depois os scripts de figuras.

Os dados brutos das simulações (`*.txt`, ~150 MB) não estão no repositório, porque são regerados ao rodar os testbenches.

## Observação sobre a bibliografia

Por direitos autorais, só está no repositório o PDF de licença aberta (Dash et al., CC BY-NC-ND). Para os demais, os `bibliografia.md` trazem o link oficial.
