# Cold-Start (v2: seleção de fonte + regulador + detector de escuro)

- `esquematico.png`: o circuito em nível de transistor. Contém:
  - as chaves do TRIGGER e do VBAT;
  - a referência de nA espelhada;
  - a pilha de 3 diodos;
  - o seguidor de fonte nativo;
  - os pull-downs do estado 0-1;
  - o **detector de escuro** (XPD, XLD, XKD1, XKD2), novo na v2 e destacado em azul.
- `esquematico_blocos.png`: o mesmo circuito dividido em 7 blocos (A–G), ligados por nome de rede, com o tipo e o W/L de cada transistor. Serve de guia para redesenhar o esquemático no Virtuoso; é gerado por `sim/figs/esq_coldstart_blocos.py`.
- `validacao/`: **guia para validar no Virtuoso**. Cada bloco (A–G) é testado sozinho e depois o módulo inteiro, com o testbench a montar, o gráfico esperado e o critério de aprovação de cada medida. O módulo inteiro é visto em:
  - `modulo_1_dc.png`: regulação de linha, de carga e de temperatura, e partida a frio pelo TRIGGER;
  - `modulo_2_luz_escuro.png`: detector de escuro;
  - `modulo_3_estados.png`: os 4 estados de CTRL + escuro;
  - `modulo_4_partida.png`: transitórios de partida;
  - `modulo_5_cantos.png`: cantos de processo.

  Comece por [`validacao/LEIA-ME.md`](validacao/LEIA-ME.md).

**Números principais (SKY130, tt, 27 °C):**
- VDD = 1,84 V (1,83–1,85 V com VBAT de 2,9 a 4,3 V).
- Consumo próprio de ~27 nA; no escuro, ~32 nA.
- Limiar de luz: VIN_DC ≈ 0,37 V.

Mudanças da v2:
- detector de escuro;
- pilha com diodos de W = 6 µm (VDD 2,2 → 1,8 V);
- seguidor nativo com L = 4 µm: a fuga com Vgs = 0 caiu de ~0,7 µA para ~10 nA.

- `bibliografia.md`: a referência cujo diagrama embasa este circuito (PDF em `bibliografia/`).
