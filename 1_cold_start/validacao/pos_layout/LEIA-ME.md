# Cold-Start: validação pós-layout

Depois do layout, o módulo `cold_start_unit` é validado refazendo **3 casos do teste 4** com a vista extraída (transistores + capacitâncias parasitas). Cada caso usa **exatamente a mesma bancada e os mesmos gráficos** do teste 4 pré-layout. A comparação é feita com as capturas lado a lado: as de antes estão em [`../virtuoso/teste4/`](../virtuoso/teste4/) e as novas ficam **na mesma pasta de cada caso**, com o sufixo `_extraido` (por exemplo, `virtuoso/teste4/4a/4a_extraido.png`).

## Por que estes 3 casos

**Com extração só de capacitâncias (C), o ponto DC não muda.** Capacitor não conduz em DC. Então uma diferença em DC entre o extraído e o esquemático indica erro de ligação no layout ou na extração, não efeito parasita. As capacitâncias só aparecem nos **transitórios**: tempos de desligar e religar, picos nas trocas, partida do β-multiplier e acoplamento de bordas rápidas em nós de nA (DK, VG, a pilha).

| Caso | Tipo | O que fica provado | Cobre também |
|---|---|---|---|
| **4a** | DC, VBAT 0→4,5 V | O layout está ligado certo: regulação e consumo iguais aos do esquemático | 4c (a temperatura só desloca a mesma curva DC) |
| **4e** | Transiente dos 5 estados | Estados e trocas funcionam com os parasitas, sem desligamento falso por acoplamento no DK | 4b (o escuro e o detector), 4d (o caminho do TRIGGER, nos estados 1-0 e 1-1) |
| **4f** | Partida a frio | O β-multiplier parte sozinho com as capacitâncias reais dos nós | — |

Os casos 4b, 4c e 4d são DC. Com extração só C, eles só mudariam por erro de ligação, que o LVS e o 4a já pegam.

## Antes de simular

1. **DRC e LVS limpos no `cold_start_unit`**: sem LVS limpo, a extração não serve.
2. **Extração só C** (Quantus a partir do PVS). O plano era com acoplamento; a extração feita foi **desacoplada** (`c_only_decoupled`, capacitâncias para o GND). Ela cobre os atrasos e a partida, mas não o acoplamento de bordas rápidas no DK e no VG; para isso, refaça com C acoplada:
   - nó de referência `GND`;
   - saída *Extracted View*, com o nome `av_extracted`.
3. **Fazer a bancada usar a vista extraída**, sem config view:
   - abra o ADE direto do esquemático da `cold_start_tb`;
   - em *Setup → Environment*, ponha `av_extracted` **antes** de `schematic` na *Switch View List*. Por exemplo: `spectre av_extracted schematic veriloga ahdl`;
   - o netlister passa a usar `av_extracted` em toda célula que tiver essa vista (só o `cold_start_unit`) e `schematic` no resto.
   - **Confirme no netlist** (*Simulation → Netlist → Display*) que aparecem capacitores parasitas. Se não aparecerem, a bancada ainda está no esquemático.
4. **Símbolo `gnd`** da analogLib na bancada.

## 4a: DC × VBAT

**Bancada:**
- estado 0-0: CTRL_LOW e CTRL_HIGH na rede VBAT, com wire label `VBAT`;
- `vin` = 0.6 e `vtrg` = 0;
- RL = 12 MΩ e CL = 10 pF em VDD.

**Análise:** DC de `vbat`, de 0 a 4,5 V, passo 10m.

**Plotar:** VDD e I(VBAT) × vbat, com marcadores em 2,9, 3,7 e 4,3 V.

| | Pré-layout (Virtuoso) | Critério do extraído |
|---|---|---|
| VDD @ 2,9 / 3,7 / 4,3 V | ≈ 1,65 / 1,66 / 1,68 V | igual, ±2 mV |
| I(VBAT) @ 2,6 / 3,7 / 4,5 V | ≈ 193 / 195 / 204 nA | igual, ±1 nA |
| VDD começa a subir / regula | VBAT ≈ 0,32 V / ≈ 2,55 V | igual |

Se diferir, a causa é uma ligação errada (refaça o LVS) ou um valor de resistor diferente (veja o `rhigh` em "Dicas de layout").

## 4e: transiente dos estados (5 ms)

**Bancada:** a do 4e, com TRIGGER = `vdc` 3.3 e os mesmos `vpwl` em VBAT, CTRL_LOW, CTRL_HIGH e VIN_DC. A tabela dos `vpwl` está em [`../LEIA-ME.md`](../LEIA-ME.md), no teste 4.

**Análise:** tran de 5m, maxstep 1u.

**Plotar** (as mesmas capturas do 4e):
- **Tensões:** VBAT, VS, VDD e **também DK e VG**. São internos: desça na hierarquia ou use os nomes das redes do extraído.
- **Correntes:** I(VBAT) e I(TRIGGER).
- **Marcadores:** 0,5 / 1,5 / 2,5 / 3,5 / 4,5 ms.

| Trecho | VDD pré-layout | I(VBAT) | I(TRIGGER) |
|---|---|---|---|
| 0-0 (0,5 ms) | 1,661 V | 196,3 nA | ~0 |
| 1-0 (1,5 ms) | 1,647 V | ~0 | 193,3 nA |
| 0-1 (2,5 ms) | 0 | 61,7 nA | ~0 |
| 1-1 (3,5 ms) | 1,647 V | ~0 | 193,4 nA |
| escuro (4,5 ms) | 0 | 52,6 nA | ~0 |

Picos nas trocas, pré-layout: ~23 µA (1 ms) e ~44 µA (2 ms) da bateria; ~410 µA (3 ms) e ~380 µA (4 ms) do TRIGGER para a bateria.

**Critério:**
1. **Patamares** iguais aos do pré-layout (±2 mV, ±1 nA).
2. **Sem desligamento falso:**
   - nas bordas de 1 ms e 3 ms, VDD não pode cair abaixo de ~1,4 V por mais que alguns µs;
   - **DK só pode subir no escuro (4–5 ms)**. Um pulso no DK nas outras trocas indica acoplamento das linhas VBAT, TRIGGER ou CTRL no nó DK.
3. **Tempos:** podem crescer com os parasitas, mas desligar deve levar **< 50 µs** e religar **< 100 µs**. O gabarito ngspice esquemático dá 5 µs (desligar em 2 ms), 26 µs (religar em 3 ms) e 8 µs (desligar no escuro).
4. **Picos:** da mesma ordem dos do pré-layout.

## 4f: partida a frio

**Bancada:**
- VBAT = 0 e CTRL = 0;
- TRIGGER em `vpwl`: 0 V até 0,1 ms e 3,3 V em 0,2 ms (rampa de 100 µs).

**Análise:** tran de 0,6m, maxstep 1u.

**Plotar:** TRIGGER, VS e VDD, e a I(TRIGGER).

| | Pré-layout (Virtuoso) | Critério do extraído |
|---|---|---|
| VDD começa a subir | ~153 µs | parecido |
| VDD a 90 % (1,48 V) | ~186 µs | **< 300 µs**, ou seja, < 100 µs após o fim da rampa |
| VDD final | 1,649 V | igual, ±2 mV |
| Sobressinal | nenhum | VDD < ~1,75 V |
| I(TRIGGER) | pico ~1,25 µA, final ~191 nA | final igual |

**Se não partir:** o problema está no circuito de partida (XSC, XSL, XSU) ou em capacitância excessiva nos nós `a`, `b` e `c` do β-multiplier.

**Opcional,** se houver tempo: repetir o 4f com rampa de 10 µs (`0.11m`) e de 10 ms (`10.1m`, tran de 12m). A partida é o ponto mais sensível aos parasitas. O gabarito ngspice esquemático está em `sim/ihp/tb/ihp_pos_p3_*.spice`: 90 % em 0,121 ms e 9,02 ms.

## Dicas de layout específicas deste módulo

1. **Corpos:**
   - todo `nmosHV` fica no substrato, ligado ao GND por `ptap1`;
   - todo `pmosHV` tem o corpo em VS, então fica **num NWell comum ligado a VS** por `ntap1`;
   - as chaves XSB e XST também têm o corpo em VS.
2. **`rhigh` de 1000 µm:**
   - precisa de serpentina, que é o parâmetro `b` (dobras) do PCell;
   - **no IHP, com `b` dobras o `l` passa a ser o comprimento de cada trecho:** o total é (b+1)·l, mais um pouco por dobra. Por exemplo, **b = 9 e l = 100u** dá R ≈ 2,98 MΩ (calculado pelo modelo, cerca de +0,7 %);
   - **mude também a instância do esquemático** para os mesmos `b` e `l`, senão o LVS falha.
3. **Casamento do β-multiplier:** XN1 e as 8 fingers do XN2 intercalados; XP3 e XP4 lado a lado, com a mesma orientação.
4. **Nós sensíveis** (DK, VG, `a`, `b`, `c`, `r`, a pilha `m1`–`n2`): rotas curtas e longe das linhas VBAT, TRIGGER e CTRL.
5. **Chaves XSB e XST e o diodo:** trilhas de ≥ 1 µm em VBAT, TRIGGER e VS (picos de até ~0,4 mA). O `diodevdd_2kv` tem um anel de Metal1 no GND: cruze-o em Metal2.

Os problemas de DRC e LVS encontrados no layout estão no [registro do projeto](../../../docs/registro_do_projeto.md), seção 6.5.
