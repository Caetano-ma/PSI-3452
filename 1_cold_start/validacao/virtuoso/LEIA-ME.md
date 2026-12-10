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
| 4d | VDD, I(TRIGGER) × vtrg | onde VDD passa de 1,6 V; vtrg = 3,3 V |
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

**Teste 2 completo** (regulador redesenhado para o IHP).

**Valores esperados do teste 2 com o regulador do IHP (ngspice, tt, 27 °C):**

| Caso | Esperado (IHP) |
|---|---|
| 2a | VDD = 1,596 / 1,641 / 1,655 / 1,670 V com VS = 2,5 / 2,67 / 3,7 / 4,3 V; VG = 2,51 V; I(VS) = 196 nA (138 da carga + 58 do regulador); I(DK) = 5,3 nA. Cantos: VDD 1,54–1,76 V em VS = 3,7 V |
| 2b | VDD = 1,723 / 1,653 / 1,602 / 1,552 / 1,492 V com 0,01 / 0,15 / 1 / 5 / 20 µA (~50 mV/década) |
| 2c | VDD = 1,688 / 1,651 / 1,619 V, VG = 2,60 / 2,50 / 2,41 V e I(VS) = 185 / 197 / 214 nA a −20 / 27 / 85 °C |
| 2d | VDD chega a 90 % ~15 µs depois do início do degrau, sem sobressinal; final 1,655 V |
