# Resultados do Virtuoso, caso a caso

Cada pasta recebe as capturas de tela de um caso. O resultado é comparado com o gabarito do `testeN_resultados.png`, e o critério de cada caso está em [`../LEIA-ME.md`](../LEIA-ME.md).

**Nome sugerido:** `<caso>_<o que aparece>.png`, por exemplo `1b_vs_ibat_itrg.png`. Se precisar, use mais de uma imagem por caso.

## O que capturar em cada caso

O ideal é deixar o cursor ou um marcador (**V**) nos pontos citados, para dar para ler o valor na imagem.

| Caso | Curvas na captura | Ponto para marcar |
|---|---|---|
| 1a | VS, I(VBAT), I(TRIGGER) × vbat | vbat = 3,7 V |
| 1b | VS, I(VBAT), I(TRIGGER) × vbat | vbat = 2,0 e 3,3 V |
| 1c | VS, I(TRIGGER), I(VBAT) × vtrg | vtrg = 3,3 V |
| 1d | V(VBAT), VS, NHIGH (uma faixa) e I(VBAT), I(TRIGGER) (outra) × tempo | meio de cada trecho de 1 ms |
| 2a | VDD, VG × VS; I(VS), I(DK) × VS | VS = 2,5 e 3,7 V |
| 2b | VDD × corrente da `idc` (eixo X em log) | 0,15 / 1 / 5 µA |
| 2c | VDD, VG, I(VS) × temperatura | −20 / 27 / 85 °C |
| 2d | VS, VG, VDD × tempo | onde VDD chega a 90 % |
| 3a | VDD, I(VS) × VIN_DC (as 3 temperaturas) | onde VDD passa de 0,9 V |
| 3b | os 4 valores de VDD e I(VS); pode ser uma tabela do ADE | — |
| 3c | VIN_DC, NHIGH (uma faixa) e VDD, DK, VG (outra) × tempo | meio de cada trecho |
| 4a | VDD, I(VBAT) × vbat | vbat = 2,9 / 3,7 / 4,3 V |
| 4b | VDD, I(VBAT) × VIN_DC | limiar e VIN_DC = 0 |
| 4c | VDD × temperatura | −20 / 85 °C |
| 4d | VDD, I(TRIGGER) × vtrg | onde VDD chega a 90 % do valor final; vtrg = 3,3 V |
| 4e | VBAT, VS, VDD e I(VBAT), I(TRIGGER) × tempo | meio de cada trecho |
| 4f | TRIGGER, VS, VDD × tempo | onde VDD chega a 90 % |

Cantos de processo, se o PDK tiver: a mesma captura de 4a–4d com uma curva por canto, salva na pasta do caso.

## Situação

| Caso | Situação | Observação |
|---|---|---|
| 1a | ✅ aprovado | VS = VBAT; I(VBAT) = VBAT/15 MΩ (300 nA em 4,5 V); I(TRIGGER) = 0. A chave XSB liga em ~0,47 V, contra ~0,8 V no SKY130: o Vth do PMOS é menor, e isso não afeta a faixa de uso |
| 1b | ✅ aprovado (3ª rodada) | Defeito da 1ª rodada: o corpo dos PMOS P1 (XSB) e P0 (XST) estava ligado na fonte; passou para VS. Agora: VS = 2,68 V parado de 0 a 3 V; I(VBAT) ≈ 0 até ~2,9 V; I(TRIGGER) ≈ 0,18 µA. Pico de ~12 µA em VBAT ≈ 1,03 V (6,3 µA no SKY130) com VS caindo para 2,56 V: é o crowbar do inversor de CTRL_HIGH com a entrada passando devagar pelo limiar, esperado nesse teste. A bateria assume em ~3,0 V (3,2 V no SKY130), com VS = VBAT − 0,27 V em 4,5 V. Pendente: corrigir o nome do pino CRTL_LOW → CTRL_LOW |
| 1c | ✅ aprovado | VS = TRIGGER − ~0,63 V (3,87 V em 4,5 V; 0,56 V no SKY130); a dobra fica em TRIGGER ≈ 1,1 V (1,3 V no SKY130); I(TRIGGER) = VS/15 MΩ (≈ 260 nA em 4,5 V); I(VBAT) = 0 |
| 1d | ✅ aprovado (2ª rodada) | VS = 3,70 / 2,67 / 4,30 / 2,67 V; NHIGH (fio `high`) = 0 / 0 / 4,30 / 2,67 V. I(TRIGGER) = 178,6 nA no estado 1-0, exatamente VS/15 MΩ, então a bateria não fornece nada (o estado 1-1 já tinha sido coberto pelo 1c). Picos nas trocas parecidos com os do SKY130: ~28 µA em 1 ms, ~45 µA em 2 ms; em 3 ms, ~400 µA do TRIGGER para a VBAT por ~3 µs, com VS mínimo de ~1,75 V (SKY130: 290 µA e 1,69 V), efeito das rampas simultâneas de 10 µs |

**Teste 1 completo.** Pendente na célula: renomear o pino `CRTL_LOW` → `CTRL_LOW`.

| Caso | Situação | Observação |
|---|---|---|
| 2a | ✅ aprovado (2ª rodada, regulador redesenhado para o IHP) | VDD = ~1,645 / 1,66 / 1,68 V com VS = 2,6 / 3,7 / 4,5 V; VG ≈ 2,52 V; I(VS) ≈ 196 nA; regula a partir de VS ≈ 2,6 V e a fonte de nA parte sozinha (~0,5 V). Tudo dentro do gabarito IHP abaixo. Defeitos corrigidos na montagem: corpo do XN2, dos 6 diodos e do seguidor ligados na fonte (passaram para GND; o bloco E ganhou um pino GND); netlist falhava com `OSSGLD-102` porque o terminal de corpo implícito `bn` do rhigh apontava para `sub!` (propriedade `bn` = GND no R0); símbolo do bloco E regenerado ficou sobreposto à carga (afastado). I(DK) (pino DK do bloco C, `/I1/dk`) ≈ 5–6 nA a partir de VS ≈ 0,75 V (esperado 5,3 nA). Como a VDK tem 0 V, o Spectre/APS a troca por um curto (`vabsshort`) e não grava a corrente dela: plote a corrente no pino da instância. 1ª rodada (❌): com nmosHV no lugar dos nativos, a fonte de nA ficava cortada (VDD ≈ 0,22 V) |
| 2b | ✅ aprovado | VDD = ~1,729 / 1,66 / 1,609 / 1,56 / 1,50 V com 0,01 / 0,15 / 1 / 5 / 20 µA (esperado 1,723 / 1,653 / 1,602 / 1,552 / 1,492 V; o XMF com ng = 6 soma ~6 mV). ~50 mV por década, sem degrau; > 1,6 V até ~1 µA. I(VS) = il + ~60 nA (≈ 70 nA em 10 nA; 20,06 µA em 20 µA): toda a carga passa pelo seguidor e o consumo próprio não muda |
| 2c | ✅ aprovado | De −20 a 85 °C: VDD = ~1,695 → 1,66 → 1,625 V (variação de ~70 mV, limite 150 mV); VG = 2,60 → 2,51 → 2,41 V; I(VS) = 186 → 197 → 214 nA. Bate com o esperado (1,688 / 1,651 / 1,619 V + ~6 mV do ng = 6; 185 / 197 / 214 nA) |
| 2d | ✅ aprovado | VS de 0 a 3,7 V em 10 µs (t = 100–110 µs): o regulador parte sozinho. VG sobe devagar até ~0,2 V e acelera em t ≈ 104 µs (VS ≈ 1,5 V), quando a fonte de nA liga; VDD começa em ~105,5 µs e chega a 90 % (~1,49 V) em ~116 µs, ou seja, ~16 µs após o início do degrau (esperado ~15 µs; limite 50 µs). Final: VG ≈ 2,51 V, VDD ≈ 1,66 V, sem sobressinal |

**Teste 2 completo** (regulador redesenhado para o IHP). **Teste 3 completo** (10/12/2026).

| Caso | Situação | Observação |
|---|---|---|
| 3a | ❌ reprovado (1ª rodada) | VDD fica em ~1,66 V (27 °C) para qualquer VIN_DC, de 0 a 0,8 V, e I(VS) não varia nada com VIN_DC (181 / 191 / 207 nA a −20 / 27 / 85 °C). Esse I(VS) é exatamente o valor com luz menos a corrente do XPD (~5 nA): o XPD não conduz, então o DK do regulador não está ligado ao DK do bloco G (XLD e XKD). Corrigir a ligação DK entre as células (de preferência com wire label) e conferir VIN_DC e NHIGH destacando a rede. **Causa achada na célula Escuro:** o dreno do XLD (N0) ia para uma rede interna (net1) que acionava os gates do XKD1/XKD2, em vez de ir para o pino dk; o pino dk ia para o dreno do N1; o N2 drenava VG; e faltava o pino VDD. Correto: XLD D = dk; XKD1 D = VG, G = dk; XKD2 D = VDD, G = dk |
| 3a | ❌ reprovado (2ª rodada) | Escuro corrigido. Agora o caso escuro bate exatamente com o gabarito: VDD = 0 e I(VS) = 40,3 / 52,6 / 71,8 nA (gabarito: 40,2 / 52,6 / 71,7). Mas o circuito fica "no escuro" para qualquer VIN_DC até 0,8 V: o gate do XLD não recebe VIN. Suspeita: o fio do VIN_DC no TB tem um ponto de solda na vertical de GND (x ≈ 610), curto-circuitando a fonte VIN |
| 3a | ✅ aprovado (3ª rodada) | Curto do VIN_DC desfeito e redes nomeadas (VDD, VS). Limiar (VDD passa de 0,9 V) em VIN ≈ 0,424 / 0,355 / 0,262 V a −20 / 27 / 85 °C (gabarito: 0,432 / 0,366 / 0,274; ~10 mV abaixo nas três). I(VS): escuro 40,3 / 52,6 / 71,8 nA, luz ≈ 185 / 196 / 214 nA (iguais ao gabarito). VDD com luz ≈ 1,70 / 1,67 / 1,63 V. Pouco antes do limiar, I(VS) sobe ~5 nA: é o XLD começando a conduzir a corrente do XPD. Capturas: `teste3/3a/-20_graus.png`, `27_graus.png`, `85_graus.png`; bancada: `teste3/TB.png` |
| 3b | ✅ aprovado | DC de vnh (0 → 3,7 V; gráfico ampliado em 0–0,9 V) com Parametric de vcl em 6 valores (0 a 3,7 V). Com vnh = 0: VDD ≈ 1,66 V e I(VS) ≈ 196 nA para qualquer vcl. Com vcl = 0: VDD fica em ~1,66 V para qualquer vnh. Com vcl > 0 e vnh acima de ~0,5 V: VDD = 0 e I(VS) ≈ 57,6 nA (gabarito: 57,9). Uma varredura fina no ngspice dá a mesma forma: VDD cai em vnh = 0,48–0,51 V conforme vcl, e a curva vcl = 0 fica plana. Ou seja, o bloco F se comporta como um AND. Capturas: `teste3/3b/VDD.png`, `teste3/3b/IS.png` |
| 3c | ✅ aprovado (2ª rodada) | 1ª rodada: parou em 3 ms sem convergir, porque a bancada não tinha o símbolo `gnd` da analogLib (log: "No connections to node 0" e SPECTRE-470), e o circuito inteiro flutuou no degrau do NHIGH. Com o terra: VDD = 1,66 / 0 / 1,66 / 0 / 1,66 V e VG = 2,52 / 0 / 2,52 / 0 / 2,52 V nos 5 trechos. DK fica alto (3,7 V) só no escuro e baixo no estado 0-1. I(VS) ≈ 192 / 50 / 192 / 58 / 192 nA (leitura do gráfico, ±3 nA; gabarito: 196 / 53 / 196 / 58 / 196). Pico de ~1,5 µA na religação (gabarito: 1,46 µA). Zoom do escuro: VG cai ~7,6 µs e VDD ~9,5 µs depois do início da borda do VIN (gabarito: 8,8 e 11,4 µs) |

| Caso | Situação | Observação |
|---|---|---|
| 4a | ✅ aprovado | Módulo `cold_start_unit` (as 3 células) com bancada `cold_start_tb`; estado 0-0 com CTRL_LOW e CTRL_HIGH na rede VBAT. VDD ≈ 1,65 / 1,66 / 1,68 V com VBAT = 2,9 / 3,7 / 4,3 V (gabarito tt: 1,644 / 1,655 / 1,670), ~8 mV acima, o mesmo desvio do seguidor visto no teste 2. VDD começa a subir em VBAT ≈ 0,32 V e regula a partir de ~2,55 V (gabarito: 2,52 V). I(VBAT) ≈ 193 / 195 / 204 nA em 2,6 / 3,7 / 4,5 V (gabarito: 196 nA em 3,7 V), com a mesma dobra em ~0,75 V (~68 nA). 1ª tentativa: netlist falhou com `OSSHNL-109` (célula salva sem Check and Save). Captura: `teste4/4a/4a_testbench.png` |
| 4b | ✅ aprovado | Mesma bancada, DC de vin (0 → 0,8 V) com VBAT = 3,7 V. Limiar (VDD passa de 0,9 V) em VIN_DC ≈ 0,355 V (gabarito tt: 0,364 V; no 3a o Virtuoso deu os mesmos 0,355 V). I(VBAT) ≈ 52,5 nA no escuro (gabarito: 52,6), o degrau para ~58 nA entre 0,22 e 0,30 V, e ~196 nA com luz (gabarito: 196). VDD com luz ≈ 1,66 V. Captura: `teste4/4b/4b_tb.png` |
| 4c | ✅ aprovado | DC de temperatura (−20 → 85 °C) com VBAT = 3,7 V e VIN_DC = 0,6 V. VDD ≈ 1,694 / 1,661 / 1,625 V a −20 / 27 / 85 °C (gabarito tt: 1,688 / 1,655 / 1,619; ~6 mV acima, o mesmo desvio do 2c). Variação de ~70 mV, quase linear. I(VBAT) ≈ 185,5 / 196 / 214 nA (gabarito: 185 / 196 / 214), subindo com a temperatura (corrente PTAT do β-multiplier). Captura: `teste4/4c/4c_tb.png` |
| 4d | ✅ aprovado (2ª captura) | Estado 1-1 (CTRL_LOW e CTRL_HIGH em GND, VBAT = 0), DC de vtrg 0 → 4,5 V. VDD começa a subir em TRIGGER ≈ 0,78 V (gabarito: 0,78), ≈ 0,74 / 1,12 V em 2,0 / 2,5 V (gabarito: 0,74 / 1,13), chega a 90 % (~1,48 V) em ≈ 3,0 V (gabarito: 2,97) e vale ≈ 1,652 / 1,667 V em 3,3 / 4,5 V (gabarito: 1,641 / 1,659; ~10 mV acima). I(TRIGGER) ≈ 106 / 193 / 196,5 nA em 2,0 / 3,3 / 4,5 V (gabarito: 106 / 193 / 197), com a dobra da fonte de nA em ~1,35 V (a do 4a, deslocada pela queda do diodo). Na 1ª captura (substituída) foi plotada a I(VBAT): 0 a ~15 pA, ou seja, a bateria morta não drena nada (só a fuga da chave XSB desligada). Captura: `teste4/4d/4d_tb.png` |
| 4e | ✅ aprovado | Transiente de 5 ms com `vpwl` em VBAT, CTRL_LOW, CTRL_HIGH e VIN; TRIGGER = 3,3 V. Marcadores no meio de cada trecho (0,5 / 1,5 / 2,5 / 3,5 / 4,5 ms): VDD = 1,661 / 1,647 / 0 / 1,647 / 0 V (gabarito: 1,655 / 1,641 / 0 / 1,641 / 0); I(VBAT) = 196,3 nA / 35 pA / 61,7 nA / 6 pA / 52,6 nA (gabarito: 196 / 0 / 61,5 / 0 / 52,6 nA); I(TRIGGER) = 1,3 pA / 193,3 nA / 1,8 pA / 193,4 nA / 1,8 pA (gabarito: 0 / 193 / 0 / 193 / 0 nA). Ou seja: no 1-0 a bateria baixa não fornece nada, e no 0-1 o consumo de repouso é 61,7 nA. Picos nas trocas iguais aos do gabarito: ~23 µA (1 ms) e ~44 µA (2 ms) da bateria; ~410 µA (3 ms) e ~380 µA (4 ms) do TRIGGER para a bateria por ~3 µs (gabarito: 22 / 44 / 404 / 384 µA), causados pelas rampas simultâneas de VBAT e CTRL da bancada. Capturas: `teste4/4e/tensão.png`, `correntes.png`, `corrente_0.5ms.png` … `corrente_4.5ms.png` |
| 4f | ✅ aprovado | Partida a frio: VBAT = 0, CTRL = 0, TRIGGER em rampa de 0 a 3,3 V entre 0,1 e 0,2 ms. VDD fica em 0 até ~153 µs (gabarito: 154 µs), salta para ~0,6 V (partida do β-multiplier), segue o TRIGGER e chega a 90 % (~1,48 V) em ~186 µs (gabarito: 191 µs), sem sobressinal; final ≈ 1,649 V (gabarito: 1,641). I(TRIGGER): pico de ~1,25 µA em ~158 µs (gabarito: 1,20 µA em 157 µs), patamar de ~0,4 µA enquanto VDD sobe (recarga do CL) e final ≈ 191 nA (gabarito: 193). VS interno não foi plotado. Capturas: `teste4/4f/tensão.png`, `corrente.png` |

**Teste 4 completo (12/12/2026): o módulo Cold-Start inteiro está validado no Virtuoso com o IHP SG13G2.**

**Pós-layout (vista `av_extracted`, extração só C desacoplada, `c_only_decoupled`: capacitâncias parasitas para o GND, sem acoplamento entre redes):** os casos 4a, 4e e 4f refeitos com a mesma bancada; capturas `*_extraido.png` ao lado das originais. Plano em [`../pos_layout/LEIA-ME.md`](../pos_layout/LEIA-ME.md).

| Caso | Situação | Observação |
|---|---|---|
| 4a extraído | ✅ curvas iguais (valores finos pendentes) | VDD e I(VBAT) × VBAT idênticos ao pré-layout na leitura do gráfico: I(VBAT) começa em ~0,3 V, dobra em ~0,75 V (~68 nA), ~193 nA em 2,6 V e ~204 nA em 4,5 V; VDD começa a subir em ~0,33 V e regula a partir de ~2,57 V. Esperado em DC com extração só C; prova que a netlist do layout está ligada certo. Falta ler VDD com marcadores (escala do gráfico até 4,75 V) para o critério de ±2 mV. 1ª tentativa: `SPECTRE-4080` (netlist vazia), porque o ADE rodava por uma config view com a lista de vistas errada; resolvido rodando do esquemático com `av_extracted` na *Switch View List*. Captura: `teste4/4a/4a_extraido.png` |
| 4e extraído | ✅ aprovado (2ª rodada) | 1ª rodada inválida: o 2º par da `vpwl` de VIN_DC estava em 0, e VIN caiu em rampa de 0,6 a 0 V em 4 ms. O módulo desligou em VIN ≈ 0,35 V (~1,65 ms), o mesmo limiar do 4b, ou seja, o detector de escuro funciona após o layout. 2ª rodada, marcadores (0,5 / 1,5 / 2,5 / 3,5 / 4,5 ms): VDD = 1,66128 / 1,6471 / 0 / 1,64706 / 0 V (pré-layout: 1,661 / 1,647 / 0 / 1,647 / 0); I(VBAT) = 196,45 nA / 35 pA / 61,86 nA / 6 pA / 52,80 nA (pré: 196,3 / 35 pA / 61,7 / 6 pA / 52,6); I(TRIGGER) = 1,4 pA / 193,47 nA / 0,9 pA / 193,50 nA / 2,5 pA (pré: 1,3 pA / 193,3 / 1,8 pA / 193,4 / 1,8 pA). Diferenças ≤ 0,3 mV e ≤ 0,2 nA. Picos iguais: ~20 / 45 / 405 / 375 µA. Única mudança visível: a religação em 3 ms (0-1 → 1-1) ficou mais lenta, com VDD chegando a 1,65 V em ~60–70 µs (pré-layout: ~25 µs; gabarito ngspice: 26 µs), dentro do critério de < 100 µs; é o efeito esperado das capacitâncias extraídas. Desligamentos em 2 ms e 4 ms continuam rápidos, sem desligamento falso nas outras trocas. DK e VG não foram plotados. Capturas: `teste4/4e/*_extraido.png` |
| 4f extraído | ✅ aprovado | Partida a frio com a mesma rampa (TRIGGER 0 → 3,3 V entre 0,1 e 0,2 ms). Leitura do gráfico: VDD começa a subir em ~155 µs (pré-layout: ~153 µs), sobe sem o salto inicial para ~0,6 V que aparecia no pré-layout, chega a 90 % (1,48 V) em ~194 µs (pré: ~186 µs) e fica em ~1,65 V (pré: 1,649 V), sem sobressinal. I(TRIGGER): pequenas oscilações de 10–40 nA entre 125 e 150 µs (carga das capacitâncias parasitas com a rampa), depois um vale largo de ~575 nA em ~188 µs (≈ CL·dVDD/dt, a recarga do CL de 10 pF) e final de ~193 nA (pré: ~191). O pico estreito de ~1,25 µA do pré-layout, causado pelo salto de VDD, não aparece. Critérios atendidos: parte sozinho, 90 % a ~94 µs do início da rampa (< 100 µs após o fim), sem sobressinal, valores finais iguais. Capturas: `teste4/4f/tensão_extraido.png`, `corrente_extraido.png` |

**Pós-layout aprovado (15/12/2026):** com a vista extraída, os patamares DC e dos estados ficam iguais ao pré-layout (≤ 0,3 mV, ≤ 0,2 nA), o módulo parte sozinho e as únicas mudanças são transitórias e dentro dos critérios: religação em 3 ms do 4e de ~25 para ~60–70 µs e partida do 4f ~8 µs mais lenta e mais suave.

**Valores esperados do teste 2 com o regulador do IHP (ngspice, tt, 27 °C):**

| Caso | Esperado (IHP) |
|---|---|
| 2a | VDD = 1,596 / 1,641 / 1,655 / 1,670 V com VS = 2,5 / 2,67 / 3,7 / 4,3 V; VG = 2,51 V; I(VS) = 196 nA (138 da carga + 58 do regulador); I(DK) = 5,3 nA. Cantos: VDD 1,54–1,76 V em VS = 3,7 V |
| 2b | VDD = 1,723 / 1,653 / 1,602 / 1,552 / 1,492 V com 0,01 / 0,15 / 1 / 5 / 20 µA (~50 mV/década) |
| 2c | VDD = 1,688 / 1,651 / 1,619 V, VG = 2,60 / 2,50 / 2,41 V e I(VS) = 185 / 197 / 214 nA a −20 / 27 / 85 °C |
| 2d | VDD chega a 90 % ~15 µs depois do início do degrau, sem sobressinal; final 1,655 V |
