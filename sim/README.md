# sim/: netlists, testbenches e scripts das figuras

Tudo aqui roda com ngspice 47 + PDK SKY130. A instalação está em [`docs/ambiente_de_simulacao.md`](../docs/ambiente_de_simulacao.md).

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| `blocos/` | **Netlists da versão atual (v2)**, um subcircuito por módulo: `coldstart`, `oscilador`, `referencia`, `comparador`, `threshold_ctrl`, `boost`, `chip` (tudo interligado) e `celula_fv` (modelo da célula) |
| `blocos/coldstart_blocos.spice` | Cold-Start hierárquico em 3 células (`cs_selecao`, `cs_regulador`, `cs_desligamento`) + o `cold_start`, igual à hierarquia proposta para o Virtuoso |
| `blocos_v1/` | v1 congelada; usada só na comparação de balanço de energia v1 × v2 |
| `figs/tb/` | Testbenches; cada um grava seus dados em `figs/dados/` |
| `figs/*.py` | Scripts que geram os gráficos (`graficos*.py`) e os esquemáticos (`esq_*.py`) das pastas de módulo |
| `teste_pdk/` | Teste mínimo para conferir a instalação do ngspice + PDK |
| `.spiceinit` | Configuração do ngspice para o SKY130; toda pasta com testbench precisa de uma cópia |

## Testbenches (`figs/tb/`)

| Prefixo | Módulo | Figuras em |
|---|---|---|
| `cs_t*` | Cold-Start: testes 1–3 (uma célula cada: `cs_t1*`, `cs_t2*`, `cs_t3*`) e teste 4 do módulo (`cs_t4_*`, inclusive cantos de processo) | `1_cold_start/validacao/` |
| `osc_*` | Oscilador | `2_oscilador/` |
| `ref`, `ref_geometria/` | Referência de tensão e varredura de geometria | `3_referencia_de_tensao/` |
| `comp_*` | Comparador | `4_comparador/` |
| `thr` | Battery Threshold Control (com o projeto do divisor externo) | `5_battery_threshold_control/` |
| `boost_*`, `celula` | Boost e célula fotovoltaica | `6_boost/` |
| `int_*`, `balanco_*` | Sistema completo e balanço de energia v1 × v2 (`balanco_*` são gerados por `gera_tb_balanco.py`) | `7_integracao/` |

## Regenerar tudo

Os dados brutos (`figs/dados/*.txt`, ~150 MB) não ficam no repositório.

1. Ajuste a linha `.lib` dos testbenches para o caminho do seu PDK.
2. Gere os testbenches de balanço: em `sim/figs`, rode `python gera_tb_balanco.py`.
3. Simule: em `sim/figs/tb`, rode `ngspice -b <arquivo>.spice` para cada testbench (e em `tb/ref_geometria/`). Os mais longos (`balanco_*`, `int_*`) levam alguns minutos.
4. Gere as figuras: em `sim/figs`, rode:
   - `python graficos.py`: todos os módulos; aceita nomes, por exemplo `python graficos.py boost`;
   - `python graficos_cs_testes.py`: só os gráficos de validação do Cold-Start (as bancadas saem de `esq_coldstart_testes.py`);
   - `python esq_<módulo>.py`: os esquemáticos.

   Requer `numpy`, `matplotlib` e `schemdraw`.
