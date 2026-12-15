# Cold-Start (v2: seleção de fonte + regulador + detector de escuro)

**Relatório do módulo:** [`relatorio.md`](relatorio.md), também em [Word](relatorio_cold_start.docx) e [PDF](relatorio_cold_start.pdf).

- `esquematico_blocos.png`: o circuito em nível de transistor, dividido em 3 células:
  - `cs_selecao` (blocos A + B): as chaves do TRIGGER e do VBAT;
  - `cs_regulador` (C + D + E): a fonte de nA (beta-multiplier com partida) espelhada, a pilha de 3 diodos e o seguidor de fonte;
  - `cs_desligamento` (F + G): os pull-downs do estado 0-1 e o **detector de escuro** (XPD, XLD, XKD1, XKD2).

  As células são ligadas por nome de rede, e o esquemático mostra o tipo e o W/L de cada transistor. Serve de guia para redesenhar o circuito no Virtuoso; é gerado por `sim/figs/esq_coldstart_blocos.py`.

  O esquemático já mostra a versão para o **IHP SG13G2**, o PDK do Virtuoso. Esse PDK não tem transistor nativo, então o regulador (célula 2) mudou em relação à prova em SKY130. O netlist IHP do regulador está em [`sim/ihp/blocos/cs_regulador_ihp.spice`](../sim/ihp/blocos/cs_regulador_ihp.spice).
- `validacao/`: **guia para validar no Virtuoso**, em 4 testes complementares:
  - teste 1: `cs_selecao`, de onde vem VS;
  - teste 2: `cs_regulador`, de VS para VDD;
  - teste 3: `cs_desligamento` sobre o regulador já validado, quando VDD desliga;
  - teste 4: o módulo inteiro, inclusive os cantos de processo.

  Cada teste tem a bancada a montar (`testeN_bancada.png`), os gráficos esperados (`testeN_resultados.png`) e os critérios de aprovação. Comece por [`validacao/LEIA-ME.md`](validacao/LEIA-ME.md).
- `virtuoso/`: a **biblioteca Cadence** do Cold-Start (IHP SG13G2), com esquemáticos, símbolos, layouts dos 7 blocos e do módulo, e a vista extraída `av_extracted`. Os testes 1–4 foram aprovados no Virtuoso, e os casos 4a, 4e e 4f também com os parasitas extraídos. Veja [`virtuoso/LEIA-ME.md`](virtuoso/LEIA-ME.md).

**Números principais (SKY130, tt, 27 °C):**
- VDD = 1,84 V (1,83–1,85 V com VBAT de 2,9 a 4,3 V).
- Consumo próprio de ~27 nA; no escuro, ~32 nA.
- Limiar de luz: VIN_DC ≈ 0,37 V.

**Regulador no IHP (ngspice, tt, 27 °C):** VDD = 1,655 V (1,64–1,67 V com VS de 2,67 a 4,3 V; 1,51–1,80 V entre cantos e de −20 a 85 °C); consumo próprio de ~58 nA.

Mudanças da v2:
- detector de escuro;
- pilha com diodos de W = 6 µm (VDD 2,2 → 1,8 V);
- seguidor nativo com L = 4 µm: a fuga com Vgs = 0 caiu de ~0,7 µA para ~10 nA.

- `bibliografia.md`: a referência cujo diagrama embasa este circuito (PDF em `bibliografia/`).
