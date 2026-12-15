# Registro do projeto: Carregador de Célula Fotovoltaica (CI CMOS)

Diário de trabalho do projeto, em ordem cronológica. Registra cada iteração, as decisões tomadas, os problemas encontrados e como foram resolvidos. Serve de base para o relatório final.

- Os detalhes numéricos da v1 e da v2 estão em [`historico_v1_v2.md`](historico_v1_v2.md).
- O estado atual de cada módulo está no `LEIA-ME.md` da pasta dele.

**Como manter este registro:** a cada iteração nova, acrescente uma seção no fim com data, objetivo, o que foi feito, problemas, decisões e pendências. Atualize também a tabela-resumo.

## Resumo das iterações

| # | Data | Iteração | Ferramentas | Resultado principal |
|---|---|---|---|---|
| 0 | antes de 11/11/2026 | Especificação de blocos e pinos | — | 7 blocos, pinos e lógica de controle definidos |
| 1 | 11/11/2026 | **v1**: prova de conceito das arquiteturas | ngspice + SKY130 | Todos os blocos funcionam. Saldo diário de +23 µAh com 8 h de luz cheia |
| 2 | 12/11/2026 | **v2**: melhorias de saldo de energia | ngspice + SKY130 | Saldo diário de +46 µAh, o dobro |
| 3 | 19–20/11/2026 | Cold-Start preparado para o Virtuoso | ngspice + SKY130 | Esquemático em 7 blocos e testes bloco a bloco |
| 4 | 02/12/2026 | Organização do repositório | — | Estrutura por módulo e histórico v1 → v2 |
| 5 | 09/12/2026 | Cold-Start: 4 testes e início da validação no Virtuoso | Virtuoso + IHP SG13G2; ngspice + IHP | Teste 1 aprovado. Teste 2 reprovado: **o PDK do Virtuoso não tem transistor nativo** |
| 6 | 09/12/2026 | Redesenho do regulador do Cold-Start para o IHP | ngspice + IHP SG13G2 | Fonte de nA por beta-multiplier. VDD = 1,66 V, sem nativo |

---

## Iteração 0: especificação

**Objetivo:** definir o que o CI faz e como os blocos se ligam, antes de escolher circuitos.

- **Produto:** CI CMOS de 130 nm que carrega 1 bateria Li-ion a partir de 1 célula fotovoltaica de silício amorfo (luz interna, 0,4–0,8 V). Inspirado no TI bq25504.
- **Premissa didática:** os blocos precisam ser simples o bastante para serem projetados à mão em nível de transistor.
- **Blocos:**
  - Cold-Start;
  - Oscilador;
  - Referência de tensão;
  - Comparador;
  - Battery Threshold Control;
  - Boost Charge Controller;
  - integração.
- **Pinos externos:** VIN_DC, LBST, VSTOR/VBAT, TRIGGER, GND.
- **Sinais internos:** VDD, CLK, CTRL_LOW e CTRL_HIGH (ativos em nível baixo).

Documentos: [`especificacao_inicial.md`](especificacao_inicial.md) e [`diagrama_de_blocos.svg`](diagrama_de_blocos.svg).

---

## Iteração 1 (v1): prova de conceito das arquiteturas

**Data:** 11/11/2026. **Commit:** `653635a`.

**Objetivo:** mostrar que uma arquitetura simples para cada bloco cumpre a especificação.

**Ferramentas:**
- ngspice 47 com o PDK aberto **SkyWater SKY130**;
- dispositivos de 5 V (`g5v0d10v5`);
- o **NMOS nativo** `nfet_05v0_nvt` (Vth ≈ 0).

**Escolha de arquitetura que marcou o projeto:** várias fontes de corrente de nA usam um **NMOS nativo com Vgs = 0**. Com o Vth perto de zero, o transistor conduz uns poucos nA sem precisar de polarização. É uma solução de um único transistor, sem partida e sem referência. Foi usada em:

| Bloco | Uso do nativo |
|---|---|
| Cold-Start | fonte de nA da pilha de diodos (XMB) e seguidor de saída (XMF) |
| Oscilador | limitação de corrente dos inversores do anel |
| Referência de tensão | referência de 2 transistores (nativo + diodo NMOS) |
| Comparador | polarização do OTA (~12 nA) |

**Resultados:** todos os blocos funcionaram isolados e no sistema completo. Com 8 h de luz cheia e 16 h de escuro, o saldo diário ficou em +23 µAh.

**Problemas encontrados e corrigidos:**
1. Efeito de corpo no par PMOS do comparador;
2. Saída do OTA limitada a ~1 V;
3. Nativo com a fonte fora do terra: a corrente cai de nA para pA;
4. Bateria morta recebendo 22 mA do TRIGGER;
5. Descarga da bateria pelo pino do TRIGGER;
6. VDD flutuando;
7. Crowbar no limiar do comparador;
8. Partida lenta da referência.

Detalhes de cada item no [histórico](historico_v1_v2.md#problemas-encontrados-e-corrigidos-vale-lembrar-no-virtuoso).

---

## Iteração 2 (v2): melhorias de saldo de energia

**Data:** 12/11/2026. **Commit:** `f8187be`.

**Objetivo:** fazer o saldo diário da bateria ficar positivo com folga, inclusive com pouca luz.

**Mudanças:**
- detector de escuro no Cold-Start;
- Schottky externo no boost;
- divisor de 100 MΩ;
- VDD de 2,2 para 1,8 V;
- oscilador de 101 para ~53 kHz.

**Resultados:**
- saldo diário de +46 µAh (2× a v1);
- meia luz passou de −15 para +3 µAh por dia;
- η do boost de 72 para 81 %.

**Achado de método:** a corrente média de sinais pulsados não pode ser calculada sobre a saída interpolada do simulador (`.option interp`). Isso subestimava a carga em ~2×. O balanço passou a usar a integral calculada pelo próprio simulador.

Detalhes no [histórico](historico_v1_v2.md#versão-2-melhorias-de-saldo-de-energia-atual).

---

## Iteração 3: Cold-Start preparado para o Virtuoso

**Datas:** 19 e 20/11/2026. **Commits:** `a484948` e `2361f01`.

**Objetivo:** levar o primeiro bloco para o Cadence Virtuoso de forma organizada. O Cold-Start vem primeiro porque é ele que gera o VDD dos demais.

**O que foi feito:**
- esquemático dividido em 7 blocos (A–G), ligados por nome de rede como no Virtuoso, com o tipo e o W/L de cada transistor;
- netlist hierárquico, um subcircuito por bloco. Ele dá o mesmo VDD que o netlist plano (diferença < 1 nV);
- testes de cada bloco isolado e do módulo (DC, luz/escuro, estados, partida e cantos), com os gráficos esperados.

---

## Iteração 4: organização do repositório

**Data:** 02/12/2026. **Commit:** `61bc46d`.

- Uma pasta por módulo, cada uma com esquemático, gráficos, `LEIA-ME.md` e `bibliografia.md`.
- A v1 ficou congelada em `sim/blocos_v1/`.
- Os testbenches de desenvolvimento foram retirados e continuam no histórico do git.
- Os PDFs de terceiros saíram do repositório público; ficam só os links.

---

## Iteração 5: Cold-Start em 4 testes e início da validação no Virtuoso

**Data:** 09/12/2026. *(Ainda sem commit.)*

### 5.1 Reestruturação dos testes

A validação bloco a bloco da iteração 3 tinha muitos testes pequenos, difíceis de montar um a um no Virtuoso. Ela foi reagrupada em 3 células, cada uma com o seu teste, mais o módulo inteiro:

| Teste | Célula | Blocos | Pergunta |
|---|---|---|---|
| 1 | `cs_selecao` | A + B | De onde vem VS? |
| 2 | `cs_regulador` | C + D + E | VS vira VDD? |
| 3 | `cs_desligamento` | F + G | Quando VDD desliga? |
| 4 | `cold_start` | as 3 | Junto dá o mesmo? E nos cantos? |

**Para cada teste:**
- a bancada a montar, usando as fontes e cargas da `analogLib`;
- os gráficos esperados;
- os critérios de aprovação;
- um guia passo a passo.

Guia: [`1_cold_start/validacao/LEIA-ME.md`](../1_cold_start/validacao/LEIA-ME.md).

**Erro no gabarito, achado durante a validação:** o testbench SKY130 do caso 1b não estava no estado 1-0 que a tabela descrevia. O gabarito foi corrigido e simulado de novo.

### 5.2 Ambiente do Virtuoso

- O Virtuoso roda no servidor da disciplina, com o PDK **IHP SG13G2** (130 nm, BiCMOS).
- Dispositivos usados: `nmosHV`, `pmosHV` (3,3 V) e o diodo `diodevdd_2kv`.
- A prova de conceito era em SKY130. Por isso os valores absolutos mudam, e os gabaritos indicam faixas aceitáveis.

### 5.3 Teste 1 (`cs_selecao`): aprovado

| Caso | Resultado no Virtuoso | Comparação com o SKY130 |
|---|---|---|
| 1a: só bateria | VS = VBAT. A chave XSB liga em ~0,47 V | 0,8 V no SKY130: o Vth do PMOS do IHP é menor |
| 1b: bateria baixa | VS = 2,68 V vindo do TRIGGER. A bateria assume em ~3,0 V | 3,2 V no SKY130 |
| 1c: só TRIGGER | VS = TRIGGER − 0,63 V | 0,56 V no SKY130 |
| 1d: troca de estados | Os 4 estados estão corretos, e os picos nas trocas são parecidos | — |

**Problemas de montagem encontrados (úteis para os próximos blocos):**

| Sintoma | Causa | Correção |
|---|---|---|
| Erro de netlist `OSSHNL-108` | Célula editada sem *Check and Save* | *Check and Save* em cada célula, ou *Check → Hierarchy* |
| 1b: VS ≈ VBAT + 0,9 V e ~880 µA do TRIGGER para a bateria | Corpo dos PMOS de chaveamento (XSB, XST) ligado na própria fonte | Corpo das duas chaves em **VS**. É a mesma regra do problema 4 da v1 |
| 1d: erro `CMI-2204` do Spectre | Tempo do `vpwl` escrito "2" (2 s), não "2m" | No Spectre, `m` = mili e `M` = mega; use `2m` e `15e6` |
| Aviso "Pin VG ... shorted output" | Direção do pino na subcélula | Inofensivo. Opcional: pino como `inputOutput` |
| Teste 2: VDD alto demais na simulação (2,04 V em vez de 1,66 V) | Corpo de NMOS ligado na fonte (XN2, diodos da pilha, seguidor) | Todo nmosHV com corpo em **GND**: fica no substrato P. O bloco E ganhou um pino GND |
| Teste 2: erro `OSSGLD-102` no netlist | O `rhigh` tem um terminal de corpo implícito (`bn`), ligado por padrão à rede global `sub!`, que não existia na célula | Propriedade `bn` = `GND` na instância do resistor |
| Teste 2: aviso "instances overlap" | Símbolo regenerado (com pino novo) ficou por cima da carga | Afastar os símbolos: pinos no mesmo ponto se ligam sozinhos |
| Teste 2: PCell recusa L = 20 µm e não mostra o campo m | Limites do PCell do `nmosHV` | L = 20 → 2 × L = 10 em série; m = 8 → W × 8 com *Number of Gates* = 8 |

**Pendente:** renomear o pino `CRTL_LOW` → `CTRL_LOW` na célula.

### 5.4 Teste 2 (`cs_regulador`): reprovado — o PDK não tem transistor nativo

**Sintoma (caso 2a, VS = 3,7 V):**

| Grandeza | Medido no Virtuoso | Esperado (SKY130) |
|---|---|---|
| VG | ≈ 0,68 V | 2,28 V |
| VDD | ≈ 0,22 V | 1,84 V |
| I(VS) | ≈ 17 nA, toda da carga de 12 MΩ | 180 nA |

**Causa:**
- O IHP SG13G2 não oferece NMOS nativo. Na montagem, XMB e XMF foram feitos com `nmosHV`.
- Um `nmosHV` W10/L4 com Vgs = 0 conduz só **87 fA**, simulado no ngspice com os modelos do IHP. Para comparar, o nativo do SKY130 conduzia ~10 nA.
- Assim, a fonte de nA (XMB) fica cortada: a pilha de diodos não recebe corrente, e VG e VDD não sobem.
- O seguidor em si funcionava (VDD = VG − ~0,46 V).

**Por que isso importa além do Cold-Start:** o nativo com Vgs = 0 era a base de várias fontes de corrente do projeto (tabela da iteração 1). O oscilador, a referência de tensão e o comparador vão ter o mesmo problema quando forem para o Virtuoso.

**Para reproduzir o IHP fora do servidor:** o PDK aberto IHP-Open-PDK roda no ngspice com o modelo PSP103 (OSDI), em `sim/ihp/`. Com ele, o resultado do Virtuoso foi reproduzido localmente: VDD ≈ 0,02 V.

---

## Iteração 6: redesenho do regulador do Cold-Start para o IHP

**Data:** 09/12/2026. *(Ainda sem commit.)*

**Objetivo:** gerar os ~20 nA da pilha de diodos sem transistor nativo, mantendo o circuito projetável à mão.

### 6.1 Alternativas avaliadas

| Opção | Ideia | Avaliação | Decisão |
|---|---|---|---|
| 1 | PMOS com gate em GND e L muito longo, como fonte de corrente | Simulado: com W0,5/L100, conduz 139–760 nA para VS de 2,7 a 4,3 V. Para ~20 nA seria preciso L ≈ 2 mm, e a corrente ainda variaria ~5× com VS. Foi considerada viável antes de ser simulada; a simulação mostrou que não é | Descartada |
| 2 | **Beta-multiplier** (fonte de corrente autopolarizada com resistor), com circuito de partida | Corrente fixada por I ≈ n·UT·ln(K)/R, quase sem depender de VS. Circuito clássico de livro-texto, projetável à mão | **Escolhida** |

### 6.2 Circuito adotado

Netlist: [`sim/ihp/blocos/cs_regulador_ihp.spice`](../sim/ihp/blocos/cs_regulador_ihp.spice). Esquemático: [`1_cold_start/esquematico_blocos.png`](../1_cold_start/esquematico_blocos.png).

| Bloco | Antes (SKY130) | Depois (IHP) |
|---|---|---|
| C: fonte de nA | XMB nativo W10/L4 com Vgs = 0, espelhado por XPB | Beta-multiplier: XP3/XP4 (pmosHV 2/4), XN1 (nmosHV 2/4), XN2 (nmosHV 2/4 × 8: W16/L4 com ng = 8), XR (rhigh 0,5/1000, ≈ 3,0 MΩ, modelo IHP). ~20 nA por ramo |
| C: partida | não precisava | XSC (pmosHV 1/4), XSL (nmosHV 4/1), XSU (pmosHV 1/1) |
| C: espelhos de saída | XPM 2/4, XPD 1/8 | XPM 1/4, XPD 1/8 |
| D: pilha | 3 × nmos 6/1 (VG = 2,28 V) | 3 diodos de nmosHV 0,5/20, cada um feito com **2 × 0,5/10 em série** (VG = 2,51 V) |
| E: seguidor | XMF nativo 10/4 | XMF nmosHV **40/1** |

**Como funciona a partida:**
- O beta-multiplier tem dois pontos de equilíbrio: o desejado e um com corrente zero.
- Com a fonte parada, XSC não fornece corrente e a fuga do XSL puxa o nó `c` para 0. Então XSU liga e injeta corrente em `b`.
- Quando a fonte liga, XSC copia a corrente e leva `c` a VS, e XSU desliga sozinho.
- Simulado: `c` = VS em todos os cantos e temperaturas.

**Dimensionamento da pilha:** a primeira tentativa, com 4 diodos W10/L1, dava o VDD certo a 27 °C. Mas o VDD caía **450 mV** de −20 a 85 °C. Diodos estreitos e longos trabalham com mais densidade de corrente, mais perto do ponto de coeficiente de temperatura nulo. Com 3 diodos W0,5/L20, a variação caiu para **72 mV**.

**Limite do PCell:** no Virtuoso, o `nmosHV` não aceita L = 20 µm. Cada diodo foi feito com 2 transistores W0,5/L10 em série, com os gates juntos, o que equivale a um de L = 20 µm (diferença de < 10 mV no VDD). Da mesma forma, o XN2 (m = 8) foi feito como um único transistor W16/L4 com 8 dedos (*Number of Gates* = 8), que é idêntico na simulação. O resistor foi definido pelo comprimento (l = 1000 µm, R = 2,96 MΩ no modelo), não pelo valor de R.

### 6.3 Resultados (ngspice + modelos IHP)

| Grandeza | IHP (novo) | SKY130 (antigo) |
|---|---|---|
| VDD (tt, 27 °C, VS = 3,7 V) | 1,655 V | 1,840 V |
| VDD com VS de 2,67 a 4,3 V | 1,641–1,670 V | 1,83–1,85 V |
| VDD em todos os cantos × −20/27/85 °C | 1,51–1,80 V | — |
| VDD de −20 a 85 °C (tt) | 1,688 → 1,619 V | 1,785 → 1,883 V |
| Regulação de carga, de 0,01 a 20 µA | 1,72 → 1,49 V (~50 mV/década) | ~70 mV/década |
| Consumo próprio | ~58 nA | ~27 nA |
| Corrente para o detector de escuro (XPD) | 5,3 nA | 5,9 nA |
| Partida (degrau de 10 µs) | 90 % em ~15 µs, sem sobressinal | 7,7 µs |
| Partida (rampa de 10 ms, cantos extremos) | liga com VS ≈ 1,0–1,2 V | — |
| VG − VDD | ~0,86 V (efeito de corpo do NMOS HV) | ~0,44 V |

**Custo da mudança:**
- o consumo próprio do regulador dobra (+30 nA);
- é preciso um resistor de ~3 MΩ (rhigh de 1 mm);
- entra um circuito de partida.

**Impacto nos outros testes:**
- **Teste 1:** não muda. A carga de 15 MΩ em VS continua representativa, e o regulador funciona a partir de VS ≈ 2,5 V. Isso cobre o caso só com TRIGGER (VS ≈ 2,67 V).
- **Testes 3 e 4:** os valores esperados mudam. O detector de escuro (bloco G) precisa ser conferido no IHP.

### 6.4 Validação no Virtuoso

- **10/12/2026, teste 2 completo (2a–2d aprovados).** O Virtuoso bate com a simulação ngspice + IHP a poucos mV:
  - **2a:** VDD ≈ 1,66 V em VS = 3,7 V; VG ≈ 2,52 V; I(VS) ≈ 196 nA; I(DK) ≈ 5 nA.
  - **2b:** ~50 mV por década de carga, com VDD > 1,6 V até ~1 µA.
  - **2c:** ~70 mV de −20 a 85 °C.
  - **2d:** parte sozinho e chega a 90 % ~16 µs depois do degrau.
  - A diferença constante de ~6 mV vem do seguidor feito com ng = 6.
- **Problemas de montagem até o 2a passar** (detalhes na tabela da seção 5.3):
  - corpos de NMOS ligados na fonte;
  - terminal de corpo implícito do `rhigh`;
  - limites do PCell (L máximo, campo m).
- **10/12/2026, teste 3a aprovado (3ª rodada).** Limiar do detector de escuro em VIN ≈ 0,424 / 0,355 / 0,262 V a −20 / 27 / 85 °C, cerca de 10 mV abaixo do gabarito ngspice (0,432 / 0,366 / 0,274 V). I(VS) no escuro e com luz bate com o gabarito a ~1 nA. Duas rodadas reprovadas antes:
  - **1ª:** dentro da célula Escuro, o dreno do XLD ia para uma rede interna que acionava os gates do XKD1/XKD2, em vez de ir para dk; o XKD2 drenava VG; e faltava o pino VDD. Sintoma: o detector nunca agia, e I(VS) ficava ~5 nA abaixo do valor com luz (o XPD não tinha por onde conduzir).
  - **2ª:** no TB, o fio do VIN_DC tinha um ponto de solda numa vertical de GND, e o gate do XLD ficava sempre em 0. Sintoma: "escuro" para qualquer VIN, com consumo idêntico ao do gabarito no escuro.
  - Lição: com fios cruzando, um ponto de solda acidental vira curto. Usar wire labels nas redes que atravessam o esquemático.
- **10/12/2026, teste 3b aprovado na 1ª rodada.** O desligamento do estado 0-1 é um AND: com CTRL_LOW = NHIGH = 3,7 V, VDD = 0 e I(VS) ≈ 57,6 nA (gabarito: 57,9 nA). Com só um dos dois sinais alto, VDD fica em ~1,66 V. As chaves comutam com NHIGH ≈ 0,5 V, valor que a varredura fina no ngspice também dá (0,48–0,51 V).
- **10/12/2026, teste 3c aprovado: teste 3 completo.** Nos 5 trechos (luz, escuro, luz, estado 0-1, luz), VDD = 1,66 / 0 / 1,66 / 0 / 1,66 V. DK sobe só no escuro, e no estado 0-1 quem desliga é o bloco F, com DK baixo. O consumo bate com o gabarito: ~196 / 53 / 196 / 58 / 196 nA, com pico de ~1,5 µA na religação. No escuro, VDD desliga ~9,5 µs depois da borda do VIN; o ngspice dá 11,4 µs. A diferença de ~15 % é aceitável, porque o tempo depende de carregar capacitâncias de poucos fF com ~5 nA.
  - **Problema de montagem:** a 1ª rodada parou em 3 ms sem convergir. A bancada não tinha o símbolo `gnd` (nó 0 do Spectre): a rede "GND" era só um nome. Nos testes DC isso passou despercebido, porque as diferenças de tensão saíam certas, mas no degrau de 3,7 V do NHIGH o circuito inteiro "pulou" ~10 V em relação ao nó 0. Lição: toda bancada precisa do `gnd` da analogLib, e o aviso SPECTRE-470 ("No ground node") deve ser tratado como erro.
- **12/12/2026, teste 4 aprovado: Cold-Start inteiro validado no Virtuoso.** O módulo `cold_start_unit` junta as 3 células, e a bancada `cold_start_tb` cobre os 6 casos. Tudo bate com o gabarito IHP (ngspice tt), com VDD ~6–10 mV acima, o mesmo desvio do seguidor visto no teste 2:
  - **4a:** VDD = 1,65 / 1,66 / 1,68 V com VBAT = 2,9 / 3,7 / 4,3 V; regula a partir de ~2,55 V; I(VBAT) ≈ 195 nA.
  - **4b:** limiar em VIN_DC ≈ 0,355 V; 52,5 nA no escuro.
  - **4c:** VDD de 1,694 a 1,625 V entre −20 e 85 °C; I(VBAT) de 185,5 a 214 nA.
  - **4d:** bateria morta: VDD chega a 90 % com TRIGGER ≈ 3,0 V; I(TRIGGER) = 193 nA com 3,3 V; a bateria morta recebe só ~15 pA de fuga.
  - **4e:** marcadores no meio dos 5 trechos: I(VBAT) = 196,3 nA / 35 pA / 61,7 nA / 6 pA / 52,6 nA; I(TRIGGER) = 0 / 193,3 / 0 / 193,4 / 0 nA. Picos de até ~410 µA por ~3 µs nas trocas, iguais aos do ngspice, causados pelas rampas simultâneas de VBAT e CTRL da bancada.
  - **4f:** partida a frio com VDD a 90 % em ~186 µs (ngspice: 191 µs), sem sobressinal.
  - Único problema de montagem: `OSSHNL-109` (célula salva sem Check and Save). Correção: *Check → Hierarchy* na bancada antes de simular.

### 6.5 Layout (IHP SG13G2, Layout XL)

Layout feito bloco a bloco (bias/β-multiplier, desliga, escuro, seletor de fonte) e depois no módulo, com DRC (IHP) e LVS (PVS) célula por célula. Concluído em 15/12/2026. Problemas encontrados, que valem como regra para os próximos módulos:

| Problema | Causa | Correção |
|---|---|---|
| DRC: contato de gate sobre `Activ` / a menos de 0,14 µm dele | Os PCells do IHP não trazem contato de gate | Estender o `GatPoly` para fora do ativo e pôr o contato poli–Metal1 a ≥ 0,14 µm do `Activ` |
| DRC: P+ ou N+ a mais de 20 µm de um tap (latch-up) | Os PCells não trazem contato de corpo | `ntap1` dentro do NWell (ligado em VS) e `ptap1` ao lado dos NMOS (ligado em GND); taps compridos acompanhando as fileiras |
| LVS: VS aberto, redes de NWell soltas | Cada PMOS no seu próprio NWell; metal por cima não liga o poço | Um NWell único cobrindo todos os PMOS e o `ntap1`; conferir com *Mark Net* |
| LVS: `ntap1` como instância sem par | O deck do IHP extrai o tap como dispositivo | Pôr o símbolo `ntap1` (ou `ptap1`) também no esquemático |
| LVS: pinos sem label / *Unattached port label* | Label numa camada inválida (`prBoundary`) ou com a origem sobre metal de dentro de um PCell | Label em `Metal1 text` com a origem sobre uma trilha de `Metal1 drawing` desenhada no próprio nível; apagar terminais "fantasmas" (*Check → Against Source*) |
| LVS: curto GND–TRIGGER no seletor de fonte | Ligação do TRIGGER encostando no GND (o `diodevdd_2kv` tem anel de Metal1 no substrato) | Corrigido; cruzamentos com o anel ou com o GND em Metal2 |

Lição geral do LVS: um único dispositivo ou pino errado faz o relatório parecer "tudo errado"; corrigir primeiro dispositivos e pinos, depois redes.

### 6.6 Validação pós-layout

Extração só de capacitâncias, **desacoplada** (Quantus a partir do PVS, `c_only_decoupled`: cada capacitância parasita vai para o GND, sem acoplamento entre redes), na vista `av_extracted` do `cold_start_unit`. A biblioteca está em [`1_cold_start/virtuoso/`](../1_cold_start/virtuoso/). Em vez de trocar a bancada entre esquemático e extraído, foram refeitos só os 3 casos mais representativos do teste 4, com a vista extraída, e comparados lado a lado com as capturas pré-layout (detalhes em [`1_cold_start/validacao/virtuoso/LEIA-ME.md`](../1_cold_start/validacao/virtuoso/LEIA-ME.md)):

| Caso | Resultado com parasitas |
|---|---|
| 4a (DC × VBAT) | Curvas iguais às do pré-layout, como esperado em DC com extração só C: a netlist do layout está ligada certo |
| 4e (5 estados) | Patamares iguais (≤ 0,3 mV, ≤ 0,2 nA) e picos iguais; religação em 3 ms passou de ~25 µs para ~60–70 µs (critério < 100 µs); sem desligamento falso |
| 4f (partida a frio) | Parte sozinho; 90 % em ~194 µs (pré: ~186 µs), sem sobressinal, sem o salto inicial de VDD e sem o pico de 1,25 µA; final 1,65 V e ~193 nA |

**Conclusão (15/12/2026): o Cold-Start continua funcionando depois do layout.** As capacitâncias só deixam as transições um pouco mais lentas.

Problemas de montagem: a config view criada com o template errado gerou netlist vazia (`OSSHNL-116` e depois `SPECTRE-4080`). Solução mais simples: rodar do esquemático com `av_extracted` antes de `schematic` na *Switch View List*. Na 1ª rodada do 4e, um par errado na `vpwl` de VIN_DC fez VIN cair em rampa; o módulo desligou em VIN ≈ 0,35 V, o mesmo limiar do pré-layout.

---

## Lições do processo (para o relatório)

1. **Confirme cedo os dispositivos que o PDK de destino oferece.** A prova de conceito dependia de um dispositivo (o NMOS nativo) que o PDK final não tem. Uma consulta à lista de dispositivos do PDK de destino, no início, teria evitado o redesenho.
2. **Ter o PDK de destino também no simulador livre** (IHP-Open-PDK no ngspice) permite reproduzir no computador o que o Virtuoso mostra, explorar alternativas e montar gabaritos confiáveis.
3. **Validar por células pequenas, com gabarito**, isolou cada defeito no bloco certo: o corpo das chaves no teste 1, a fonte de nA no teste 2.
4. **Regras de corpo** (PMOS em VS, NMOS em GND) apareceram como causa de falha na v1 e de novo na montagem do Virtuoso: nos testes 1 e 2, foram o erro mais repetido. Elas merecem uma verificação explícita em cada célula.
5. **Simule antes de afirmar que uma alternativa é viável.** A opção 1 parecia simples, mas pedia um transistor de ~2 mm.
6. **Verifique a temperatura junto com o valor nominal.** Um dimensionamento que acerta o VDD a 27 °C pode variar 6× mais na faixa de temperatura do que outro com o mesmo VDD.

## Pendências

- [x] Montar o novo `cs_regulador` no Virtuoso e repetir os casos 2a–2d (aprovados em 10/12/2026).
- [x] Teste 3 no Virtuoso (3a–3c aprovados em 10/12/2026).
- [x] Refazer no IHP os gabaritos dos testes 2 e 3. O detector de escuro funciona sem mudanças: limiar de 0,37 V a 27 °C, igual ao do SKY130 (10/12/2026).
- [x] Refazer no IHP o gabarito do teste 4 (módulo completo e cantos), em 10/12/2026:
  - a célula 1 ganhou versão IHP (`cs_selecao_ihp.spice`, com o diodo `diodevdd_2kv`), que reproduz o teste 1 medido no Virtuoso;
  - tt: VDD = 1,655 V, I(VBAT) = 196 nA, 53 nA no escuro, 61 nA no estado 0-1, partida a 90 % em 0,19 ms;
  - nos 5 cantos de MOS: VDD de 1,54 a 1,76 V, e as correntes quase não mudam (186–204 nA; 52,4–52,7 nA no escuro), porque o β-multiplier depende do resistor, não do Vth;
  - o critério "TRIGGER mínimo" passou de "VDD > 1,6 V" para "VDD a 90 % do valor final", porque nos cantos ff e fs o VDD final fica abaixo de 1,6 V.
- [x] Teste 4 no Virtuoso (4a–4f aprovados em 12/12/2026).
- [x] Layout dos blocos do Cold-Start com DRC e LVS limpos (15/12/2026; ver 6.5).
- [x] Extração de parasitas do `cold_start_unit` e validação pós-layout com os casos 4a, 4e e 4f na vista extraída (aprovada em 15/12/2026; ver 6.6 e [`pos_layout/LEIA-ME.md`](../1_cold_start/validacao/pos_layout/LEIA-ME.md)).
- [ ] Pós-layout, opcional: marcadores de VDD no 4a extraído (2,9 / 3,7 / 4,3 V) e zoom da religação em 3 ms do 4e, para ter os números exatos no relatório; refazer o 4e com extração C **acoplada**, plotando DK e VG, para cobrir o acoplamento de bordas rápidas (a extração feita foi desacoplada).
- [ ] Renomear o pino `CRTL_LOW` → `CTRL_LOW` na célula `cs_selecao`.
- [ ] Oscilador, referência de tensão e comparador: substituir as fontes com nativo antes de levá-los ao Virtuoso.
- [ ] Pendências herdadas da v2: histerese do detector de escuro; R_in com meia luz; fuga do Schottky real; Monte Carlo.
