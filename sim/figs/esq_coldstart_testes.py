"""Bancadas (testbenches) dos 4 testes de validacao do Cold-Start:
como ligar fontes e cargas em cada celula no Virtuoso. Saida: 1_cold_start/validacao/."""
from util import *

VD = '#2a9d5c'; AZ = '#1f5fa8'; VM = '#d1495b'; CZ = '#555'
COR_CEL = {'cs_selecao': VD, 'cs_regulador': AZ, 'cs_desligamento': VM, 'cold_start': '#222'}
PASSO = 2.8


def celula(d, x0, ytop, larg, nome, esq=(), dir_=(), sub='', n_lin=None, nome_topo=False):
    """Caixa da celula com pinos; devolve dict pino -> ponto externo."""
    n = n_lin or max(len(esq), len(dir_), 1)
    alt = PASSO * n + 0.6
    cor = COR_CEL.get(nome, '#222')
    caixa(d, x0, ytop, x0 + larg, ytop - alt, cor=cor, ls='-', lw=2.2)
    rot(d, (x0 + larg / 2, ytop - 0.6 if nome_topo else ytop - alt / 2 + 0.25), nome, fs=12, cor=cor)
    if sub:
        rot(d, (x0 + larg / 2, ytop - alt / 2 - 0.35), sub, fs=7.5, cor=CZ)
    pts = {}
    for i, p in enumerate(esq):
        y = ytop - 1.4 - PASSO * i
        w(d, (x0, y), (x0 - 0.6, y)); rot(d, (x0 + 0.15, y), p, halign='left', fs=8.5, cor=cor)
        pts[p] = (x0 - 0.6, y)
    for i, p in enumerate(dir_):
        y = ytop - 1.4 - PASSO * i
        w(d, (x0 + larg, y), (x0 + larg + 0.6, y)); rot(d, (x0 + larg - 0.15, y), p, halign='right', fs=8.5, cor=cor)
        pts[p] = (x0 + larg + 0.6, y)
    return pts, alt


def fonte_v(d, p, x, txt, lado='esq'):
    """vdc/vpwl do no p ate o GND, na coluna x; rotulo do lado de fora."""
    y = p[1]
    w(d, p, (x, y)); dot(d, (x, y))
    d.add(elm.SourceV().at((x, y - 1.7)).to((x, y)))
    gnd(d, (x, y - 1.7))
    if lado == 'esq':
        rot(d, (x - 0.85, y - 0.85), txt, halign='right', fs=8)
    else:
        rot(d, (x + 0.85, y - 0.85), txt, halign='left', fs=8)


def carga_r(d, x, y, txt):
    d.add(elm.Resistor().at((x, y)).to((x, y - 1.7))); gnd(d, (x, y - 1.7))
    rot(d, (x + 0.45, y - 0.85), txt, halign='left', fs=8)


def carga_c(d, x, y, txt):
    d.add(elm.Capacitor().at((x, y)).to((x, y - 1.7))); gnd(d, (x, y - 1.7))
    rot(d, (x + 0.45, y - 0.85), txt, halign='left', fs=8)


def carga_i(d, x, y, txt):
    d.add(elm.SourceI().at((x, y)).down().length(1.7)); gnd(d, (x, y - 1.7))
    rot(d, (x + 0.8, y - 0.85), txt, halign='left', fs=8)


def medir(d, p, txt, dx=0.2, ha='left'):
    rot(d, (p[0] + dx, p[1] + 0.32), txt, halign=ha, fs=8, cor=VD)


def tabela(d, x0, y0, titulo, cab, linhas, cols):
    rot(d, (x0, y0), titulo, halign='left', fs=10)
    for i, ln in enumerate([cab] + linhas):
        y = y0 - 0.75 - 0.62 * i
        for c, t in zip(cols, ln):
            rot(d, (x0 + c, y), t, halign='left', fs=8, cor='#111' if i == 0 else '#333')
    # o bbox do schemdraw ignora a largura do texto: ancora invisivel p/ nao cortar a ultima coluna
    d.add(elm.Gap().at((x0 + cols[-1], y0 - 0.75)).to((x0 + cols[-1] + 10.5, y0 - 0.75)))


def cabecalho(d, titulo, sub):
    rot(d, (-9.5, 2.0), titulo, halign='left', fs=13)
    rot(d, (-9.5, 1.35), sub, halign='left', fs=8, cor=CZ)


CAB = ('Caso', 'Análise', 'Fontes', 'Plotar', 'Esperado (SKY130, tt, 27 °C)')
COLS = (0, 1.3, 6.4, 16.2, 23.6)
CAB_IHP = CAB[:4] + ('Esperado (IHP SG13G2, tt, 27 °C)',)

# =================================================================== Teste 1
d = desenho()
cabecalho(d, 'Teste 1: cs_selecao (blocos A + B), de onde vem VS',
          'Fontes da analogLib (vdc / vpwl) em todas as entradas; carga resistiva em VS ≈ consumo do regulador + oscilador; NHIGH só observada')
p, alt = celula(d, 0, 0, 6.5, 'cs_selecao', esq=('VBAT', 'TRIGGER', 'CTRL_LOW', 'CTRL_HIGH'), dir_=('NHIGH', 'VS'),
                sub='A + B')
fonte_v(d, p['VBAT'], -3.2, 'VBAT  (vdc)\nDC = vbat\n(vpwl no 1d)')
fonte_v(d, p['TRIGGER'], -3.2, 'VTRG  (vdc)\nDC = vtrg')
fonte_v(d, p['CTRL_LOW'], -3.2, 'VCL  (vdc)\nDC = kl*vbat\n(vpwl no 1d)')
fonte_v(d, p['CTRL_HIGH'], -3.2, 'VCH  (vdc)\nDC = kh*vbat\n(vpwl no 1d)')
x = p['VS'][0] + 1.6
w(d, p['VS'], (x, p['VS'][1])); dot(d, (x, p['VS'][1])); carga_r(d, x, p['VS'][1], 'RL = 15 MΩ')
w(d, (x, p['VS'][1]), (x + 2.6, p['VS'][1])); carga_c(d, x + 2.6, p['VS'][1], 'CL = 10 pF\n(só no 1d)')
medir(d, p['VS'], 'V(VS)')
medir(d, p['NHIGH'], 'V(NHIGH)  (aberto)')
rot(d, (-9.5, -12.7), 'Variáveis de projeto: vbat, vtrg, kl, kh  (kl, kh = 1: CTRL inativo, = VBAT;  kl, kh = 0: CTRL ativo, = 0 V).  Instâncias: VBAT, VTRG, VCL, VCH, RL, CL.',
    halign='left', fs=8, cor=CZ)
tabela(d, -9.5, -13.6, 'Casos', CAB, [
    ('1a', 'DC: vbat 0→4,5 V', 'estado 0-0: kl = kh = 1; vtrg = 0', 'V(VS), I(VBAT), I(TRIGGER)', 'VS = VBAT; I(TRIGGER) = 0 (sem retorno)'),
    ('1b', 'DC: vbat 0→4,5 V', 'estado 1-0: kl = 0, kh = 1; vtrg = 3,3', 'V(VS), I(VBAT), I(TRIGGER)', 'VS = 2,74 V; I(VBAT) = 0 até VBAT ≈ 3 V'),
    ('1c', 'DC: vtrg 0→4,5 V', 'estado 1-1: vbat = 0; kl = kh = 0', 'V(VS), I(TRIGGER)', 'VS = TRIGGER − 0,56 V; I(VBAT) = 0'),
    ('1d', 'Transiente 4 ms', 'vpwl: 4 estados de 1 ms (ver gráfico); TRIGGER = 3,3 V', 'V(VS), V(NHIGH), I(VBAT), I(TRIGGER)', 'VS e NHIGH como na tabela do gráfico'),
], COLS)
salvar_esq(d, 'csv', 'teste1_bancada.png')

# =================================================================== Teste 2
d = desenho()
cabecalho(d, 'Teste 2: cs_regulador (blocos C + D + E), de VS para VDD',
          'VS por fonte ideal; DK preso em 0 V por uma vdc (faz o papel da luz e mede a corrente do XPD); carga do oscilador em VDD')
p, alt = celula(d, 0, 0, 6.5, 'cs_regulador', esq=('VS',), dir_=('VG', 'DK', 'VDD'), sub='C + D + E', n_lin=3)
fonte_v(d, p['VS'], -3.2, 'VSRC  (vdc)\nDC = vs\n(vpwl no 2d)')
medir(d, p['VG'], 'V(VG)  (aberto)')
fonte_v(d, p['DK'], p['DK'][0] + 1.6, 'VDK  (vdc)\nDC = 0\n(mede I(DK))', lado='dir')
y = p['VDD'][1]; x = p['VDD'][0] + 1.6
w(d, p['VDD'], (x, y)); dot(d, (x, y)); carga_r(d, x, y, 'RL = rl\n(12e6; 1e15 no 2b)')
w(d, (x, y), (x + 3.0, y)); dot(d, (x + 3.0, y)); carga_c(d, x + 3.0, y, 'CL = 10 pF')
w(d, (x + 3.0, y), (x + 6.0, y)); carga_i(d, x + 6.0, y, 'IL  (idc)\nDC = il\n(0; varre no 2b)')
medir(d, p['VDD'], 'V(VDD)')
rot(d, (-9.5, -10.6), 'Variáveis de projeto: vs, rl, il.  Instâncias: VSRC, VDK, RL, CL, IL.  Corpo: PMOS em VS, NMOS em GND.', halign='left', fs=8, cor=CZ)
tabela(d, -9.5, -11.4, 'Casos', CAB_IHP, [
    ('2a', 'DC: vs 0→4,5 V', 'rl = 12e6; il = 0', 'V(VDD), V(VG), I(VS), I(DK)', 'VDD = 1,64–1,67 V para VS ≥ 2,67 V; I(VS) ≈ 58 nA + carga'),
    ('2b', 'DC: il 10 nA→20 µA (log)', 'vs = 3,7; rl = 1e15 (RL "removido")', 'V(VDD)', '1,65 V com 0,15 µA; 1,55 V com 5 µA (~50 mV/déc)'),
    ('2c', 'DC: temperatura −20→85 °C', 'vs = 3,7; rl = 12e6; il = 0', 'V(VDD), V(VG), I(VS)', 'VDD 1,69 → 1,62 V; VG 2,60 → 2,41 V; I(VS) 185 → 214 nA'),
    ('2d', 'Transiente 1 ms', 'VS: vpwl 0 → 3,7 V em 10 µs (t = 0,1 ms)', 'V(VS), V(VG), V(VDD)', 'VDD a 90 % (1,49 V) ~16 µs depois do início do degrau'),
], COLS)
salvar_esq(d, 'csv', 'teste2_bancada.png')

# =================================================================== Teste 3
d = desenho()
cabecalho(d, 'Teste 3: cs_desligamento (blocos F + G), quando VDD desliga',
          'O cs_regulador (já validado no teste 2) fornece VG, DK e VDD de verdade; VS = 3,7 V; VIN_DC, CTRL_LOW e NHIGH por fontes')
pr, alt = celula(d, 0, 0, 5.5, 'cs_regulador', esq=('VS',), dir_=('VG', 'DK', 'VDD'), sub='validado no teste 2', n_lin=3)
fonte_v(d, pr['VS'], -3.2, 'VS\nvdc 3,7 V')
xd = pr['VG'][0] + 6.5
pd_, alt = celula(d, xd + 0.6, 0, 6.5, 'cs_desligamento', esq=('VG', 'DK', 'VDD'), dir_=('VIN_DC', 'CTRL_LOW', 'NHIGH'),
                  sub='F + G', n_lin=3)
for n in ('VG', 'DK', 'VDD'):
    w(d, pr[n], pd_[n])
y = pr['VDD'][1]; xm = pr['VDD'][0] + 1.2
dot(d, (xm, y)); w(d, (xm, y), (xm, y - 0.6)); carga_r(d, xm, y - 0.6, 'RL = 12 MΩ')
w(d, (xm, y - 0.6), (xm + 2.6, y - 0.6)); carga_c(d, xm + 2.6, y - 0.6, 'CL = 10 pF')
medir(d, (pr['VG'][0] + 0.3, pr['VG'][1]), 'V(VG)'); medir(d, (pr['DK'][0] + 0.3, pr['DK'][1]), 'V(DK)')
medir(d, (pr['VDD'][0] + 2.0, pr['VDD'][1]), 'V(VDD)')
xs = pd_['VIN_DC'][0] + 1.6
fonte_v(d, pd_['VIN_DC'], xs, 'VIN_DC\nvdc 0,6 V (varre\nem 3a; vpwl em 3c)', lado='dir')
fonte_v(d, pd_['CTRL_LOW'], xs, 'CTRL_LOW\nvdc 0 / 3,7 V', lado='dir')
fonte_v(d, pd_['NHIGH'], xs, 'NHIGH\nvdc 0 / 3,7 V\n(vpwl em 3c)', lado='dir')
tabela(d, -9.5, -11.8, 'Casos', CAB_IHP, [
    ('3a', 'DC: VIN_DC 0→0,8 V, a −20/27/85 °C', 'CTRL_LOW = 3,7 V; NHIGH = 0 (estado normal)', 'V(VDD), V(DK), I(VS)', 'VDD liga em VIN_DC ≈ 0,37 V (27 °C); 0,43 / 0,27 V nos extremos'),
    ('3b', 'DC (4 pontos)', 'CTRL_LOW e NHIGH ∈ {0; 3,7 V}; VIN_DC = 0,6 V', 'V(VDD), I(VS)', 'VDD = 0 só com CTRL_LOW = NHIGH = 3,7 V (estado 0-1); I(VS) = 58 nA'),
    ('3c', 'Transiente 5 ms', 'vpwl em VIN_DC e NHIGH (ver gráfico)', 'V(VDD), V(DK), V(VG)', 'VDD = 1,655 / 0 / 1,655 / 0 / 1,655 V; religa em ~25 µs'),
], COLS)
salvar_esq(d, 'csv', 'teste3_bancada.png')

# =================================================================== Teste 4
d = desenho()
cabecalho(d, 'Teste 4: módulo cold_start (as 3 células juntas)',
          'Pinos do módulo por fontes ideais; carga do oscilador em VDD. Dentro do símbolo: as 3 células ligadas pelos nomes de rede')
p, alt = celula(d, 0, 0, 12.0, 'cold_start', esq=('VBAT', 'TRIGGER', 'CTRL_LOW', 'CTRL_HIGH', 'VIN_DC'), dir_=('VDD',), nome_topo=True)
# miniatura das 3 celulas por dentro
for (x0, y0, nome, txt) in ((2.0, -1.6, 'cs_selecao', 'cél. 1'), (2.0, -6.6, 'cs_regulador', 'cél. 2'),
                            (2.0, -10.6, 'cs_desligamento', 'cél. 3')):
    caixa(d, x0, y0, x0 + 6.0, y0 - 2.2, cor=COR_CEL[nome], ls='-', lw=1.4)
    rot(d, (x0 + 3.0, y0 - 0.85), nome, fs=9, cor=COR_CEL[nome])
    rot(d, (x0 + 3.0, y0 - 1.45), txt, fs=7, cor=CZ)
rot(d, (5.0, -4.7), '↓ VS  (cél. 1 → 2)', fs=9, cor=AZ)
rot(d, (5.0, -9.25), '↕ VG, DK, VDD (cél. 2 ↔ 3);  NHIGH (cél. 1 → 3)', fs=8.5, cor=AZ)
fonte_v(d, p['VBAT'], -3.2, 'VBAT\nvdc / vpwl')
fonte_v(d, p['TRIGGER'], -3.2, 'TRIGGER\nvdc 3,3 V\n(vpwl em 4f)')
fonte_v(d, p['CTRL_LOW'], -3.2, 'CTRL_LOW\n= VBAT ou 0')
fonte_v(d, p['CTRL_HIGH'], -3.2, 'CTRL_HIGH\n= VBAT ou 0')
fonte_v(d, p['VIN_DC'], -3.2, 'VIN_DC\nvdc 0,6 V')
y = p['VDD'][1]; x = p['VDD'][0] + 1.6
w(d, p['VDD'], (x, y)); dot(d, (x, y)); carga_r(d, x, y, 'RL = 12 MΩ')
w(d, (x, y), (x + 2.8, y)); carga_c(d, x + 2.8, y, 'CL = 10 pF')
medir(d, p['VDD'], 'V(VDD)')
tabela(d, -9.5, -16.4, 'Casos', CAB_IHP, [
    ('4a', 'DC: VBAT 0→4,5 V', 'estado 0-0 (CTRL = VBAT); VIN_DC = 0,6 V', 'V(VDD), I(VBAT)', 'VDD = 1,64–1,67 V de 2,9 a 4,3 V; I(VBAT) = 196 nA'),
    ('4b', 'DC: VIN_DC 0→0,8 V', 'estado 0-0; VBAT = 3,7 V', 'V(VDD), I(VBAT)', 'limiar 0,36 V; 53 nA no escuro'),
    ('4c', 'DC: temperatura', 'estado 0-0; VBAT = 3,7 V', 'V(VDD)', '1,69 → 1,62 V de −20 a 85 °C'),
    ('4d', 'DC: TRIGGER 0→4,5 V', 'VBAT = 0; CTRL = 0 (estado 1-1)', 'V(VDD), I(TRIGGER)', 'VDD a 90 % com 2,97 V; 1,64 V e 193 nA com 3,3 V'),
    ('4e', 'Transiente 5 ms', 'vpwl: 4 estados + escuro (ver gráfico)', 'V(VDD), I(VBAT), I(TRIGGER)', 'tabela dentro do gráfico'),
    ('4f', 'Transiente 0,6 ms', 'VBAT = 0; TRIGGER: vpwl 0→3,3 V (0,1–0,2 ms)', 'V(VDD), V(TRIGGER)', 'VDD a 90 % em t ≈ 0,19 ms'),
], COLS)
salvar_esq(d, 'csv', 'teste4_bancada.png')
