# Ambiente de simulação (ferramentas gratuitas)

| Ferramenta | Versão | Local |
|---|---|---|
| ngspice (simulador SPICE) | 47 | `C:\Users\caean\EDA\Spice64\bin\` (`ngspice.exe` com GUI, `ngspice_con.exe` para modo batch) |
| PDK SkyWater SKY130 (130 nm) | volare c6d73a3 | `C:\Users\caean\EDA\pdk\sky130A\` (`PDK_ROOT` aponta para `C:\Users\caean\EDA\pdk`) |
| Qucs-S (esquemático gráfico → ngspice) | 26.1.1 | `C:\Users\caean\EDA\qucs-s\bin\qucs-s.exe` |
| Manual do ngspice | 47 | `C:\Users\caean\EDA\downloads\ngspice-47-manual.pdf` |

## Como usar o PDK num netlist

```spice
.lib "C:/Users/caean/EDA/pdk/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
```

Corners disponíveis: `tt ss ff sf fs` (e `ll hh hl lh`). Os dispositivos são subcircuitos (instância `X...`), com W e L em µm:

```spice
XN1 d g s b sky130_fd_pr__nfet_g5v0d10v5 W=10 L=1 nf=1   * NMOS 5 V (óxido espesso), para nós em VBAT/VSTOR
XP1 d g s b sky130_fd_pr__pfet_g5v0d10v5 W=10 L=1 nf=1   * PMOS 5 V
XN2 d g s b sky130_fd_pr__nfet_01v8      W=1  L=0.15     * NMOS 1,8 V (núcleo)
XP2 d g s b sky130_fd_pr__pfet_01v8      W=1  L=0.15     * PMOS 1,8 V
```

Outros úteis: `nfet_01v8_lvt`, `pfet_01v8_hvt`, `nfet_05v0_nvt` (nativo, Vth ≈ 0), diodos `diode_pw2nd_05v5`, resistores `res_xhigh_po_*`, capacitores `cap_mim_m3_1`.

Cada pasta de simulação precisa de um `.spiceinit` (copie o de `sim/`), que ativa a compatibilidade com os modelos SKY130.

## Rodar

```
cd sim\teste_pdk
ngspice_con -b teste_mos.spice     (batch, imprime os .meas)
ngspice teste_mos.spice            (interativo, permite plot)
```

A primeira execução leva cerca de 20 s, porque o PDK é grande.

## Qucs-S

Em *File → Application settings / Simulators*, aponte o ngspice para `C:\Users\caean\EDA\Spice64\bin\ngspice_con.exe`. Para usar os transistores SKY130, coloque um bloco *SPICE library* (`.LIB`) com o caminho acima e use componentes *SPICE subcircuit* com os nomes dos dispositivos.
