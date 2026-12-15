# Cold-Start no Virtuoso (IHP SG13G2)

Esta pasta guarda a biblioteca Cadence `Caetano` com as células do Cold-Start: esquemáticos, símbolos, layouts e a vista extraída do módulo. Ela foi copiada do servidor da disciplina em 15/12/2026. Os resultados das simulações estão em [`../validacao/virtuoso/`](../validacao/virtuoso/).

## Células

| Célula | Vistas | Conteúdo |
|---|---|---|
| `cold_start_unit` | schematic, symbol, layout, `av_extracted` | Módulo Cold-Start completo: os 7 blocos abaixo ligados |
| `cold_start_seletor_fonte` | schematic, symbol, layout | Chaves XSB (VBAT → VS) e XST (TRIGGER → VS) e o diodo `diodevdd_2kv` do TRIGGER |
| `cold_start_inversores` | schematic, symbol, layout | Inversores de CTRL_LOW e CTRL_HIGH (geram `nlow` e `nhigh`) |
| `cold_start_bias_na` | schematic, symbol, layout | Fonte de nA: β-multiplier (XP3, XP4, XN1, XN2, `rhigh`), circuito de partida (XSC, XSL, XSU) e espelhos para VG e DK (XPM, XPD) |
| `cold_start_pilha` | schematic, symbol, layout | Pilha de 6 NMOS em diodo que fixa VG |
| `cold_start_seguidor` | schematic, symbol, layout | Seguidor de fonte XMF (VS → VDD) |
| `cold_start_desliga` | schematic, symbol, layout | Desligamento pelos controles (XK1–XK4) |
| `cold_start_escuro` | schematic, symbol, layout | Detector de escuro (XLD, XKD1, XKD2) |
| `cold_start_tb` | schematic, config | Bancada dos testes 4a–4f e do pós-layout |
| `cold_selecao`, `cold_regulador`, `cold_desligamento` | schematic | Células dos testes 1, 2 e 3, montadas antes da divisão em blocos |
| `Inversor` | schematic, symbol, layout | Inversor da biblioteca, referenciado no esquemático do `cold_start_unit` |

A biblioteca do servidor também tem células de outras atividades (amplificador, portas lógicas, oscilador). Elas não foram copiadas.

## Como abrir

**No Virtuoso, com o PDK IHP SG13G2 instalado:**
1. Copie a pasta `Caetano/` para o diretório de trabalho do Cadence.
2. Acrescente ao `cds.lib`:
   ```
   DEFINE Caetano ./Caetano
   ```
3. A biblioteca usa as células `nmosHV`, `pmosHV`, `rhigh`, `diodevdd_2kv`, `ntap1` e `ptap1` do `SG13_dev`, e fontes da `analogLib`.

**Sem Cadence:** os arquivos `.oa` estão no formato OpenAccess e só abrem em ferramentas compatíveis. Os `thumbnail_128x128.png` de cada vista dão uma prévia.

## Observações

- **Vista `av_extracted`:** gerada pelo Quantus a partir do LVS do PVS, com extração **só de capacitâncias, desacoplada** (`c_only_decoupled`): cada capacitância parasita vai para o GND, sem capacitâncias de acoplamento entre redes. As opções usadas estão em `cold_start_unit/av_extracted/CCLFile`.
- **Config views:** a `config` da `cold_start_tb` foi criada com o template errado (lista de vistas de VHDL) e não é usada. Para simular com a vista extraída, abra o ADE pelo esquemático da `cold_start_tb` e ponha `av_extracted` antes de `schematic` na *Switch View List*.
- **Pino `CRTL_LOW`:** o nome com erro de digitação continua nas células; o certo seria `CTRL_LOW`.
