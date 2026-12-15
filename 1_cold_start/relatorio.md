# Relatório: módulo Cold-Start

Carregador de célula fotovoltaica em CMOS, IHP SG13G2 (130 nm), dispositivos de 3,3 V (`nmosHV`, `pmosHV`). Projeto em Cadence Virtuoso: esquemático, layout com DRC e LVS limpos, e simulação Spectre antes e depois da extração de parasitas.

## 1. Módulo feito e referências

**Função:** gerar o VDD interno (~1,65 V) que alimenta o resto do CI, a partir da bateria (VBAT) ou, com a bateria baixa ou morta, do pino TRIGGER. O módulo também desliga o VDD quando a bateria está cheia (estado 0-1) e quando falta luz na célula (VIN_DC baixo), para economizar a bateria.

![Esquemático em blocos](esquematico_blocos.png)

| Bloco (célula) | Transistores (W/L em µm) | Função |
|---|---|---|
| Seletor de fonte (`cold_start_seletor_fonte`) | XSB, XST: pmosHV 10/0,5; diodo `diodevdd_2kv` | Liga VS à bateria ou ao TRIGGER (por um diodo), conforme CTRL_LOW |
| Inversores (`cold_start_inversores`) | 2 inversores 1/1 | Geram `nlow` e `nhigh` a partir de CTRL_LOW e CTRL_HIGH |
| Fonte de nA (`cold_start_bias_na`) | β-multiplier: XP3, XP4 2/4; XN1 2/4; XN2 16/4 (8 dedos); `rhigh` 0,5/1000 (~3 MΩ). Partida: XSC 1/4, XSL 4/1, XSU 1/1. Espelhos: XPM 1/4, XPD 1/8 | ~20 nA independentes de VS, para a pilha (VG) e para o detector de escuro (DK) |
| Pilha (`cold_start_pilha`) | 3 diodos, cada um com 2 × nmosHV 0,5/10 em série | Fixa VG ≈ 2,51 V |
| Seguidor (`cold_start_seguidor`) | XMF: nmosHV 40/1 | VDD = VG − ~0,86 V |
| Desliga (`cold_start_desliga`) | XK1–XK4: nmosHV 1/0,5 | Desliga VG e VDD no estado 0-1 (AND de CTRL_LOW e NHIGH) |
| Escuro (`cold_start_escuro`) | XLD: nmosHV 40/0,5; XKD1, XKD2 1/0,5 | Desliga VG e VDD quando VIN_DC < ~0,36 V |

**Números principais (Virtuoso, tt, 27 °C, carga de 12 MΩ ‖ 10 pF):**

| Grandeza | Valor |
|---|---|
| VDD (VBAT de 2,9 a 4,3 V) | 1,65–1,68 V |
| VDD de −20 a 85 °C | 1,694 → 1,625 V |
| Corrente da bateria com luz (138 nA são da carga) | 196 nA |
| Corrente da bateria no escuro / no estado 0-1 | 52,6 / 61,7 nA |
| Limiar de escuro em VIN_DC | 0,355 V |
| Partida a frio pelo TRIGGER (rampa de 100 µs) | 90 % em ~186 µs |

**Referências:**
- LEE, I.; SYLVESTER, D.; BLAAUW, D. A Subthreshold Voltage Reference With Scalable Output Voltage for Low-Power IoT Systems. *IEEE JSSC*, v. 52, n. 5, p. 1443–1449, 2017. Base da pilha de diodos alimentada por uma fonte de nA (Fig. 1).
- BAKER, R. J. *CMOS: Circuit Design, Layout, and Simulation*. 3. ed. Wiley-IEEE Press, 2010, cap. "Current and Voltage References". Fonte de corrente β-multiplier com circuito de partida.
- TEXAS INSTRUMENTS. *BQ25504 Ultra Low-Power Boost Converter With Battery Management for Energy Harvester Applications*. Datasheet SLUSAH0G, 2023. Inspiração do sistema (pinos, estados e cold-start).
- IHP. *SG13G2 Open Source PDK* (IHP-Open-PDK). Modelos usados no gabarito em ngspice.

## 2. Testes pré-layout

Cada teste foi primeiro simulado em ngspice com os modelos do IHP, como gabarito, e depois montado e simulado no Virtuoso (Spectre). Os testes 1 a 3 validam cada célula; o 4, o módulo inteiro.

| Teste | O que verifica | Resultado no Virtuoso | Gabarito (ngspice) |
|---|---|---|---|
| 1: seleção de fonte | De onde vem VS | Só TRIGGER: VS = TRIGGER − 0,63 V. Com bateria baixa, VS = 2,68 V vem do TRIGGER, e a bateria assume a partir de ~3,0 V | Igual |
| 2: regulador | VS → VDD | VDD = 1,66 V, VG = 2,52 V, I(VS) = 196 nA; ~50 mV por década de carga; 70 mV de −20 a 85 °C; partida em ~16 µs | 1,655 V; 15 µs |
| 3: desligamento | Quando VDD desliga | Limiar de escuro em 0,424 / 0,355 / 0,262 V a −20 / 27 / 85 °C; desligamento no estado 0-1 com I(VS) = 57,6 nA; desliga ~9,5 µs após o escuro | 0,432 / 0,366 / 0,274 V; 57,9 nA; 11,4 µs |
| 4: módulo inteiro | Os 5 estados, temperatura, bateria morta e partida | Ver tabela abaixo | Mesmas correntes; VDD 6–10 mV abaixo do Virtuoso |

**Teste 4, estados no meio de cada trecho (4e):**

| Estado | VDD | I(VBAT) | I(TRIGGER) |
|---|---|---|---|
| 0-0, normal | 1,661 V | 196,3 nA | ~0 |
| 1-0, bateria baixa | 1,647 V | ~0 | 193,3 nA |
| 0-1, bateria cheia | 0 | 61,7 nA | ~0 |
| 1-1, bateria morta | 1,647 V | ~0 | 193,4 nA |
| Escuro | 0 | 52,6 nA | ~0 |

Nos cinco cantos de processo (ngspice), VDD fica entre 1,54 e 1,76 V, e a corrente quase não muda (186–204 nA), porque é fixada pelo resistor do β-multiplier, não pelo Vth.

Detalhes e capturas: [`validacao/virtuoso/LEIA-ME.md`](validacao/virtuoso/LEIA-ME.md).

## 3. Testes pós-layout

Layout dos 7 blocos e do módulo `cold_start_unit`, com DRC e LVS limpos. Extração só de capacitâncias, desacoplada (cada parasita para o GND), na vista `av_extracted`. Foram refeitos os 3 casos do teste 4 que mais dependem do layout, com a mesma bancada, e comparados lado a lado com o pré-layout:

| Caso | O que prova | Pré-layout | Pós-layout |
|---|---|---|---|
| 4a: DC × VBAT | O layout está ligado certo | VDD 1,65–1,68 V; 195 nA | Curvas idênticas |
| 4e: 5 estados | Estados e trocas com parasitas | Tabela acima | Patamares iguais (≤ 0,3 mV, ≤ 0,2 nA); religação em ~60–70 µs (antes ~25 µs) |
| 4f: partida a frio | O β-multiplier parte com as capacitâncias reais | 90 % em ~186 µs; final 1,649 V | 90 % em ~194 µs; final ~1,65 V; sem sobressinal |

**Conclusão:** o Cold-Start continua funcionando depois do layout. As capacitâncias parasitas só deixam as transições um pouco mais lentas, dentro dos critérios (religar em < 100 µs; partir sozinho). Como a extração foi desacoplada, o acoplamento de bordas rápidas entre redes não foi avaliado.

## 4. Dificuldades encontradas

| Etapa | Dificuldade | Solução |
|---|---|---|
| Arquitetura | A prova de conceito (SKY130) usava NMOS nativo como fonte de nA e seguidor. **O IHP SG13G2 não tem nativo**: um `nmosHV` com Vgs = 0 conduz 87 fA, e o regulador não ligava (VDD = 0,22 V) | Fonte de nA trocada por um β-multiplier com partida; seguidor `nmosHV` 40/1 |
| Dimensionamento | A primeira pilha (4 diodos 10/1) variava 450 mV de −20 a 85 °C | 3 diodos estreitos e longos (0,5/20): 72 mV |
| PCells do IHP | `nmosHV` não aceita L = 20 µm nem o parâmetro m | 2 × L = 10 µm em série; XN2 com 8 dedos |
| Esquemático | Corpos ligados na fonte; terminal de corpo implícito do `rhigh`; ponto de solda acidental criando curto; bancada sem o símbolo `gnd` (transiente não convergia) | PMOS com corpo em VS e NMOS em GND; `bn` = GND; wire labels; `gnd` da analogLib em toda bancada |
| Layout (DRC) | Os PCells não trazem contato de gate nem de corpo | Contato de poli fora do ativo (≥ 0,14 µm); `ntap1` no NWell e `ptap1` junto aos NMOS, a menos de 20 µm de cada transistor |
| Layout (LVS) | Poços separados e flutuando; tap extraído como dispositivo; labels de pino em camada inválida; curto GND–TRIGGER no anel do diodo ESD | NWell único com `ntap1` ligado a VS; tap também no esquemático; labels em `Metal1 text` sobre metal próprio; cruzamentos em Metal2 |
| Pós-layout | Config view com template errado gerou netlist vazia | Simular pelo esquemático com `av_extracted` na *Switch View List* |
