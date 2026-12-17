# Relatório: módulo Cold-Start

Carregador de célula fotovoltaica em CMOS, IHP SG13G2 (130 nm), dispositivos de 3,3 V (`nmosHV`, `pmosHV`). Projeto em Cadence Virtuoso: esquemático, layout com DRC e LVS limpos, e simulação Spectre antes e depois da extração de parasitas.

## 1. Módulo feito e referências

**Função.** O Cold-Start é a fonte de alimentação interna do CI. Ele gera o VDD (~1,65 V) que alimenta o oscilador; o oscilador comanda a chave do conversor boost que carrega a bateria. Assim, ligar ou desligar o VDD equivale a ligar ou desligar a carga da bateria. O módulo escolhe de onde tirar energia (bateria ou pino TRIGGER) e desliga o VDD quando não faz sentido carregar: com a bateria cheia ou sem luz na célula.

**Entradas e saída:**

| Pino | Tipo | Vem de / vai para | Faixa | Papel no Cold-Start |
|---|---|---|---|---|
| VBAT | Entrada (alimentação) | Bateria Li-ion | 0 a 4,2 V | Fonte normal de energia |
| TRIGGER | Entrada (alimentação) | Fonte externa de partida | 3,3 V nos testes | Fonte alternativa, usada quando a bateria está baixa ou morta. Entra por um diodo, que impede que a bateria descarregue pelo pino |
| CTRL_LOW | Entrada (controle, ativo em 0 V) | Battery Threshold Control | 0 V ou VBAT | Em 0 V indica bateria baixa: troca a fonte para o TRIGGER |
| CTRL_HIGH | Entrada (controle, ativo em 0 V) | Battery Threshold Control | 0 V ou VBAT | Em 0 V indica bateria cheia: desliga o VDD (junto com CTRL_LOW inativo) |
| VIN_DC | Entrada (sensor) | Célula fotovoltaica | 0,4 a 0,8 V com luz | Detector de escuro: abaixo de ~0,36 V, desliga o VDD |
| GND | Referência | — | 0 V | Terra e corpo de todos os NMOS |
| **VDD** | **Saída** | Oscilador | ~1,65 V, ou 0 V quando desligado | Alimentação regulada do resto do CI. Suporta ~1 µA com VDD > 1,6 V |

**Estados de operação.** CTRL_LOW e CTRL_HIGH são ativos em nível baixo, então "1" significa o sinal em 0 V. Nos testes, o estado é escrito como CTRL_LOW-CTRL_HIGH:

| Estado | Situação | Fonte de VS | VDD |
|---|---|---|---|
| 0-0 | Bateria normal | VBAT | Ligado (carrega a bateria) |
| 1-0 | Bateria baixa | TRIGGER | Ligado |
| 0-1 | Bateria cheia | VBAT | **Desligado** (a carga para; consumo de 62 nA) |
| 1-1 | Bateria morta: o controle fica sem alimentação e os dois sinais vão a 0 V | TRIGGER | Ligado (partida do sistema) |
| Escuro (qualquer estado) | VIN_DC < ~0,36 V | VBAT ou TRIGGER | **Desligado** (não há energia a colher; consumo de 53 nA) |

**Caminho do sinal.** O seletor de fonte liga a rede interna VS à bateria ou ao TRIGGER. A partir de VS, uma fonte de corrente de ~20 nA alimenta uma pilha de diodos, que fixa a tensão VG ≈ 2,5 V; um seguidor de fonte copia VG para a saída, VDD = VG − 0,86 V. Para desligar, os blocos Desliga e Escuro puxam VG e VDD para 0 V. A mesma fonte de nA fornece a corrente DK usada pelo detector de escuro.

**Esquemáticos.** O circuito foi dividido em 3 células, uma por teste, e cada célula em blocos (A a G). As células se ligam pelos nomes das redes (VS, VG, DK, VDD, NHIGH).

![Figura 1: célula 1, seleção de fonte: inversores dos controles (A) e chaves da bateria e do TRIGGER (B); saída VS](relatorio_figs/esq_celula1.png)

![Figura 2: célula 2, regulador: fonte de nA com β-multiplier e partida (C), pilha de diodos que fixa VG (D) e seguidor que gera VDD (E)](relatorio_figs/esq_celula2.png)

![Figura 3: célula 3, desligamento: chaves do estado 0-1 (F) e detector de escuro (G), que puxam VG e VDD para 0 V](relatorio_figs/esq_celula3.png)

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

**Método.** Cada teste foi primeiro simulado em ngspice com os modelos abertos do IHP, para servir de gabarito, e depois montado e simulado no Virtuoso (Spectre). A carga de 12 MΩ ‖ 10 pF em VDD representa o consumo do resto do CI. Os testes são incrementais: os testes 1 a 3 validam uma célula de cada vez, sobre as já aprovadas, e o teste 4 valida o módulo inteiro. Assim, cada defeito aparece no bloco onde ele está.

### Teste 1: seleção de fonte (de onde vem VS)

**O que testa:** se as chaves XSB (bateria) e XST (TRIGGER, pelo diodo) ligam VS à fonte certa em cada estado de CTRL_LOW/CTRL_HIGH, sem corrente reversa entre a bateria e o TRIGGER. Circuito na Figura 1.

| Caso | Análise | Resultado no Virtuoso |
|---|---|---|
| 1a: só bateria | DC de VBAT, 0 → 4,5 V | VS = VBAT; a chave XSB liga em ~0,47 V |
| 1b: bateria baixa | DC de VBAT com TRIGGER = 3,3 V | VS = 2,68 V vindo do TRIGGER; a bateria assume a partir de ~3,0 V |
| 1c: só TRIGGER | DC de TRIGGER | VS = TRIGGER − 0,63 V (queda do diodo) |
| 1d: troca de estados | Transiente de 4 ms, 1 ms por estado | Os 4 estados corretos, sem corrente reversa |

![Figura 4: teste 1d no Virtuoso: VS e as correntes da bateria e do TRIGGER nos 4 estados de CTRL_LOW/CTRL_HIGH](relatorio_figs/t1_1d.png)

### Teste 2: regulador (de VS para VDD)

**O que testa:** se a fonte de nA, a pilha e o seguidor transformam VS em um VDD estável, com pouco consumo, e se o regulador parte sozinho. Circuito na Figura 2.

| Caso | Análise | Resultado no Virtuoso | Gabarito |
|---|---|---|---|
| 2a: regulação de linha | DC de VS, 0 → 4,5 V | VDD = 1,66 V em VS = 3,7 V; VG = 2,52 V; I(VS) = 196 nA; I(DK) ≈ 5 nA | 1,655 V |
| 2b: regulação de carga | Carga de 0,01 a 20 µA | ~50 mV por década; VDD > 1,6 V até ~1 µA | ~50 mV/déc. |
| 2c: temperatura | −20 → 85 °C | VDD varia 70 mV | 69 mV |
| 2d: partida | Degrau de VS em 10 µs | VDD a 90 % ~16 µs após o degrau, sem sobressinal | 15 µs |

![Figura 5: teste 2a no Virtuoso: VDD, VG, I(VS) e I(DK) em função de VS](relatorio_figs/t2_2a.png)

### Teste 3: desligamento (quando VDD desliga)

**O que testa:** o detector de escuro (VDD desliga quando VIN_DC, a tensão da célula, fica baixa) e o desligamento no estado 0-1 (bateria cheia), que é um AND de CTRL_LOW e NHIGH. Circuito na Figura 3.

| Caso | Análise | Resultado no Virtuoso | Gabarito |
|---|---|---|---|
| 3a: limiar de escuro | DC de VIN_DC a −20 / 27 / 85 °C | Limiar em 0,424 / 0,355 / 0,262 V; 52,6 nA no escuro a 27 °C | 0,432 / 0,366 / 0,274 V |
| 3b: estado 0-1 | DC de NHIGH com vários CTRL_LOW | VDD = 0 só com os dois altos; I(VS) = 57,6 nA | 57,9 nA |
| 3c: transiente | Luz, escuro, luz, 0-1, luz | VDD = 1,66 / 0 / 1,66 / 0 / 1,66 V; desliga ~9,5 µs após o escuro | 11,4 µs |

![Figura 6: teste 3a no Virtuoso (27 °C): VDD e I(VS) em função de VIN_DC; VDD cai a zero abaixo de ~0,355 V](relatorio_figs/t3_3a.png)

![Figura 7: teste 3c no Virtuoso: VIN_DC, NHIGH, VG, DK, VDD e I(VS) nos 5 trechos](relatorio_figs/t3_3c.png)

### Teste 4: módulo completo

**O que testa:** o módulo `cold_start_unit`, com as células ligadas, nas condições de uso: regulação, escuro, temperatura, bateria morta, os 5 estados de operação e a partida a frio. A bancada usa fontes ideais nos pinos e a mesma carga em VDD.

![Figura 8: bancada do teste 4](relatorio_figs/bancada_4.png)

| Caso | O que testa | Resultado no Virtuoso |
|---|---|---|
| 4a: DC × VBAT | Regulação e consumo com a bateria | VDD = 1,65 / 1,66 / 1,68 V em VBAT = 2,9 / 3,7 / 4,3 V; I(VBAT) ≈ 195 nA |
| 4b: DC × VIN_DC | Detector de escuro dentro do módulo | Limiar em 0,355 V; 52,5 nA no escuro |
| 4c: temperatura | Deriva com a temperatura | VDD de 1,694 a 1,625 V entre −20 e 85 °C |
| 4d: DC × TRIGGER | Bateria morta, alimentação só pelo TRIGGER | VDD a 90 % com TRIGGER ≈ 3,0 V; 193 nA com 3,3 V; a bateria morta recebe só ~15 pA |
| 4e: transiente dos estados | Os 5 estados e as trocas entre eles | Tabela abaixo |
| 4f: partida a frio | O módulo liga sozinho com uma rampa no TRIGGER | VDD a 90 % em ~186 µs, sem sobressinal |

**Teste 4e, valores no meio de cada trecho:**

| Estado | VDD | I(VBAT) | I(TRIGGER) |
|---|---|---|---|
| 0-0, normal | 1,661 V | 196,3 nA | ~0 |
| 1-0, bateria baixa | 1,647 V | ~0 | 193,3 nA |
| 0-1, bateria cheia | 0 | 61,7 nA | ~0 |
| 1-1, bateria morta | 1,647 V | ~0 | 193,4 nA |
| Escuro | 0 | 52,6 nA | ~0 |

Todos os casos bateram com o gabarito ngspice, com VDD 6–10 mV acima. Nos cinco cantos de processo (ngspice), VDD fica entre 1,54 e 1,76 V, e a corrente quase não muda (186–204 nA), porque é fixada pelo resistor do β-multiplier, não pelo Vth.

## 3. Testes pós-layout

**Método.** Layout dos 7 blocos e do módulo `cold_start_unit`, com DRC e LVS limpos, e extração só de capacitâncias, desacoplada (cada capacitância parasita vai para o GND), na vista `av_extracted`. Em DC um capacitor não conduz, então os resultados DC só podem mudar se o layout estiver ligado errado; as capacitâncias aparecem nos transitórios. Por isso foram refeitos os 3 casos do teste 4 que cobrem as duas coisas, com a mesma bancada, e comparados lado a lado com o pré-layout.

| Caso | O que testa | Pré-layout | Pós-layout |
|---|---|---|---|
| 4a: DC × VBAT | Se o layout está ligado como o esquemático | VDD 1,65–1,68 V; 195 nA | Curvas idênticas |
| 4e: 5 estados | Se os estados e as trocas funcionam com os parasitas | Tabela do teste 4 | Patamares iguais (≤ 0,3 mV, ≤ 0,2 nA); religação em ~60–70 µs (antes ~25 µs) |
| 4f: partida a frio | Se o β-multiplier parte com as capacitâncias reais dos nós | 90 % em ~186 µs; final 1,649 V | 90 % em ~194 µs; final ~1,65 V; sem sobressinal |

![Figura 9: 4a, VDD e I(VBAT) em função de VBAT, antes e depois da extração (no pós-layout, VBAT também foi plotado)](relatorio_figs/pos_4a.png)

![Figura 10: 4e, tensões nos 5 estados (0-0, 1-0, 0-1, 1-1 e escuro, 1 ms cada), antes e depois da extração](relatorio_figs/pos_4e.png)

![Figura 11: 4f, partida a frio com o TRIGGER em rampa de 0 a 3,3 V entre 0,1 e 0,2 ms, antes e depois da extração](relatorio_figs/pos_4f.png)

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
