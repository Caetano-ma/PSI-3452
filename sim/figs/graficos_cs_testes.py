"""Graficos esperados dos 4 testes de validacao do Cold-Start (3 celulas + modulo).
Bancadas: esq_coldstart_testes.py.  Simulacoes: sim/figs/tb/cs_t*.spice -> dados/cs_t*.txt
Saida: 1_cold_start/validacao/teste*_resultados.png e teste4_cantos.png

Os testes 2 e 3 usam os modelos do IHP SG13G2 (PDK do Virtuoso), simulados por
sim/ihp/tb/ihp_t2*.spice e ihp_t3*.spice -> sim/ihp/dados/ihp_t*.txt.
Os testes 1 e 4 tambem: o teste 4 usa sim/ihp/tb/ihp_t4*.spice (modulo
sim/ihp/blocos/cold_start_ihp.spice). O teste 1 ainda e do SKY130.
"""
from util import *

nA, uA, ms = 1e9, 1e6, 1e3
CANTOS = ['tt', 'ff', 'ss', 'fs', 'sf']
EST_CANTO = {'tt': ('#111', '-'), 'ff': (C[1], '--'), 'ss': (C[0], '--'),
             'fs': (C[3], ':'), 'sf': (C[4], '-.')}
CZ_ESTADO = '#f1f1f1'
DADOS_IHP = os.path.join(RAIZ, 'sim', 'ihp', 'dados')


def ler_ihp(nome):
    """mesmo formato do ler(), com os dados IHP: 'cs_t2a.txt' -> sim/ihp/dados/ihp_t2a.txt"""
    return ler(os.path.join(DADOS_IHP, nome.replace('cs_', 'ihp_')))


def at(d, k, x):
    return float(np.interp(x, d['_x'], d[k]))


def media(d, k, t0, t1):
    """media de k no miolo do intervalo [t0, t1] (descarta 20 % de cada borda)."""
    a, b = t0 + 0.2 * (t1 - t0), t1 - 0.2 * (t1 - t0)
    m = (d['_x'] >= a) & (d['_x'] <= b)
    return float(np.mean(d[k][m]))


def cruza(x, y, nivel):
    """primeiro x em que y passa de nivel (subindo)."""
    i = np.argmax(y > nivel)
    return float(np.interp(nivel, [y[i - 1], y[i]], [x[i - 1], x[i]])) if i > 0 else float('nan')


def criterio(a, txt, loc=(0.02, 0.97), va='top', ha='left'):
    a.text(*loc, txt, transform=a.transAxes, fontsize=7.5, va=va, ha=ha, color='#222',
           bbox=dict(boxstyle='round,pad=0.35', fc='#f6f6f6', ec='#999', lw=0.8))


def faixas(a, segs, y_txt=None, escuro=()):
    """faixas alternadas p/ separar os estados de um transiente, com o nome no topo."""
    for i, (t0, t1, nome) in enumerate(segs):
        if i % 2:
            a.axvspan(t0, t1, color=CZ_ESTADO, lw=0, zorder=0)
        if nome in escuro:
            a.axvspan(t0, t1, color='#d9d9d9', lw=0, zorder=0)
        if y_txt is not None:
            a.text((t0 + t1) / 2, y_txt, nome, ha='center', va='bottom', fontsize=8, color='#333')


def fmt(v, casas=2):
    if abs(v) < 0.5 * 10 ** -casas:
        v = 0.0
    return f'{v:.{casas}f}'.replace('.', ',')


# =================================================================== Teste 1
def teste1():
    a_, b_, c_, d_ = (ler(f'cs_t1{k}.txt') for k in 'abcd')
    fig = plt.figure(figsize=(13, 10))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.15, 1, 0.75])
    ax1, ax2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :]); ax4 = fig.add_subplot(gs[2, :], sharex=ax3)

    # (1a, 1b, 1c) de onde vem VS
    ax1.plot(a_['_x'], a_['v(vs)'], color=C[0], lw=2, label='1a: varre VBAT, estado normal (TRIGGER = 0)')
    ax1.plot(b_['_x'], b_['v(vs)'], color=C[1], lw=2, ls='--', label='1b: varre VBAT, estado 1-0 (TRIGGER = 3,3 V)')
    ax1.plot(c_['_x'], c_['v(vs)'], color=C[2], lw=2, ls='-.', label='1c: varre TRIGGER, VBAT = 0')
    ax1.plot([0, 4.5], [0, 4.5], color='#aaa', lw=0.8, ls=':')
    v1b = at(b_, 'v(vs)', 2.0); v1c = at(c_, 'v(vs)', 3.3)
    ax1.annotate(f'{fmt(v1b, 3)} V = 3,3 − Vd', (2.0, v1b), (0.6, 3.35), fontsize=8,
                 arrowprops=dict(arrowstyle='->', color='#555', lw=0.8))
    ax1.plot(3.3, v1c, 'o', color=C[2], ms=5)
    ax1.set(xlabel='tensão varrida: VBAT (1a, 1b) ou TRIGGER (1c)  (V)', ylabel='V(VS) (V)', xlim=(0, 4.5), ylim=(0, 4.7),
            title='1a–1c. VS em função de quem alimenta')
    ax1.legend(loc='lower right', fontsize=8)
    criterio(ax1, 'OK se: 1a VS = VBAT;\n1b VS ≈ 2,74 V parado até VBAT ≈ 3 V (cai ~0,13 V\n     em VBAT ≈ 1,1 V: crowbar do inversor);\n1c VS = TRIGGER − ~0,56 V')

    # (1b) correntes: a troca de fonte
    x = b_['_x']
    ax2.semilogy(x, np.maximum(b_['ib'], 1e-14) * nA, color=C[0], lw=2, label='I(VBAT)')
    ax2.semilogy(x, np.maximum(b_['it'], 1e-14) * nA, color=C[1], lw=2, ls='--', label='I(TRIGGER)')
    ax2.axvline(3.3, color='#888', lw=0.8, ls=':')
    ax2.text(3.26, 2e-3, 'VBAT = TRIGGER', fontsize=7.5, color='#555', rotation=90, va='bottom', ha='right')
    ip = int(np.argmax(b_['it']))
    ax2.annotate(f'pico de {fmt(b_["it"][ip] * uA, 1)} µA: crowbar do inversor de\nCTRL_HIGH (a entrada = VBAT passa devagar\n'
                 'pelo limiar; no circuito real ela chaveia rápido)', (x[ip], b_['it'][ip] * nA), (1.75, 600),
                 fontsize=7.5, arrowprops=dict(arrowstyle='->', color='#555', lw=0.8))
    ax2.set(xlabel='VBAT (V)  [caso 1b: estado 1-0, TRIGGER = 3,3 V]', ylabel='corrente (nA, escala log)', xlim=(0, 4.5),
            ylim=(1e-4, 3e4), title='1b. Quem fornece a corrente de VS (carga 15 MΩ)')
    ax2.legend(loc='center left', fontsize=8)
    criterio(ax2, f'OK se: I(VBAT) ≈ 0 (pA) e I(TRIGGER) ≈ {fmt(at(b_, "it", 2.0) * nA, 0)} nA\n'
             'enquanto VBAT < ~3 V; acima de ~3,2 V a bateria\nassume pelo diodo de corpo de XSB', loc=(0.02, 0.03), va='bottom')

    # (1d) transiente dos 4 estados
    t = d_['_x'] * ms
    segs = [(0, 1, '0-0  normal\nVBAT = 3,7'), (1, 2, '1-0  LOW\nVBAT = 2,8'),
            (2, 3, '0-1  HIGH\nVBAT = 4,3'), (3, 4, '1-1  bateria morta\nVBAT = 0')]
    faixas(ax3, segs, y_txt=4.75); faixas(ax4, segs)
    ax3.plot(t, d_['v(vbat)'], color='#888', lw=1.4, ls=':', label='V(VBAT)')
    ax3.plot(t, d_['v(vs)'], color=C[0], lw=2, label='V(VS)')
    ax3.plot(t, d_['v(nhigh)'], color=C[1], lw=1.6, ls='--', label='V(NHIGH)')
    for t0, t1, _ in segs:
        v = media(d_, 'v(vs)', t0 / ms, t1 / ms)
        ax3.text((t0 + t1) / 2, v + 0.12, f'VS = {fmt(v)}', ha='center', fontsize=8, color='#111')
    ax3.set(ylabel='tensão (V)', ylim=(-0.2, 5.5), title='1d. Transiente: os 4 estados de CTRL (TRIGGER = 3,3 V sempre presente)')
    ax3.legend(loc='center right', fontsize=8, ncol=1, bbox_to_anchor=(1.0, 0.35))
    ax4.plot(t, d_['ib'] * nA, color=C[0], lw=2, label='I(VBAT)')
    ax4.plot(t, d_['it'] * nA, color=C[1], lw=2, ls='--', label='I(TRIGGER)')
    ax4.set(xlabel='tempo (ms)', ylabel='corrente (nA)', xlim=(0, 4), ylim=(-20, 330))
    ax4.legend(loc='upper right', fontsize=8)
    criterio(ax4, 'OK se: NHIGH = 0 em 0-0 e 1-0; NHIGH = VS em 0-1 e 1-1;\nem 1-0 e 1-1 só o TRIGGER fornece corrente',
             loc=(0.01, 0.95))
    plt.setp(ax3.get_xticklabels(), visible=False)
    fig.suptitle('Teste 1: cs_selecao (A + B). Resultados esperados (SKY130 tt, 27 °C)', fontweight='bold')
    salvar(fig, 'csv', 'teste1_resultados.png')


# =================================================================== Teste 2
def teste2():
    a_, b_, c_, d_ = (ler_ihp(f'cs_t2{k}.txt') for k in 'abcd')
    fig, ax = plt.subplots(2, 3, figsize=(15, 8.6))
    (p1, p2, p3), (p4, p5, p6) = ax

    x = a_['_x']
    p1.plot(x, a_['v(vg)'], color=C[1], lw=2, ls='--', label='V(VG)')
    p1.plot(x, a_['v(vdd)'], color=C[0], lw=2, label='V(VDD)')
    p1.plot([0, 4.5], [0, 4.5], color='#aaa', lw=0.8, ls=':')
    for vs in (2.67, 3.7):
        p1.plot(vs, at(a_, 'v(vdd)', vs), 'o', color=C[0], ms=5)
        p1.annotate(f'{fmt(at(a_, "v(vdd)", vs), 3)} V', (vs, at(a_, 'v(vdd)', vs)), (vs, 1.25),
                    fontsize=8, ha='center', arrowprops=dict(arrowstyle='->', color='#555', lw=0.8))
    p1.set(xlabel='V(VS) (V)', ylabel='tensão (V)', xlim=(0, 4.5), ylim=(0, 3), title='2a. Regulação: VDD em função de VS')
    p1.legend(loc='upper left', fontsize=8)
    criterio(p1, 'OK se: VDD = 1,64–1,67 V\npara VS ≥ 2,67 V; VG ≈ 2,51 V', loc=(0.97, 0.03), va='bottom', ha='right')

    p2.plot(x, a_['is'] * nA, color=C[0], lw=2, label='I(VS)  (total, com RL)')
    p2.plot(x, a_['idk'] * nA, color=C[2], lw=2, ls='-.', label='I(DK)  (corrente do XPD)')
    p2.set(xlabel='V(VS) (V)', ylabel='corrente (nA)', xlim=(0, 4.5), title='2a. Consumo do regulador')
    p2.legend(loc='upper left', fontsize=8)
    i37 = at(a_, 'is', 3.7) * nA; ir = at(a_, 'v(vdd)', 3.7) / 12e6 * nA
    criterio(p2, f'Em VS = 3,7 V: I(VS) = {fmt(i37, 0)} nA\n= {fmt(ir, 0)} nA da carga + {fmt(i37 - ir, 0)} nA do regulador;\n'
             f'I(DK) = {fmt(at(a_, "idk", 3.7) * nA, 1)} nA', loc=(0.97, 0.03), va='bottom', ha='right')

    xi = b_['_x'] * uA
    p3.semilogx(xi, b_['v(vdd)'], color=C[0], lw=2, label='V(VDD)')
    for il in (0.15, 1, 5, 20):
        v = float(np.interp(il, xi, b_['v(vdd)']))
        p3.plot(il, v, 'o', color=C[0], ms=5)
        p3.text(il * 1.12, v + 0.012, f'{fmt(v, 3)} V', fontsize=8)
    p3.axvline(0.15, color='#888', lw=0.8, ls=':')
    p3.text(0.16, 1.47, 'carga de RL\n(0,14 µA)', fontsize=7.5, color='#555')
    p3.set(xlabel='corrente puxada de VDD (µA)  [RL removido]', ylabel='V(VDD) (V)', ylim=(1.45, 1.8),
           title='2b. Regulação de carga (idc em VDD)')
    criterio(p3, 'OK se: cai ~50 mV por década;\n> 1,6 V até ~1 µA', loc=(0.97, 0.97), va='top', ha='right')

    xt = c_['_x']
    p4.plot(xt, c_['v(vg)'], color=C[1], lw=2, ls='--', label='V(VG)')
    p4.plot(xt, c_['v(vdd)'], color=C[0], lw=2, label='V(VDD)')
    for tt in (-20, 27, 85):
        p4.text(tt, at(c_, 'v(vdd)', tt) - 0.05, fmt(at(c_, 'v(vdd)', tt), 3), ha='center', fontsize=8)
    p4.set(xlabel='temperatura (°C)', ylabel='tensão (V)', ylim=(1.5, 2.75), title='2c. Temperatura (VS = 3,7 V)')
    p4.legend(loc='center left', fontsize=8)
    criterio(p4, 'OK se: VDD varia < 150 mV\n(1,69 → 1,62 V); VG cai ~1,8 mV/°C', loc=(0.97, 0.5), va='center', ha='right')

    p5.plot(xt, c_['is'] * nA, color=C[0], lw=2, label='I(VS)')
    p5.plot(xt, c_['idk'] * nA, color=C[2], lw=2, ls='-.', label='I(DK)')
    for tt in (-20, 27, 85):
        p5.text(tt, at(c_, 'is', tt) * nA + 8, fmt(at(c_, 'is', tt) * nA, 0), ha='center', fontsize=8)
    p5.set(xlabel='temperatura (°C)', ylabel='corrente (nA)', title='2c. Consumo × temperatura')
    p5.legend(loc='center left', fontsize=8)
    criterio(p5, 'Sobe com T: a corrente do\nbeta-multiplier é PTAT (∝ T)', loc=(0.97, 0.5), va='center', ha='right')

    t = d_['_x'] * ms
    p6.plot(t, d_['v(vs)'], color='#888', lw=1.4, ls=':', label='V(VS)')
    p6.plot(t, d_['v(vg)'], color=C[1], lw=2, ls='--', label='V(VG)')
    p6.plot(t, d_['v(vdd)'], color=C[0], lw=2, label='V(VDD)')
    t90 = cruza(d_['_x'], d_['v(vdd)'], 0.9 * d_['v(vdd)'][-1]) * ms
    p6.axvline(t90, color='#888', lw=0.8, ls=':')
    p6.text(t90 + 0.01, 0.4, f'VDD a 90 %:\n{fmt((t90 - 0.1) * 1e3, 1)} µs após VS', fontsize=8)
    p6.set(xlabel='tempo (ms)', ylabel='tensão (V)', xlim=(0, 0.3), ylim=(-0.1, 4.0), title='2d. Partida: degrau em VS')
    p6.legend(loc='upper right', fontsize=8)
    fig.suptitle('Teste 2: cs_regulador (C + D + E). Resultados esperados (IHP SG13G2 tt, 27 °C; DK = 0 V; RL = 12 MΩ)',
                 fontweight='bold')
    salvar(fig, 'csv', 'teste2_resultados.png')


# =================================================================== Teste 3
def teste3():
    fig = plt.figure(figsize=(14, 9.5))
    gs = fig.add_gridspec(3, 3, height_ratios=[1.2, 0.8, 1])
    p1, p2, p3 = (fig.add_subplot(gs[0, i]) for i in range(3))
    p4 = fig.add_subplot(gs[1, :]); p5 = fig.add_subplot(gs[2, :], sharex=p4)

    est = {-20: (C[0], '--'), 27: ('#111', '-'), 85: (C[1], '-.')}
    for tt, (cor, ls) in est.items():
        d = ler_ihp(f'cs_t3a_{tt}.txt'); x = d['_x']
        lim = cruza(x, d['v(vdd)'], 0.9)
        p1.plot(x, d['v(vdd)'], color=cor, ls=ls, lw=2, label=f'{tt} °C  (liga em {fmt(lim)} V)')
        p1.plot(lim, 0.9, 'o', color=cor, ms=5)
        p2.semilogy(x, d['is'] * nA, color=cor, ls=ls, lw=2,
                    label=f'{tt} °C: {fmt(at(d, "is", 0) * nA, 1)} → {fmt(at(d, "is", 0.6) * nA, 0)} nA')
    p1.axhline(0.9, color='#aaa', lw=0.8, ls=':')
    p1.set(xlabel='V(VIN_DC) (V)', ylabel='V(VDD) (V)', xlim=(0, 0.8), ylim=(-0.05, 2.1),
           title='3a. Detector de escuro: VDD × luz')
    p1.legend(loc='upper left', fontsize=8)
    criterio(p1, 'OK se: VDD = 0 no escuro e 1,66 V\ncom luz; limiar 0,27–0,43 V', loc=(0.97, 0.03), va='bottom', ha='right')
    p2.set(xlabel='V(VIN_DC) (V)', ylabel='I(VS) (nA)', xlim=(0, 0.8), title='3a. Consumo no escuro × com luz')
    p2.legend(loc='lower right', fontsize=8)

    # 3b: tabela verdade
    p3.axis('off')
    linhas = []
    for cl, arq in (('0', 'cs_t3b_cl0.txt'), ('3,7 V', 'cs_t3b_cl3.7.txt')):
        d = ler_ihp(arq)
        for i, nh in enumerate(('0', '3,7 V')):
            linhas.append([cl, nh, f'{fmt(d["v(vdd)"][i], 3)} V', f'{fmt(d["is"][i] * nA, 1)} nA',
                           'desliga (0-1)' if d['v(vdd)'][i] < 0.5 else 'liga'])
    tb = p3.table(cellText=linhas, colLabels=['CTRL_LOW', 'NHIGH', 'V(VDD)', 'I(VS)', ''], loc='center',
                  cellLoc='center', colWidths=[0.2, 0.17, 0.2, 0.2, 0.25])
    tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 1.9)
    for (r, c), cel in tb.get_celld().items():
        cel.set_edgecolor('#bbb')
        if r == 0:
            cel.set_text_props(weight='bold'); cel.set_facecolor('#eee')
        elif linhas[r - 1][-1] != 'liga':
            cel.set_facecolor('#fbe3e6')
    p3.set_title('3b. Desligamento por estado (VIN_DC = 0,6 V)')
    p3.text(0.5, 0.08, 'OK se: VDD = 0 só com CTRL_LOW = NHIGH = alto\n(estado 0-1: o boost não pode rodar)',
            transform=p3.transAxes, ha='center', fontsize=8,
            bbox=dict(boxstyle='round,pad=0.35', fc='#f6f6f6', ec='#999', lw=0.8))

    # 3c: transiente
    d = ler_ihp('cs_t3c.txt'); t = d['_x'] * ms
    segs = [(0, 1, 'luz'), (1, 2, 'escuro'), (2, 3, 'luz'), (3, 4, 'NHIGH alto\n(0-1)'), (4, 5, 'luz')]
    faixas(p4, segs, y_txt=4.05); faixas(p5, segs)
    p4.plot(t, d['v(nhigh)'], color=C[1], lw=1.6, ls='--', label='V(NHIGH)  (estímulo)')
    p4.plot(t, d['v(vin_dc)'], color=C[3], lw=2, ls=':', label='V(VIN_DC)  (estímulo)')
    p4.set(ylabel='estímulos (V)', ylim=(-0.2, 4.7), title='3c. Transiente: escuro e estado 0-1 desligam VDD; religa sozinho')
    p4.legend(loc='center left', fontsize=8, bbox_to_anchor=(0.0, 0.55))
    p5.plot(t, d['v(dk)'], color=C[2], lw=1.6, ls='-.', label='V(DK)')
    p5.plot(t, d['v(vg)'], color=C[1], lw=1.6, ls='--', label='V(VG)')
    p5.plot(t, d['v(vdd)'], color=C[0], lw=2.2, label='V(VDD)')
    for t0, t1, _ in segs:
        v = media(d, 'v(vdd)', t0 / ms, t1 / ms); i = media(d, 'is', t0 / ms, t1 / ms) * nA
        p5.text((t0 + t1) / 2, 2.55, f'VDD = {fmt(v)} V\nI(VS) = {fmt(i, 0)} nA', ha='center', fontsize=8)
    p5.set(xlabel='tempo (ms)', ylabel='respostas (V)', xlim=(0, 5), ylim=(-0.2, 4.0))
    p5.legend(loc='upper right', fontsize=8, ncol=3)
    plt.setp(p4.get_xticklabels(), visible=False)
    fig.suptitle('Teste 3: cs_desligamento (F + G) com o cs_regulador já validado. Resultados esperados '
                 '(IHP SG13G2 tt; VS = 3,7 V; CTRL_LOW = 3,7 V)', fontweight='bold')
    salvar(fig, 'csv', 'teste3_resultados.png')


# =================================================================== Teste 4
def teste4():
    fig = plt.figure(figsize=(14, 10))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 0.75, 1.05])
    p1 = fig.add_subplot(gs[0, :]); p2 = fig.add_subplot(gs[1, :], sharex=p1)
    p3 = fig.add_subplot(gs[2, 0]); p4 = fig.add_subplot(gs[2, 1])

    d = ler_ihp('cs_t4e.txt'); t = d['_x'] * ms
    segs = [(0, 1, '0-0  normal\nVBAT = 3,7'), (1, 2, '1-0  LOW\nVBAT = 2,8'), (2, 3, '0-1  HIGH\nVBAT = 4,3'),
            (3, 4, '1-1  bat. morta\nVBAT = 0'), (4, 5, 'escuro\nVIN_DC = 0')]
    faixas(p1, segs, y_txt=4.75, escuro=(segs[-1][2],)); faixas(p2, segs, escuro=(segs[-1][2],))
    p1.plot(t, d['v(vbat)'], color='#888', lw=1.4, ls=':', label='V(VBAT)')
    p1.plot(t, d['v(x1.vs)'], color=C[1], lw=1.6, ls='--', label='VS (interno)')
    p1.plot(t, d['v(vdd)'], color=C[0], lw=2.2, label='V(VDD)')
    for t0, t1, _ in segs:
        v = media(d, 'v(vdd)', t0 / ms, t1 / ms)
        p1.text((t0 + t1) / 2, v + 0.12, f'VDD = {fmt(v)}', ha='center', fontsize=8)
    p1.set(ylabel='tensão (V)', ylim=(-0.2, 5.6), title='4e. Transiente: os 4 estados + escuro (TRIGGER = 3,3 V; VIN_DC = 0,6 V até 4 ms)')
    p1.legend(loc='center right', fontsize=8, bbox_to_anchor=(1.0, 0.3))
    p2.plot(t, d['ib'] * nA, color=C[0], lw=2, label='I(VBAT)')
    p2.plot(t, d['it'] * nA, color=C[1], lw=2, ls='--', label='I(TRIGGER)')
    for t0, t1, _ in segs:
        ib, it = media(d, 'ib', t0 / ms, t1 / ms) * nA, media(d, 'it', t0 / ms, t1 / ms) * nA
        txt = f'I(VBAT) = {fmt(ib, 0)} nA' if ib > it else f'I(TRG) = {fmt(it, 0)} nA'
        p2.text((t0 + t1) / 2, 235, txt, ha='center', fontsize=8)
    p2.set(xlabel='tempo (ms)', ylabel='corrente (nA)', xlim=(0, 5), ylim=(-15, 290))
    p2.legend(loc='upper left', fontsize=8, bbox_to_anchor=(0.0, 0.8))
    plt.setp(p1.get_xticklabels(), visible=False)

    f = ler_ihp('cs_t4f.txt'); tf = f['_x'] * ms
    p3.plot(tf, f['v(trigger)'], color='#888', lw=1.4, ls=':', label='V(TRIGGER)')
    p3.plot(tf, f['v(x1.vs)'], color=C[1], lw=1.6, ls='--', label='VS (interno)')
    p3.plot(tf, f['v(vdd)'], color=C[0], lw=2.2, label='V(VDD)')
    t90 = cruza(f['_x'], f['v(vdd)'], 0.9 * f['v(vdd)'][-1]) * ms
    p3.axvline(t90, color='#888', lw=0.8, ls=':')
    p3.text(t90 + 0.01, 0.3, f'VDD a 90 % em\nt = {fmt(t90, 3)} ms', fontsize=8)
    p3.set(xlabel='tempo (ms)', ylabel='tensão (V)', xlim=(0, 0.6), ylim=(-0.1, 3.6),
           title='4f. Partida a frio: VBAT = 0, TRIGGER sobe de 0 a 3,3 V')
    p3.legend(loc='upper left', fontsize=8)
    criterio(p3, f'OK se: VDD final = {fmt(f["v(vdd)"][-1], 2)} V;\nsegue o TRIGGER sem atraso', loc=(0.97, 0.3), va='bottom', ha='right')

    # resumo dos estados (tabela)
    p4.axis('off')
    linhas = []
    for (t0, t1, nome) in segs:
        a, b = t0 / ms, t1 / ms
        linhas.append([nome.replace('\n', '; '), fmt(media(d, 'v(x1.vs)', a, b), 2), fmt(media(d, 'v(vdd)', a, b), 2),
                       fmt(media(d, 'ib', a, b) * nA, 0), fmt(media(d, 'it', a, b) * nA, 0)])
    tb = p4.table(cellText=linhas, colLabels=['estado', 'VS (V)', 'VDD (V)', 'I(VBAT) (nA)', 'I(TRG) (nA)'],
                  loc='upper center', cellLoc='center', colWidths=[0.36, 0.13, 0.13, 0.19, 0.19])
    tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 1.8)
    for (r, c), cel in tb.get_celld().items():
        cel.set_edgecolor('#bbb')
        if r == 0:
            cel.set_text_props(weight='bold'); cel.set_facecolor('#eee')
        elif float(linhas[r - 1][2].replace(',', '.')) < 0.5:
            cel.set_facecolor('#fbe3e6')
    p4.set_title('4e. Valores por estado (meio de cada intervalo)')
    p4.text(0.5, 0.05, 'OK se: VDD ≈ 1,64–1,66 V nos estados 0-0, 1-0 e 1-1;\nVDD = 0 em 0-1 (HIGH) e no escuro, com I(VBAT) < 65 nA',
            transform=p4.transAxes, ha='center', fontsize=8,
            bbox=dict(boxstyle='round,pad=0.35', fc='#f6f6f6', ec='#999', lw=0.8))
    fig.suptitle('Teste 4: módulo cold_start completo. Resultados esperados (IHP SG13G2 tt, 27 °C; RL = 12 MΩ, CL = 10 pF)',
                 fontweight='bold')
    salvar(fig, 'csv', 'teste4_resultados.png')


def teste4_cantos():
    fig = plt.figure(figsize=(15, 12))
    gs = fig.add_gridspec(3, 6, height_ratios=[1, 1, 0.62])
    p1, p5, p2 = (fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3))
    p3, p4 = fig.add_subplot(gs[1, 0:3]), fig.add_subplot(gs[1, 3:6])
    p6 = fig.add_subplot(gs[2, :])
    linhas = []
    for k in CANTOS:
        cor, ls = EST_CANTO[k]; lw = 2.2 if k == 'tt' else 1.5
        a, b, c, e = (ler_ihp(f'cs_t4{x}_{k}.txt') for x in 'abcd')
        p1.plot(a['_x'], a['v(vdd)'], color=cor, ls=ls, lw=lw, label=k)
        p5.plot(a['_x'], a['ib'] * nA, color=cor, ls=ls, lw=lw, label=k)
        p2.plot(b['_x'], b['v(vdd)'], color=cor, ls=ls, lw=lw, label=k)
        p3.plot(c['_x'], c['v(vdd)'], color=cor, ls=ls, lw=lw, label=k)
        p4.plot(e['_x'], e['v(vdd)'], color=cor, ls=ls, lw=lw, label=k)
        linhas.append([k] + [fmt(at(a, 'v(vdd)', v), 3) for v in (2.9, 3.7, 4.3)] +
                      [fmt(at(a, 'ib', 3.7) * nA, 0), fmt(cruza(b['_x'], b['v(vdd)'], 0.9), 3),
                       fmt(at(b, 'ib', 0) * nA, 1), fmt(at(c, 'v(vdd)', -20), 3), fmt(at(c, 'v(vdd)', 85), 3),
                       fmt(cruza(e['_x'], e['v(vdd)'], 0.9 * e['v(vdd)'][-1]), 2), fmt(at(e, 'v(vdd)', 3.3), 3),
                       fmt(at(e, 'it', 3.3) * nA, 0)])
    p1.set(xlabel='V(VBAT) (V)', ylabel='V(VDD) (V)', xlim=(0, 4.5), ylim=(0, 2.1), title='4a. VDD × VBAT (estado 0-0)')
    p5.set(xlabel='V(VBAT) (V)', ylabel='I(VBAT) (nA)', xlim=(0, 4.5), title='4a. Consumo da bateria (estado 0-0)')
    p2.set(xlabel='V(VIN_DC) (V)', ylabel='V(VDD) (V)', xlim=(0, 0.8), ylim=(-0.05, 2.1), title='4b. VDD × luz (VBAT = 3,7 V)')
    p3.set(xlabel='temperatura (°C)', ylabel='V(VDD) (V)', title='4c. VDD × temperatura (VBAT = 3,7 V)')
    p4.set(xlabel='V(TRIGGER) (V)', ylabel='V(VDD) (V)', xlim=(0, 4.5), ylim=(0, 2.1),
           title='4d. VDD × TRIGGER (VBAT = 0, estado 1-1)')
    for p, loc in ((p1, 'lower right'), (p5, 'upper left'), (p2, 'lower right'), (p3, 'upper left'), (p4, 'lower right')):
        p.legend(fontsize=8, loc=loc, title='canto', title_fontsize=8)

    p6.axis('off')
    cab = ['canto', 'VDD @ VBAT\n2,9 V', 'VDD @ VBAT\n3,7 V', 'VDD @ VBAT\n4,3 V', 'I(VBAT) @\n3,7 V (nA)',
           'limiar\nVIN_DC (V)', 'I(VBAT) no\nescuro (nA)', 'VDD @\n−20 °C', 'VDD @\n85 °C',
           'TRIGGER\nmín. (V)', 'VDD @\nTRG 3,3 V', 'I(TRG) @\n3,3 V (nA)']
    tb = p6.table(cellText=linhas, colLabels=cab, cellLoc='center', bbox=[0, 0.1, 1, 0.86])
    tb.auto_set_font_size(False); tb.set_fontsize(8.5)
    for (r, c), cel in tb.get_celld().items():
        cel.set_edgecolor('#bbb')
        if r == 0:
            cel.set_text_props(weight='bold'); cel.set_facecolor('#eee')
        elif linhas[r - 1][0] == 'tt':
            cel.set_text_props(weight='bold')
    p6.set_title('Faixa aceitável no Virtuoso: o resultado deve cair entre os cantos (tensões em V)')
    p6.text(0.5, 0.0, 'limiar: VIN_DC em que VDD passa de 0,9 V;  TRIGGER mín.: menor TRIGGER com VDD a 90 % do valor em TRIGGER = 4,5 V',
            transform=p6.transAxes, ha='center', fontsize=8, color='#444')
    fig.suptitle('Teste 4: módulo cold_start nos 5 cantos de processo (IHP SG13G2, 27 °C; RL = 12 MΩ)', fontweight='bold')
    salvar(fig, 'csv', 'teste4_cantos.png')


def todos():
    teste1(); teste2(); teste3(); teste4(); teste4_cantos()


if __name__ == '__main__':
    todos()
