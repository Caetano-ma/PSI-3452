# Validação do Cold-Start: 3 subtestes + o módulo

O Cold-Start está dividido em **3 células**, mostradas com cores diferentes no [`../esquematico_blocos.png`](../esquematico_blocos.png). Cada célula tem um teste próprio, e um quarto teste valida o módulo inteiro.

| Célula | Blocos | O que faz | Pinos |
|---|---|---|---|
| `cs_selecao` (verde) | A + B | escolhe de onde vem VS: da bateria ou do TRIGGER | VBAT, TRIGGER, CTRL_LOW, CTRL_HIGH → VS, NHIGH |
| `cs_regulador` (azul) | C + D + E | transforma VS em VDD ≈ 1,84 V | VS → VG, DK, VDD |
| `cs_desligamento` (vermelho) | F + G | desliga VDD no escuro e no estado 0-1 | VIN_DC, CTRL_LOW, NHIGH, DK, VG, VDD |

## Como os testes se complementam

```
Teste 1  cs_selecao        VBAT/TRIGGER/CTRL  ──►  VS            "de onde vem VS?"
Teste 2  cs_regulador      VS (fonte ideal)   ──►  VDD           "VS vira VDD?"
Teste 3  cs_regulador + cs_desligamento        ──►  VDD on/off    "quando VDD desliga?"
Teste 4  cold_start (as 3)                     ──►  VDD           "junto dá o mesmo?" + cantos
```

- **Teste 1:** a saída é VS. No teste 2, VS entra por uma fonte ideal, varrida na mesma faixa que o teste 1 produz (2,7 a 4,3 V).
- **Teste 2:** valida o regulador sozinho. O teste 3 reaproveita esse regulador, já aprovado, para gerar VG, DK e VDD de verdade. Por isso o teste 3 tem 2 células: o `cs_desligamento` só faz sentido atuando sobre o regulador.
- **Teste 3:** cobre o que faltava, o desligamento. O NHIGH, que no circuito vem da célula 1, é imposto por fonte.
- **Teste 4:** liga as 3 células e repete as medidas principais pelos pinos externos.
  - Se os testes 1–3 passaram e o 4 não, o problema está na ligação entre as células (nome de rede trocado), não no dimensionamento.
  - No ngspice, o netlist hierárquico dá o mesmo VDD que o netlist plano original. A diferença máxima é de 4·10⁻¹⁰ V.

Cada teste tem dois arquivos nesta pasta:
- `testeN_bancada.png`: como montar a bancada (fontes, cargas, o que medir) e a tabela de casos;
- `testeN_resultados.png`: o "gabarito", com os gráficos esperados e o critério de aprovação de cada caso.

O teste 4 tem ainda o `teste4_cantos.png`, com os 5 cantos de processo.

**Depois do layout:** os casos 4a, 4e e 4f refeitos com os parasitas extraídos estão em [`pos_layout/LEIA-ME.md`](pos_layout/LEIA-ME.md).

> **De onde vêm os números:** os testes 2, 3 e 4 já usam os modelos do **IHP SG13G2**, o PDK do Virtuoso, simulados no ngspice (`sim/ihp/`). Só o teste 1 ainda traz os números do SKY130 (ele já foi aprovado no Virtuoso, e a célula IHP equivalente reproduz o que foi medido lá: VS = 2,68 V vindo do TRIGGER, troca para a bateria em ~3,0 V).
>
> O IHP não tem transistor nativo, então o regulador (célula 2) foi redesenhado com um beta-multiplier. Com isso, o teste 1 difere um pouco do IHP. No SKY130, os Vth e as fugas são outros, e as correntes em nA são as que mais mudam, porque dependem exponencialmente do Vth.
>
> O que deve se manter é o **comportamento**: a forma das curvas, quem conduz em cada estado e as relações (VS = TRIGGER − Vd, VDD = VG − Vgs). A coluna "aceitável" das tabelas dá uma faixa razoável. Se o resultado sair dela, ajuste W/L (dicas no fim) antes de seguir para o próximo teste.

## Montagem no Virtuoso (vale para os 4 testes)

- **Células:** crie uma célula por teste (`tb_cs_selecao`, `tb_cs_regulador`, `tb_cs_desligamento`, `tb_cold_start`) com o símbolo da célula testada. Os pinos têm os mesmos nomes do netlist [`sim/blocos/coldstart_blocos.spice`](../../sim/blocos/coldstart_blocos.spice).
- **Fontes da `analogLib`:**
  - `vdc` nas entradas fixas ou varridas;
  - `vpwl` nos transitórios;
  - `idc` como carga de corrente (teste 2b);
  - `res` e `cap` como carga.
- **Corpos:** todo NMOS tem o corpo em GND, e todo PMOS dentro das células tem o n-well em **VS**.
- **Carga:** `res` + `cap` de VDD a GND fazem o papel do oscilador:
  - RL = 12 MΩ ≈ 0,15 µA;
  - CL = 10 pF.

  No teste 1, a carga fica em VS, com RL = 15 MΩ: equivale ao consumo do regulador mais o do oscilador.
- **Varreduras:**
  - DC: ponha uma variável de projeto no campo `dc` da fonte e varra a variável.
  - Temperatura: *Sweep Variable = Temperature*.
  - Vários valores: *Parametric Analysis*.
- **Correntes:** clique no terminal da fonte no *Direct Plot*. No Spectre, a corrente é positiva **entrando** no terminal +, então a corrente fornecida sai negativa. Os gráficos daqui mostram o módulo.
- **Transitórios:** os picos de corrente nas bordas dos `vpwl` (carga de CL e crowbar dos inversores) são normais. As bordas usadas aqui são de 10 µs.

---

## Teste 1: `cs_selecao` (A + B): de onde vem VS

[`teste1_bancada.png`](teste1_bancada.png) → [`teste1_resultados.png`](teste1_resultados.png)

**Bancada:**
- `vdc` em VBAT, TRIGGER, CTRL_LOW e CTRL_HIGH;
- RL = 15 MΩ + CL = 10 pF de VS a GND;
- NHIGH fica aberto (só observar).

**Como ler CTRL:**
- **"estado X-Y"** = (LOW ativo, HIGH ativo).
- Um sinal ativo é **0 V**; inativo é **= VBAT**.

| Estado | Significado | CTRL_LOW | CTRL_HIGH |
|---|---|---|---|
| 0-0 | normal | VBAT | VBAT |
| 1-0 | bateria baixa | 0 | VBAT |
| 0-1 | bateria cheia | VBAT | 0 |
| 1-1 | bateria morta (power-on) | 0 | 0 |

| Caso | Análise | Fontes | Esperado (SKY130) | Aceitável |
|---|---|---|---|---|
| 1a | DC: VBAT 0→4,5 V | estado 0-0; TRIGGER = 0 | VS = VBAT; I(TRIGGER) = 0 | erro < 10 mV |
| 1b | DC: VBAT 0→4,5 V | estado 1-0 (CTRL_LOW = 0, CTRL_HIGH = VBAT); TRIGGER = 3,3 V | VS = **2,738 V** parado até VBAT ≈ 3 V; I(VBAT) = 0; I(TRIGGER) = 183 nA. Acima de 3,3 V, a bateria assume pelo diodo de corpo de XSB. Em VBAT ≈ 1,1 V aparece um pico de ~6 µA em I(TRIGGER), com VS caindo ~0,13 V: é o crowbar do inversor de CTRL_HIGH, cuja entrada (= VBAT) passa devagar pelo limiar. É normal nesse teste | VS = 3,3 − (0,4…0,7) V; I(VBAT) < 1 nA com VBAT < 3 V |
| 1c | DC: TRIGGER 0→4,5 V | VBAT = 0; estado 1-1 | VS = TRIGGER − 0,56 V | Vd = 0,4–0,7 V |
| 1d | Transiente 4 ms | `vpwl` (tabela abaixo); TRIGGER = 3,3 V | tabela abaixo | VS e NHIGH como na tabela |

**PWL do 1d** (trechos de 1 ms, bordas de 10 µs):

| Trecho | VBAT | CTRL_LOW | CTRL_HIGH | VS | NHIGH | Quem fornece |
|---|---|---|---|---|---|---|
| 0–1 ms: 0-0 | 3,7 | 3,7 | 3,7 | 3,70 | 0 | VBAT, 247 nA |
| 1–2 ms: 1-0 | 2,8 | 0 | 2,8 | 2,74 | 0 | TRIGGER, 183 nA |
| 2–3 ms: 0-1 | 4,3 | 4,3 | 0 | 4,30 | 4,30 | VBAT, 287 nA |
| 3–4 ms: 1-1 | 0 | 0 | 0 | 2,74 | 2,74 | TRIGGER, 183 nA |

(As correntes são VS / 15 MΩ: os inversores sozinhos consomem só pA.)

**Picos nas trocas de estado (normais):** de ~10 a 30 µA em 1 e 2 ms (crowbar dos inversores com CTRL em rampa + carga de CL). Em 3 ms (0-1 → 1-1), VBAT e CTRL_LOW descem juntos de 4,3 V a 0 em 10 µs. Por ~3 µs as duas chaves conduzem ao mesmo tempo, e ~290 µA vão do TRIGGER para a fonte VBAT, com VS caindo até ~1,7 V. É um efeito do ensaio: uma bateria real não cai 4,3 V em 10 µs. Mas mostra que a troca não é *break-before-make*.

**Critério:**
- Nos estados 1-0 e 1-1, a bateria **nunca** fornece corrente.
- NHIGH = 0 nos estados 0-0 e 1-0, e NHIGH = VS nos estados 0-1 e 1-1.

---

## Teste 2: `cs_regulador` (C + D + E): de VS para VDD

[`teste2_bancada.png`](teste2_bancada.png) → [`teste2_resultados.png`](teste2_resultados.png)

**Bancada:**
- `vdc` em VS.
- DK preso em **0 V** por uma `vdc`. Isso faz o papel da luz (o XLD do teste 3 puxaria DK para baixo) e mede a corrente do XPD.
- VG fica aberto.
- RL = 12 MΩ + CL = 10 pF em VDD.

| Caso | Análise | Fontes | Esperado (IHP) | Aceitável |
|---|---|---|---|---|
| 2a | DC: VS 0→4,5 V | DK = 0; RL = 12 MΩ | VDD = 1,641 / 1,655 / 1,678 V com VS = 2,67 / 3,7 / 4,5 V; VG = 2,51 V; I(VS) = 196 nA (138 nA da carga + 58 nA do regulador); I(DK) = 5,3 nA | VDD 1,55–1,8 V, variando < 50 mV entre VS = 2,7 e 4,3 V; consumo próprio < 100 nA |
| 2b | DC: `idc` 10 nA→20 µA puxando de VDD | VS = 3,7 V; **RL removido** | VDD = 1,723 / 1,653 / 1,602 / 1,552 / 1,492 V com 0,01 / 0,15 / 1 / 5 / 20 µA (~50 mV/década) | > 1,6 V até a corrente do oscilador |
| 2c | DC: temperatura −20→85 °C | VS = 3,7 V; RL = 12 MΩ | VDD 1,688 → 1,655 → 1,619 V; VG 2,60 → 2,51 → 2,41 V; I(VS) 185 → 196 → 214 nA | VDD varia < 150 mV |
| 2d | Transiente 1 ms | VS: `vpwl` 0 → 3,7 V em 10 µs, em t = 0,1 ms | VDD chega a 90 % ~16 µs depois do início do degrau, sem sobressinal (a fonte de nA liga sozinha com VS ≈ 1,5 V) | < 50 µs |

**Critério:**
- Acima de VS ≈ 2,6 V, VDD fica plano.
- **VG − VDD ≈ 0,86 V**: é o Vgs do seguidor HV, alto por causa do efeito de corpo (corpo em GND, fonte em ~1,66 V).
- **Virtuoso:** teste 2 aprovado em 10/12/2026 (ver [`virtuoso/LEIA-ME.md`](virtuoso/LEIA-ME.md)).

---

## Teste 3: `cs_desligamento` (F + G), com o regulador do teste 2: quando VDD desliga

[`teste3_bancada.png`](teste3_bancada.png) → [`teste3_resultados.png`](teste3_resultados.png)

**Bancada:**
- `cs_regulador` (já validado) + `cs_desligamento`, ligados por VG, DK e VDD.
- VS = 3,7 V.
- `vdc` em VIN_DC, CTRL_LOW e NHIGH. NHIGH vem da célula 1 no circuito e é imposto aqui.
- RL = 12 MΩ + CL = 10 pF em VDD.

| Caso | Análise | Fontes | Esperado (IHP) | Aceitável |
|---|---|---|---|---|
| 3a | DC: VIN_DC 0→0,8 V, a −20 / 27 / 85 °C | CTRL_LOW = 3,7 V; NHIGH = 0 | VDD liga (passa de 0,9 V) em VIN_DC = 0,43 / **0,37** / 0,27 V. I(VS) no escuro: 40 / 53 / 72 nA; com luz: 185 / 196 / 214 nA | limiar 0,30–0,45 V a 27 °C; VDD = 0 no escuro |
| 3b | DC, 4 pontos | CTRL_LOW e NHIGH ∈ {0; 3,7 V}; VIN_DC = 0,6 V | VDD = 1,655 V nos 3 primeiros; **VDD = 0** só com CTRL_LOW = NHIGH = 3,7 V (estado 0-1), com I(VS) = 58 nA | — |
| 3c | Transiente 5 ms | VIN_DC: 0,6 / **0** / 0,6 / 0,6 / 0,6 V; NHIGH: 0 / 0 / 0 / **3,7** / 0 V (trechos de 1 ms); CTRL_LOW = 3,7 V | VDD = 1,655 / 0 / 1,655 / 0 / 1,655 V; I(VS) = 196 / 53 / 196 / 58 / 196 nA. Desliga em ~11 µs (escuro) e ~3 µs (0-1); religa em ~25 µs | — |

**Critério:**
- No escuro, DK sobe a VS e os pull-downs XKD1/XKD2 zeram VG e VDD.
- No estado 0-1, o AND F (CTRL_LOW alto **e** NHIGH alto) zera VG e VDD.
- Com VDD desligado, o regulador continua consumindo ~53–58 nA: a fonte de nA segue ligada e a corrente do XPM vai para o terra pelos pull-downs. No SKY130 eram ~32–38 nA.
- O bloco F + G (`cs_desligamento`) é o mesmo do SKY130, só com nmosHV (W/L iguais). O limiar do detector quase não mudou no IHP.

---

## Teste 4: módulo `cold_start` completo

[`teste4_bancada.png`](teste4_bancada.png) → [`teste4_resultados.png`](teste4_resultados.png) e [`teste4_cantos.png`](teste4_cantos.png)

**Bancada:**
- o símbolo `cold_start` (as 3 células ligadas pelos nomes de rede);
- `vdc`/`vpwl` em VBAT, TRIGGER, CTRL_LOW, CTRL_HIGH e VIN_DC;
- RL = 12 MΩ + CL = 10 pF em VDD.

| Caso | Análise | Fontes | Esperado (IHP SG13G2 tt) | Repete |
|---|---|---|---|---|
| 4a | DC: VBAT 0→4,5 V | estado 0-0 (CTRL = VBAT); VIN_DC = 0,6 V; TRIGGER = 0 | VDD = 1,644 / 1,655 / 1,670 V com VBAT = 2,9 / 3,7 / 4,3 V; I(VBAT) = 196 nA | 1a + 2a |
| 4b | DC: VIN_DC 0→0,8 V | estado 0-0; VBAT = 3,7 V | limiar 0,364 V; I(VBAT) no escuro = 52,6 nA | 3a |
| 4c | DC: temperatura −20→85 °C | estado 0-0; VBAT = 3,7 V | VDD 1,688 → 1,619 V | 2c |
| 4d | DC: TRIGGER 0→4,5 V | VBAT = 0; CTRL = 0 (estado 1-1) | VDD chega a 90 % do valor final com TRIGGER = 2,97 V; VDD = 1,641 V e I(TRIGGER) = 193 nA com 3,3 V | 1c + 2a |
| 4e | Transiente 5 ms | `vpwl` (tabela abaixo); TRIGGER = 3,3 V | tabela abaixo | 1d + 3c |
| 4f | Transiente 0,6 ms | VBAT = 0; CTRL = 0; TRIGGER: `vpwl` 0 V (até 0,1 ms) → 3,3 V (em 0,2 ms) | VDD segue o TRIGGER e chega a 90 % (1,48 V) em t = 0,19 ms; final 1,641 V | 2d |

**PWL do 4e** (trechos de 1 ms, bordas de 10 µs):

| Trecho | VBAT | CTRL_LOW | CTRL_HIGH | VIN_DC | VS | VDD | I(VBAT) | I(TRIGGER) |
|---|---|---|---|---|---|---|---|---|
| 0-0 normal | 3,7 | 3,7 | 3,7 | 0,6 | 3,70 | 1,655 | 196 nA | 0 |
| 1-0 bateria baixa | 2,8 | 0 | 2,8 | 0,6 | 2,68 | 1,64 | 0 | 193 nA |
| 0-1 bateria cheia | 4,3 | 4,3 | 0 | 0,6 | 4,30 | **0** | 61 nA | 0 |
| 1-1 bateria morta | 0 | 0 | 0 | 0,6 | 2,68 | 1,64 | 0 | 193 nA |
| 0-0 no escuro | 3,7 | 3,7 | 3,7 | **0** | 3,70 | **0** | 53 nA | 0 |

**Cantos de processo:** [`teste4_cantos.png`](teste4_cantos.png) repete 4a–4d nos cantos de MOS tt, ff, ss, fs e sf (resistor típico). A tabela no pé da figura é a faixa a esperar no Virtuoso:

| | Faixa nos 5 cantos (27 °C) |
|---|---|
| VDD @ VBAT 3,7 V | 1,543 – 1,762 V |
| I(VBAT) @ 3,7 V | 186 – 204 nA |
| Limiar VIN_DC | 0,301 – 0,425 V |
| I(VBAT) no escuro | 52,4 – 52,7 nA |
| TRIGGER mínimo (VDD a 90 %) | 2,79 – 3,14 V |
| VDD @ TRIGGER 3,3 V | 1,529 – 1,700 V |

- **Correntes quase fixas:** variam pouco entre os cantos, porque agora são definidas pelo β-multiplier, ou seja, pelo resistor, e não pelo Vth de um nativo, como no SKY130, onde variavam ~8×.
- **VDD e limiar variam mais:** seguem o Vth dos NMOS HV da pilha, do seguidor e do XLD.

---

## Se algo sair da faixa

| Sintoma | Teste | Célula / bloco | Ajuste |
|---|---|---|---|
| Bateria fornece corrente no estado 1-0 | 1b, 1d | `cs_selecao` / B | o n-well das chaves PMOS tem de ser VS, não VBAT; o DTR tem de estar em série com o TRIGGER |
| VS no 1-0 muito abaixo do TRIGGER | 1b, 1c | `cs_selecao` / B | área do diodo DTR (maior → menor queda) |
| NHIGH errado | 1d | `cs_selecao` / A | inversores alimentados por VS, entrada em CTRL_HIGH |
| Corrente do espelho muito alta ou baixa | 2a | `cs_regulador` / C | R do beta-multiplier (rhigh: maior l → menos corrente; I ∝ 1/R) e a razão do XN2 (8×). Confira se o XN2 está com W16/ng = 8 e o corpo em GND |
| VG e VDD não sobem (≈ 0) | 2a, 2d | `cs_regulador` / C | a fonte de nA ficou no estado zero: confira a partida (XSC, XSL, XSU e a rede c) |
| VG muito alto ou baixo | 2a | `cs_regulador` / D | W/L dos diodos (maior W/L → menor VG) ou o número de diodos; corpo dos 6 transistores em GND |
| VDD longe de ~1,66 V com VG certo | 2a | `cs_regulador` / E | o Vth do seguidor; o corpo do XMF tem de estar em GND (em VDD o VDD sobe ~0,38 V) |
| Limiar do escuro fora de 0,3–0,45 V | 3a | `cs_desligamento` / G (+ C) | razão I(XPD)/I(XLD): L do XPD (maior → limiar menor) ou W do XLD (maior → limiar menor) |
| VDD não desliga no estado 0-1 | 3b | `cs_desligamento` / F | é um AND: CTRL_LOW alto **e** NHIGH alto (= CTRL_HIGH baixo) |
| Testes 1–3 passam e o 4 não | 4 | ligação entre células | confira os nomes de rede VS, VG, DK, VDD e NHIGH |

## Arquivos

- **Netlist hierárquico** (as 3 células + o `cold_start`): [`sim/blocos/coldstart_blocos.spice`](../../sim/blocos/coldstart_blocos.spice).
- **Testbenches** em `sim/figs/tb/`:
  - `cs_t1`, `cs_t1_tran`;
  - `cs_t2`, `cs_t2_tran`;
  - `cs_t3`, `cs_t3_tran`;
  - `cs_t4_dc_<canto>`, `cs_t4_estados`, `cs_t4_partida`, `cs_t4_eq` (equivalência hierárquico × plano).
- **Versão IHP** (testes 2, 3 e 4), em `sim/ihp/`:
  - células: [`cs_selecao_ihp.spice`](../../sim/ihp/blocos/cs_selecao_ihp.spice) (diodo `diodevdd_2kv`), [`cs_regulador_ihp.spice`](../../sim/ihp/blocos/cs_regulador_ihp.spice), [`cs_desligamento_ihp.spice`](../../sim/ihp/blocos/cs_desligamento_ihp.spice) e o módulo [`cold_start_ihp.spice`](../../sim/ihp/blocos/cold_start_ihp.spice);
  - testbenches em `sim/ihp/tb/`: `ihp_t1` (conferência da célula 1), `ihp_t2`, `ihp_t2_tran`, `ihp_t3`, `ihp_t3_tran`, `ihp_t4_dc_<canto>`, `ihp_t4_estados`, `ihp_t4_partida`, rodados de dentro dessa pasta por causa do `.spiceinit` com os modelos do IHP.
- **Figuras:** em `sim/figs/`, depois de rodar `ngspice -b` nos testbenches:
  - `python esq_coldstart_testes.py` gera as bancadas;
  - `python graficos_cs_testes.py` gera os resultados.
- No ngspice, os transitórios do teste 1 e do 4e usam `method=gear`. Com o método trapezoidal, a corrente de VBAT mostra um "ringing" numérico que não existe no circuito. No Spectre isso não deve aparecer.
