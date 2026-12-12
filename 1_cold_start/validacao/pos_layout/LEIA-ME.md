# Cold-Start: validação pós-layout (3 testes)

Depois do layout, o módulo `cold_start` é validado com **3 testes**, rodados com a netlist extraída: transistores + capacitâncias parasitas.

## Ideia

**Com extração só de capacitâncias (C), o ponto DC não muda.** Capacitor não conduz em DC, então qualquer diferença em DC entre o esquemático e o extraído indica erro de ligação no layout ou na extração, não efeito parasita. As capacitâncias só aparecem nos **transitórios**:

- tempos de desligar e religar;
- picos nas trocas de estado;
- partida do β-multiplier;
- acoplamento de bordas rápidas (VBAT, TRIGGER, CTRL) em nós de alta impedância, como DK, VG e a pilha. Esses nós trabalham com nA, e poucos fF de acoplamento podem gerar um desligamento falso.

**Os 3 testes:**

| Teste | Tipo | O que fica provado |
|---|---|---|
| P1 | DC | A ligação do layout está certa: tem que dar o mesmo resultado do esquemático |
| P2 | Transiente | Os estados e as transições continuam funcionando com os parasitas, sem desligamento falso |
| P3 | Transiente | O módulo parte sozinho com rampas de TRIGGER rápida, média e lenta |

**Como comparar:**
- Rode cada teste **duas vezes na mesma bancada**: uma com o `cold_start_unit` em vista `schematic` e outra em vista extraída, trocando a vista por uma *config view*.
- A referência principal é a rodada esquemática do próprio Virtuoso, porque o mesmo simulador elimina o desvio de ~6–10 mV entre Spectre e ngspice.
- Os números abaixo são do gabarito ngspice (IHP tt, 27 °C), para orientação.

## Antes de simular

1. **DRC limpo** em cada célula e no `cold_start_unit`.
2. **LVS limpo** no `cold_start_unit`. Sem LVS limpo, a extração não serve.
3. **Extração RC ou só C** com a ferramenta do kit (Quantus, Calibre xACT ou PVS, conforme o servidor). Ela gera uma vista extraída, como `av_extracted`.
4. **Config view da bancada `cold_start_tb`:**
   - crie em *File → New → Cellview*, com tipo `config`;
   - no Hierarchy Editor, deixe `schematic` como padrão e, só para a célula `cold_start_unit`, escolha a vista extraída;
   - no ADE, abra a bancada pela config.

   Para voltar ao esquemático, basta trocar a vista dessa célula de volta para `schematic`.
5. **Símbolo `gnd`** da analogLib na bancada (lição do teste 3c).

## P1: DC, regulação e consumo (cobre 4a e 4c; repete 1a, 2a e 2c)

**Bancada:**
- estado 0-0: CTRL_LOW e CTRL_HIGH na rede VBAT, com wire label `VBAT`;
- `vin` = 0.6 e `vtrg` = 0;
- RL = 12e6 e CL = 10p.

**Análise:**
- DC de `vbat`, de 0 a 4,5 V, passo 10m;
- **Parametric** de temperatura: −20, 27 e 85.

**Plotar:** VDD e I(VBAT) (`/VBAT/PLUS`) × vbat, com 3 curvas cada. Marcadores em vbat = 2,9, 3,7 e 4,3 V.

| Temperatura | VDD @ 2,9 / 3,7 / 4,3 V | I(VBAT) @ 3,7 V | VBAT em que VDD chega a 90 % |
|---|---|---|---|
| −20 °C | 1,678 / 1,688 / 1,702 V | 185,0 nA | 2,42 V |
| 27 °C | 1,644 / 1,655 / 1,670 V | 195,7 nA | 2,35 V |
| 85 °C | 1,607 / 1,619 / 1,638 V | 213,7 nA | 2,26 V |

Pré-layout no Virtuoso (testes 4a e 4c): VDD ≈ 1,694 / 1,661 / 1,625 V e I(VBAT) ≈ 185,5 / 196 / 214 nA a −20 / 27 / 85 °C, com VBAT = 3,7 V.

**Critério:**
- **Extração só C:** igual ao esquemático do Virtuoso, dentro de **±2 mV e ±1 nA**.
- **Extração RC:** VDD dentro de ±5 mV. As correntes são de nA, então a queda nas trilhas é desprezível.
- **Se diferir:** a causa é uma ligação errada (refaça o LVS) ou um valor de resistor diferente (veja o `rhigh` em "Dicas de layout").

## P2: transiente dos estados (cobre 4b, 4d e 4e; repete 1d, 3b e 3c)

É o 4e com **um trecho a mais**: a luz volta em 5 ms. Isso testa a religação depois do escuro.

**Bancada:** a do 4e, com TRIGGER = `vdc` 3.3.

**`vpwl` de VBAT, CTRL_LOW (VCL) e CTRL_HIGH (VCH):** iguais às do 4e, com o último ponto em **6m** em vez de 5m.

| Par | Tempo | VBAT | VCL | VCH |
|---|---|---|---|---|
| 1 | 0 | 3.7 | 3.7 | 3.7 |
| 2 | 1m | 3.7 | 3.7 | 3.7 |
| 3 | 1.01m | 2.8 | 0 | 2.8 |
| 4 | 2m | 2.8 | 0 | 2.8 |
| 5 | 2.01m | 4.3 | 4.3 | 0 |
| 6 | 3m | 4.3 | 4.3 | 0 |
| 7 | 3.01m | 0 | 0 | 0 |
| 8 | 4m | 0 | 0 | 0 |
| 9 | 4.01m | 3.7 | 3.7 | 3.7 |
| 10 | 6m | 3.7 | 3.7 | 3.7 |

**`vpwl` de VIN (6 pares):**

| Par | Tempo | VIN |
|---|---|---|
| 1 | 0 | 0.6 |
| 2 | 4m | 0.6 |
| 3 | 4.01m | 0 |
| 4 | 5m | 0 |
| 5 | 5.01m | 0.6 |
| 6 | 6m | 0.6 |

**Análise:** tran de **6m**, maxstep **1u**.

**Plotar:**
- **Tensões, faixa 1:** VBAT, VIN.
- **Tensões, faixa 2:** VS, VG, DK e VDD (VS, VG e DK são internos: desça na hierarquia).
- **Correntes:** I(VBAT) e I(TRIGGER).
- **Marcadores:** 0,5 / 1,5 / 2,5 / 3,5 / 4,5 / 5,5 ms.
- **Zooms:** um em cada borda de desligar e religar (2, 3, 4 e 5 ms).

**Patamares** (meio de cada trecho; não podem mudar com a extração só C):

| Trecho | Estado | VS | VG | DK | VDD | I(VBAT) | I(TRIGGER) |
|---|---|---|---|---|---|---|---|
| 0–1 ms | 0-0 | 3,70 | 2,51 | 0 | 1,655 | 196 nA | 0 |
| 1–2 ms | 1-0 | 2,68 | 2,51 | 0 | 1,641 | 0 | 193 nA |
| 2–3 ms | 0-1 | 4,30 | 0 | 0 | **0** | 61,5 nA | 0 |
| 3–4 ms | 1-1 | 2,68 | 2,51 | 0 | 1,641 | 0 | 193 nA |
| 4–5 ms | escuro | 3,70 | 0 | 3,70 | **0** | 52,6 nA | 0 |
| 5–6 ms | luz de novo | 3,70 | 2,51 | 0 | 1,655 | 196 nA | 0 |

**Transições** (gabarito ngspice esquemático; tempos medidos a partir do início de cada borda):

| Borda | Evento | Tempo | Detalhe |
|---|---|---|---|
| 1 ms | 0-0 → 1-0 | — | VDD afunda até **1,59 V** e volta; pico de 22 µA da bateria |
| 2 ms | 1-0 → 0-1 | VDD < 0,9 V em **5,2 µs** | VDD sobe até 1,73 V antes de desligar; pico de 44 µA |
| 3 ms | 0-1 → 1-1 | VDD a 90 % em **26 µs** | VS mínimo de 1,74 V; pico de ~400 µA do TRIGGER para a bateria |
| 4 ms | 1-1 → escuro | VDD < 0,9 V em **8,2 µs** | pico de ~380 µA |
| 5 ms | escuro → luz | VDD a 90 % em **25 µs** | — |

**Critério:**
1. **Patamares:** iguais aos do esquemático (±2 mV, ±1 nA).
2. **Sem desligamento falso:** nas bordas de 1 ms e 3 ms, VDD não pode cair abaixo de ~1,4 V por mais que alguns µs. **DK** só pode subir no escuro. Se DK der um pulso nas trocas, há acoplamento das linhas VBAT, TRIGGER ou CTRL no nó DK.
3. **Tempos:** com os parasitas, podem crescer, mas os de desligar devem ficar **< 50 µs** e os de religar **< 100 µs**. Os estados duram de ms a horas, então até 3–4× o pré-layout é aceitável. O que reprova é não desligar ou não religar.
4. **Picos:** da mesma ordem dos do esquemático. Os de ~400 µA vêm da bancada, por causa das rampas simultâneas.

## P3: partida a frio com 3 rampas (cobre 4f; repete 2d e 1c)

O risco principal do layout é o β-multiplier **não partir**: a partida depende de uma fuga de nA (XSL) agindo contra as capacitâncias dos nós. Por isso, o P3 varia a velocidade da rampa.

**Bancada:**
- VBAT = 0;
- CTRL_LOW e CTRL_HIGH = 0, com labels em `GND` ou fontes em 0;
- `vin` = 0.6.

**TRIGGER:** `vpwl` com 3 pares: `0` → 0; `0.1m` → 0; `tr_end` → 3.3.

Use a variável **`tr_end`** no terceiro tempo e faça uma **Parametric** com os três valores abaixo:

| Valor de `tr_end` | Rampa |
|---|---|
| 0.11m | 10 µs |
| 0.2m | 100 µs |
| 10.1m | 10 ms |

**Análise:** tran de **12m**, maxstep **1u**.

**Plotar:** TRIGGER, VS e VDD, e a I(TRIGGER), com 3 curvas cada. Faça um zoom de 0 a 0,4 ms para as rampas rápidas.

| Rampa | VDD começa a subir | VDD a 90 % (1,48 V) | VDD final | Máximo de VDD | Pico de I(TRIGGER) |
|---|---|---|---|---|---|
| 10 µs | 0,108 ms (TRG = 2,8 V) | **0,121 ms**, 11 µs após o fim da rampa | 1,641 V | 1,641 V | 1,9 µA |
| 100 µs | 0,154 ms (TRG = 1,8 V) | **0,192 ms** | 1,641 V | 1,646 V | 1,2 µA |
| 10 ms | 3,27 ms (TRG = 1,05 V) | **9,02 ms** (TRG = 2,94 V) | 1,641 V | 1,641 V | 0,19 µA |

Pré-layout no Virtuoso (4f, rampa de 100 µs): VDD a 90 % em ~186 µs; final 1,649 V; pico de 1,25 µA.

**Critério:**
- **Parte nas 3 rampas.** VDD final igual ao do esquemático, e I(TRIGGER) final ≈ 193 nA.
- **Sem sobressinal** acima de ~1,75 V, que é o limite dos cantos.
- **Tempo até 90 %:** pode crescer com os parasitas, mas deve ficar **< 100 µs** depois do fim da rampa, nas rampas de 10 e 100 µs.
- **Se não partir:** o problema está no circuito de partida (XSC, XSL, XSU) ou em capacitância excessiva nos nós `a`, `b` e `c` do β-multiplier.

## O que os 3 testes não repetem, e por quê

| Caso antigo | Por que não precisa |
|---|---|
| 2b (regulação de carga) | É DC e não muda com capacitâncias; o P1 já confere o regulador |
| 4b (varredura de VIN_DC, limiar) | É DC; o P2 confere o escuro e a volta da luz, e o limiar só mudaria por erro de ligação, que o P1 e o LVS pegam |
| 4c (temperatura) | Está dentro do P1 (Parametric) |
| 4d (varredura de TRIGGER) | O P2 (estados 1-0 e 1-1) e o P3 cobrem o caminho do TRIGGER |
| Cantos de processo | O layout não muda o processo. Se sobrar tempo, repita só o P3 nos cantos ss e ff, porque a partida é o ponto mais sensível |

## Dicas de layout específicas deste módulo

1. **Corpos:**
   - todo `nmosHV` fica no substrato, ligado ao GND, com muitos contatos de substrato (ptap);
   - todo `pmosHV` tem o corpo em VS, então pode ficar **num n-well comum ligado a VS**;
   - as chaves XSB e XST também têm o corpo em VS.
2. **`rhigh` de 1000 µm:**
   - precisa de serpentina, que é o parâmetro `b` (dobras) do PCell;
   - **no IHP, com `b` dobras o `l` passa a ser o comprimento de cada trecho:** o comprimento total é (b+1)·l, mais um pouco por dobra. Por exemplo, **b = 9 e l = 100u** dá 10 trechos de 100 µm, com R ≈ 2,98 MΩ (cerca de +0,7 %, por causa das dobras);
   - **mude também a instância do esquemático** para os mesmos `b` e `l`, senão o LVS falha;
   - resimule o teste 2a para confirmar que VDD praticamente não mudou.
3. **Casamento do β-multiplier:**
   - XN1 e as 8 fingers do XN2 intercalados ou em centróide comum;
   - XP3 e XP4 lado a lado e com a mesma orientação;
   - use dummies nas pontas.
4. **Nós sensíveis** (DK, VG, `a`, `b`, `c`, `r`, a pilha `m1`–`n2`):
   - rotas curtas;
   - **longe das linhas VBAT, TRIGGER e CTRL**, que têm bordas rápidas;
   - não cruze essas linhas por cima deles em metal adjacente.
5. **Chaves XSB e XST e o diodo:**
   - nas trocas passam picos de até ~0,4 mA, então use trilhas de ≥ 1 µm em VBAT, TRIGGER e VS;
   - o `diodevdd_2kv` é uma célula fixa do kit: deixe-o perto do pino TRIGGER.
6. **Anéis de guarda:**
   - ponha anel nos blocos de nA (β-multiplier e pilha);
   - ponha anel entre as chaves PMOS e o resto, contra *latch-up*: nas trocas, VBAT e TRIGGER ficam momentaneamente acima de VS.
7. **Ordem de verificação:** DRC e LVS célula por célula, de baixo para cima, e depois no módulo.

## Arquivos

- Gabarito ngspice: `sim/ihp/tb/ihp_pos_p1.spice`, `ihp_pos_p2.spice` e `ihp_pos_p3_<rampa>.spice`, rodados de dentro de `sim/ihp/tb/`. Os dados ficam em `sim/ihp/dados/ihp_p*.txt`.
- Capturas do Virtuoso: `P1/`, `P2/` e `P3/` nesta pasta. Salve as duas rodadas, esquemático e extraído, ou as duas sobrepostas no mesmo gráfico.
