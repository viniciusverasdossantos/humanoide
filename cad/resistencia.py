"""Conta de resistência das pernas, da pelve, da cintura, do peito, da cabeça e dos braços: tornozelo com biela, canela, joelho,
coxa, quadril, estrutura da pelve e caixa da bateria.

Uso:  python cad/resistencia.py      (grava cad/saida/resistencia-pernas.md)

É conta de mão, peça por peça, com fórmulas de viga e de junta aparafusada.
Serve para achar o que está fraco antes de imprimir; não substitui o ensaio
da perna impressa (etapa 3). Cada verificação dá a tensão em dois casos de
carga e a folga, que é a tensão admissível dividida pela tensão calculada:
1,0x é o limite, abaixo disso não passa.

As medidas das peças vêm de cad/humanoide/parametros.py e, onde não há
parâmetro, estão escritas aqui com o mesmo valor de esqueleto.perna(). Se a
peça mudar lá, tem de mudar aqui.
"""
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent / "spec"))
sys.path.insert(0, str(RAIZ))

import dimensionamento as dim                      # noqa: E402
from humanoide import parametros as P              # noqa: E402
from humanoide.atuadores import RS00, RS06, STS3215    # noqa: E402
from humanoide.perfil import (Z_ALTO_PEITO, chaves_cintura, perfil_antebraco,    # noqa: E402
                              perfil_braco, perfil_canela, perfil_coxa, perfil_gola_braco,
                              z_giro_braco)

# ------------------------------------------------------------------- materiais
# PA-CF seco. As folhas de dados dão de 63 a 88 MPa de tração no plano das
# camadas e de 47 a 64 MPa entre camadas (as fontes estão no relatório). A
# conta parte de valores abaixo do pior de cada faixa e divide por 2.
PLANO = 70.0 / 2          # tração, compressão e flexão no plano das camadas (MPa)
CAMADAS = 40.0 / 2        # tração entre camadas
CORTE_PLANO = 0.58 * PLANO
CORTE_CAMADAS = 0.5 * CAMADAS
ESMAGA = PLANO            # pressão de parafuso ou pino no furo
# aço: escoamento dividido por 1,5
ACO_88 = 640.0 / 1.5
ACO_109 = 940.0 / 1.5
E_ACO = 210000.0
BRONZE = 50.0             # bucha de bronze sinterizado: carga estática de catálogo (N/mm²)
ROTULA = 5168.0           # menor carga estática radial entre os terminais M5 consultados (N)

# -------------------------------------------------------------------- medidas
ESP = P.ESP
yq = P.Y_QUADRIL
yf = yq + 24.0                      # face de fixação dos atuadores de eixo lateral
zp, za, zj = P.Z_TORNOZELO_LADO, P.Z_ATUADOR_TORNOZELO, P.Z_JOELHO
rb = P.BRACO_BIELA
X_OR = 21.0                         # as orelhas do berço começam a 21 mm do meio
E_FRENTE, E_TRAS = ESP, P.ORELHA_DE_TRAS
X_FRENTE = X_OR + E_FRENTE / 2      # meio de cada orelha
X_TRAS = -(X_OR + E_TRAS / 2)
X_ANT = -24.0 - ESP                 # face de trás da antepara e da manivela
X_BIELA = X_ANT - 4.0               # plano da biela: meia rótula atrás dessa face
D_PINO = P.PINO_TORNOZELO
BUCHA = 12.0                        # comprimento e diâmetro de fora da bucha do pino
MEIO_OLHAL = X_OR - 2.0             # o olhal vai até 2 mm de cada orelha
E_BERCO = P.ESP_BERCO
Y_BERCO = yf + E_BERCO / 2          # meio da chapa do berço
Y_CANELA = yf + ESP / 2             # meio da chapa de fora da canela, abaixo do joelho
Y_SUPORTE = yf + E_BERCO + P.FOLGA + 5.0    # meio da chapa em pé do suporte do pé (10 mm)
Y_DENTRO = yq + P.PE_PARA_FORA - P.PE_LARGURA / 2    # borda de dentro do pé
Y_MEIO_PE = yq + P.PE_PARA_FORA
M5_RAIZ = 4.02                      # diâmetro do fundo da rosca M5
M5_AREA = 14.2                      # área resistente da rosca M5 (mm²)
M3_AREA = 5.03                      # área resistente da rosca M3 (mm²)
D_DISCO = 96.0                      # disco da canela preso ao atuador do joelho
E_DISCO = P.DISCO_ATUADOR           # espessura dele e do disco do elo do quadril
yj = yf - P.RECUO_JOELHO            # face do atuador do joelho
yh = yf - P.RECUO_QUADRIL           # face do atuador da frente do quadril
Y_DISCO = yj + E_DISCO / 2          # meio do disco da canela
Y_CJ = yj + E_DISCO + P.FOLGA       # face de dentro da chapa de fora da coxa, no joelho
Y_CQ = yh + E_DISCO + P.FOLGA       # e a do suporte do giro, no quadril
zq, z_giro, y_giro = P.Z_QUADRIL, P.Z_GIRO_COXA, P.Y_GIRO_COXA
E_GIRO = P.ESP_GIRO                 # prateleiras acima e abaixo do atuador de giro
Z_SH = z_giro - E_GIRO              # face de baixo da prateleira do suporte do giro
Z_CX = Z_SH - P.FOLGA               # face de cima da prateleira da coxa
X_ELO = P.PELVE_X[0] - P.FOLGA      # face da frente da chapa de trás do elo do quadril
E_ELO = P.ELO_TRAS
E_PELVE = P.CHAPA_PELVE             # chapa de trás da pelve
R_FURO_PELVE = RS06.d_orelhas / 2 + P.FOLGA_FURO_PELVE   # furo em que o atuador lateral entra
M4_AREA = 8.78                      # área resistente da rosca M4 (mm²)
ARRUELA_M3 = math.pi / 4 * (7.0 ** 2 - 3.4 ** 2)         # apoio da arruela de 7 mm no plástico (mm²)
ARRUELA_LARGA_M3 = math.pi / 4 * (9.0 ** 2 - 3.4 ** 2)   # arruela larga, de 9 mm
ARRUELA_M4 = math.pi / 4 * (9.0 ** 2 - 4.4 ** 2)         # arruela de 9 mm do M4
CABECA_M3 = math.pi / 4 * (5.5 ** 2 - 3.4 ** 2)          # cabeça do M3, de 5,5 mm, sem arruela


def fura(forca, d, sob):
    """Corte no plástico que fica sob a cabeça de um parafuso, no fundo do
    rebaixo: a arruela (ou a cabeça), de diâmetro d, tentando atravessá-lo."""
    return forca / (math.pi * d * sob)
PAREDE = P.PAREDE_CANELA
# caixa da bateria (as mesmas medidas de esqueleto.caixa_bateria())
X_CAIXA = (P.BATERIA_X[0] - P.FOLGA_BATERIA, P.BATERIA_X[1] + P.FOLGA_BATERIA)
Y_CAIXA = P.BATERIA[1] / 2 + P.FOLGA_BATERIA        # face de dentro de cada parede de lado
Z_CAIXA = P.TRONCO_Z[0] + P.PISO_BATERIA            # base das paredes
H_CAIXA = P.BATERIA[2] + P.FOLGA_BATERIA            # altura livre das paredes, do piso ao teto


def w_ret(b, h):
    """Módulo de flexão de uma seção retangular; h é a medida no sentido da flexão."""
    return b * h * h / 6


def w_com_furos(b, h, n=2, d_furo=3.4, d_rebaixo=7.6, p_rebaixo=3.5):
    """Módulo de flexão de uma chapa de largura b e espessura h na linha de n
    parafusos M3: a seção cheia menos os furos e menos os rebaixos da cabeça e
    da arruela, que ficam na face de fora."""
    largura = b - n * d_furo
    dente = n * (d_rebaixo - d_furo)                    # o que o rebaixo tira além do furo
    area = largura * h - dente * p_rebaixo
    cg = (largura * h * h / 2 - dente * p_rebaixo * p_rebaixo / 2) / area   # a partir da face de fora
    inercia = (largura * h ** 3 / 12 + largura * h * (h / 2 - cg) ** 2
               - dente * (p_rebaixo ** 3 / 12 + p_rebaixo * (cg - p_rebaixo / 2) ** 2))
    return inercia / max(cg, h - cg)


def w_com_janela(b, h, z0, z1):
    """Módulo de flexão de uma chapa de espessura b e altura h, fletida no
    plano dela, com uma janela que vai de z0 a z1 a partir da borda de baixo:
    sobram duas tiras, uma embaixo e outra em cima."""
    vao = z1 - z0
    area = b * (h - vao)
    cg = (b * h * h / 2 - b * vao * (z0 + z1) / 2) / area
    inercia = (b * h ** 3 / 12 + b * h * (h / 2 - cg) ** 2
               - b * (vao ** 3 / 12 + vao * ((z0 + z1) / 2 - cg) ** 2))
    return inercia / max(cg, h - cg)


def w_com_canaleta(b, h, largura, fundura):
    """Módulo de flexão de uma chapa de largura b e espessura h com uma
    canaleta ao longo dela, numa das faces."""
    area = b * h - largura * fundura
    cg = (b * h * h / 2 - largura * fundura * fundura / 2) / area       # a partir da face da canaleta
    inercia = (b * h ** 3 / 12 + b * h * (h / 2 - cg) ** 2
               - largura * (fundura ** 3 / 12 + fundura * (cg - fundura / 2) ** 2))
    return inercia / max(cg, h - cg)


def secao_coxa(z, y0, x=(-28.0, 28.0), canaleta=None):
    """Chapa de fora da coxa na altura z: de y0 até a casca, menos a pele.
    Devolve o módulo de flexão para o momento de lado, o meio (y), a área e a
    espessura média. `canaleta` = (x de, x até, fundura, z de, z até) é a
    canaleta dos fios, na face de dentro."""
    cx, cy, ax, ay, n = perfil_coxa().em(z)
    partes = 400
    dx = (x[1] - x[0]) / partes
    tiras = []
    for i in range(partes):
        xi = x[0] + dx * (i + 0.5)
        u = min(1.0, abs(xi - cx) / ax)
        y1 = cy + ay * (1 - u ** n) ** (1 / n) - P.PELE_COXA
        ya = y0
        if canaleta and canaleta[0] <= xi <= canaleta[1] and canaleta[3] <= z <= canaleta[4]:
            ya = y0 + canaleta[2]
        if y1 > ya:
            tiras.append((ya, y1))
    area = sum(dx * (b - a) for a, b in tiras)
    cg = sum(dx * (b - a) * (a + b) / 2 for a, b in tiras) / area
    inercia = sum(dx * ((b - a) ** 3 / 12 + (b - a) * ((a + b) / 2 - cg) ** 2) for a, b in tiras)
    return inercia / max(max(b for _, b in tiras) - cg, cg - y0), cg, area, area / (x[1] - x[0])


def secao_cintura(partes=432):
    """Seção das duas paredes de lado da caixa da bateria, que por fora são a
    faixa preta da cintura. O piso, o teto e as duas tampas não contam."""
    _, xt, xf, y0, y1, n = chaves_cintura()[0]
    cx, ax, ay = (xt + xf) / 2, (xf - xt) / 2, (y1 - y0) / 2
    dx = (X_CAIXA[1] - X_CAIXA[0]) / partes
    tiras = []                                  # (x, y de dentro, y de fora) de uma parede
    for i in range(partes):
        x = X_CAIXA[0] + dx * (i + 0.5)
        fora = ay * (1 - min(1.0, abs(x - cx) / ax) ** n) ** (1 / n)
        if fora > Y_CAIXA:
            tiras.append((x, Y_CAIXA, fora))
    area = sum(dx * (b - a) for _, a, b in tiras)
    xg = sum(x * dx * (b - a) for x, a, b in tiras) / area
    yg = sum(dx * (b - a) * (a + b) / 2 for _, a, b in tiras) / area
    # as duas paredes de pé, dobrando no plano delas (momento em torno do eixo lateral)
    i_frente = 2 * sum(dx * (b - a) * (x - xg) ** 2 for x, a, b in tiras)
    w_frente = i_frente / max(abs(x - xg) for x, _, _ in tiras)
    # uma parede comprime e a outra estica (momento em torno do eixo de frente para trás)
    i_lado = 2 * sum(dx * ((b - a) ** 3 / 12 + (b - a) * ((a + b) / 2) ** 2) for _, a, b in tiras)
    w_lado = i_lado / max(b for _, _, b in tiras)
    # uma parede sozinha, dobrando para o lado
    i_so = sum(dx * ((b - a) ** 3 / 12 + (b - a) * ((a + b) / 2 - yg) ** 2) for _, a, b in tiras)
    w_so = i_so / max(max(b for _, _, b in tiras) - yg, yg - Y_CAIXA)
    return dict(area=area, w_frente=w_frente, w_lado=w_lado, w_so=w_so, y_meio=yg,
                grossa=max(b - a for _, a, b in tiras), fina=min(b - a for _, a, b in tiras),
                media=area / (X_CAIXA[1] - X_CAIXA[0]))


def secao_garganta(passo=0.25):
    """Seção do pescoço na garganta: meio círculo atrás, com o canal dos
    cabos, e na frente o que sobra do cone."""
    r = P.RAIO_PESCOCO
    alto = P.Z_INCLINA - Z_GARGANTA
    a, b = (alto * math.tan(math.radians(g)) for g in P.GARGANTA)
    largura, fundura = P.CANAL_PESCOCO
    pontos = []
    n = int(2 * r / passo)
    for i in range(n):
        x = -r + passo * (i + 0.5)
        for j in range(n):
            y = -r + passo * (j + 0.5)
            if x * x + y * y > r * r:
                continue
            if x > 0 and (x / a) ** 2 + (y / b) ** 2 > 1:
                continue
            if x < fundura - r and abs(y) < largura / 2:
                continue
            pontos.append((x, y))
    da = passo * passo
    area = len(pontos) * da
    xg = sum(x for x, _ in pontos) / len(pontos)
    i_frente = sum((x - xg) ** 2 for x, _ in pontos) * da       # momento em torno do eixo lateral
    i_lado = sum(y * y for _, y in pontos) * da
    return dict(area=area, w_frente=i_frente / max(abs(x - xg) for x, _ in pontos),
                w_lado=i_lado / max(abs(y) for _, y in pontos),
                fundo=a + r, raio=(a + r - fundura) / 2)


def secao_grade(dentro, u, v, passo=0.25):
    """Seção qualquer, dada por uma função dentro(u, v), varrida numa grade.
    Devolve a área, o módulo de flexão com a tensão variando ao longo de u e
    ao longo de v, e as duas medidas de fora."""
    pontos = []
    for i in range(int((u[1] - u[0]) / passo)):
        a = u[0] + passo * (i + 0.5)
        for j in range(int((v[1] - v[0]) / passo)):
            b = v[0] + passo * (j + 0.5)
            if dentro(a, b):
                pontos.append((a, b))
    da = passo * passo
    ug = sum(a for a, _ in pontos) / len(pontos)
    vg = sum(b for _, b in pontos) / len(pontos)
    iu = sum((a - ug) ** 2 for a, _ in pontos) * da
    iv = sum((b - vg) ** 2 for _, b in pontos) * da
    us, vs = [a for a, _ in pontos], [b for _, b in pontos]
    # espessura ao longo de u em cada tira de v, para a torção
    tiras = {}
    for _, b in pontos:
        tiras[b] = tiras.get(b, 0.0) + passo
    return dict(area=len(pontos) * da, w_u=iu / max(abs(a - ug) for a in us),
                w_v=iv / max(abs(b - vg) for b in vs),
                du=max(us) - min(us) + passo, dv=max(vs) - min(vs) + passo,
                j_tiras=sum(t ** 3 for t in tiras.values()) * passo / 3,
                grossa=max(tiras.values()))


def tau_secao(momento, s):
    """Torção de uma seção maciça larga em v e fina em u, pela maior de duas
    estimativas: o retângulo de mesma largura e mesma área, e a soma de tiras
    (J = soma de t³/3, com o desconto das pontas), que enxerga um rasgo no
    meio da seção."""
    media = s["area"] / s["dv"]
    j = s["j_tiras"] * (1 - 0.63 * media / s["dv"])
    return max(tau_torcao(momento, s["dv"], media), momento * s["grossa"] / j)


def secao_sela():
    """Suporte do ombro entre o disco de trás e o cubo, cortado de frente para
    trás: a luva em volta do atuador mais a sela do lado do tronco."""
    r0 = RAIO_00 + P.FOLGA_SELA
    a0, a1 = P.SELA_OMBRO
    borda = P.TRONCO_LARGURA / 2 + P.FOLGA + P.COLAR_OMBRO - P.Y_OMBRO   # face da sela do lado do tronco

    def dentro(y, z):
        r = math.hypot(y, z)
        if r < r0:
            return False
        if r <= P.RAIO_LUVA:
            return True
        return y >= borda and a0 <= math.degrees(math.atan2(z, y)) % 360 <= a1
    return secao_grade(dentro, (-40.0, 40.0), (-40.0, 40.0))


def secao_coluna(z):
    """Braço na altura z: a coluna de trás, que é o que fica dentro da casca,
    menos a pele, da face da frente dela para trás; do alto do atuador de
    giro para baixo, mais o encosto, que avança até o corpo do atuador, menos
    o bolso e o canal do plugue."""
    perfil = perfil_braco()
    no_canal = Z_GB + COMP_00 - 12.5 <= z <= Z_ENCOSTO
    oco = RAIO_00 + P.FOLGA_SELA

    def dentro(x, y):
        if not perfil.contem(x, y, z, folga=P.PELE_COXA):
            return False
        if no_canal and x >= X_COLUNA - P.BOLSO_PLUGUE and abs(y - P.Y_OMBRO) <= 11:
            return False
        if x <= X_COLUNA:
            return True
        return (z <= Z_ENCOSTO and x <= -P.ENCOSTO_BRACO
                and math.hypot(x, y - P.Y_OMBRO) >= oco)
    return secao_grade(dentro, (-56.0, 0.0), (P.Y_OMBRO - 36, P.Y_OMBRO + 36))


def largura_casca(perfil, z, fixo, eixo, limite=None):
    """Largura da casca por dentro, menos a pele, numa altura: ao longo de y
    com x fixo (eixo "y") ou ao longo de x com y fixo (eixo "x"). `limite` é
    até onde a peça vai nesse sentido."""
    conta_, passo = 0, 0.1
    for i in range(-800, 2400):
        t = i * passo
        if limite is not None and t > limite:
            break
        x, y = (fixo, t) if eixo == "y" else (t, fixo)
        conta_ += perfil.contem(x, y, z, folga=P.PELE_COXA)
    return conta_ * passo


def secao_teto_garfo(canaleta=False):
    """Teto do garfo do cotovelo no canto com a chapa de lado, cortado de
    lado: os 8 mm do teto e, por baixo, a cunha, que desce até o corpo do
    atuador do cotovelo. Devolve a largura e a espessura em cada ponto.
    Com `canaleta`, o corte é na linha da canaleta do cabo: ali a cunha só
    existe acima do túnel, e na curva da canaleta sobra só o teto."""
    gola = perfil_gola_braco()
    z_meio = Z_TETO_GARFO - ESP / 2
    fundo = P.Z_COTOVELO + 16.0
    larg, r_curva, y_reta, alto_can = P.CANALETA_CUNHA
    y = P.Y_OMBRO + y_reta if canaleta else Y_COT - 2.0
    tiras, passo = [], 0.25
    for i in range(-240, 160):
        x = i * passo
        if not gola.contem(x, y, z_meio, folga=P.PELE_COXA):
            continue
        t = ESP
        if x <= P.CUNHA_GARFO[1]:
            raio = RAIO_00 + 0.5 + (alto_can if canaleta and x <= larg / 2 else 0.0)
            sobre = math.sqrt(max(0.0, raio ** 2 - x * x))
            t = Z_TETO_GARFO - max(fundo, P.Z_COTOVELO + sobre)
            if canaleta and -r_curva - larg / 2 <= x <= larg / 2:
                t = ESP
        tiras.append(max(t, ESP))
    return dict(largura=len(tiras) * passo, w=sum(t * t for t in tiras) * passo / 6,
                j=sum(t ** 3 for t in tiras) * passo / 3, grossa=max(tiras), fina=min(tiras))


def secao_calha(z):
    """Calha do antebraço numa altura entre os dois colares do servo: a casca
    por dentro, menos a pele, com a parede da calha, do lado de fora até o
    corte da tampa. Sem a tampa. `j_aberta` é a constante de torção da seção
    aberta: o comprimento da linha do meio da parede vezes t³/3."""
    cx, cy, ax, ay, n = perfil_antebraco().em(z)
    t = P.PAREDE_ANTEBRACO
    fx, fy = ax - P.PELE_COXA, ay - P.PELE_COXA
    y_tampa = P.Y_OMBRO - P.CORTE_TAMPA_ANTEBRACO

    def dentro(x, y):
        u, v = abs(x - cx), abs(y - cy)
        return ((u / fx) ** n + (v / fy) ** n <= 1.0
                and (u / (fx - t)) ** n + (v / (fy - t)) ** n > 1.0)
    s = secao_grade(dentro, (cx - ax, cx + ax), (y_tampa, cy + ay))
    linha, antes = 0.0, None
    for i in range(1441):
        a = 2 * math.pi * i / 1440
        co, si = math.cos(a), math.sin(a)
        ponto = (cx + (fx - t / 2) * math.copysign(abs(co) ** (2 / n), co),
                 cy + (fy - t / 2) * math.copysign(abs(si) ** (2 / n), si))
        if antes is not None and (ponto[1] + antes[1]) / 2 >= y_tampa:
            linha += math.hypot(ponto[0] - antes[0], ponto[1] - antes[1])
        antes = ponto
    s["j_aberta"] = linha * t ** 3 / 3
    s["dentro_x"], s["fora_y"] = 2 * (fx - t), cy + fy
    return s


def parede_atras_do_servo():
    """O que sobra da parede de trás da calha atrás do bolso do servo do punho,
    no alto do servo, onde a casca é mais estreita."""
    cx, _, ax, _, _ = perfil_antebraco().em(Z_TRAVESSA)
    bolso = -STS3215.tras - 0.3
    return min(P.PAREDE_ANTEBRACO, bolso - (cx - ax + P.PELE_COXA))


def faixa_piso_punho():
    """Piso do punho ao lado do furo do pescoço da mão, do lado do tronco, onde
    ele é mais estreito, cortado no meio do furo: a faixa do piso mais a aba,
    que é a parede da calha dando a volta. Devolve o menor módulo de flexão."""
    cx, cy, ax, ay, n = perfil_antebraco().em(Z_PISO_PUNHO + P.PISO_PUNHO / 2)
    largura = (P.Y_OMBRO - R_FURO_PUNHO) - (cy - ay + P.PELE_COXA)
    h, t = P.PISO_PUNHO, P.PAREDE_ANTEBRACO
    aba = P.PRATO_PUNHO[1] + P.FOLGA_PUNHO - 0.2
    area = largura * h + t * aba
    cg = (largura * h * h / 2 + t * aba * (h + aba / 2)) / area
    inercia = (largura * h ** 3 / 12 + largura * h * (cg - h / 2) ** 2
               + t * aba ** 3 / 12 + t * aba * (h + aba / 2 - cg) ** 2)
    return dict(largura=largura, aba=aba, w=inercia / max(cg, h + aba - cg))


def tau_torcao(momento, b, t):
    """Corte máximo na torção de uma seção retangular b x t (t é o lado menor)."""
    return momento / ((1 / 3 - 0.21 * t / b * (1 - t ** 4 / (12 * b ** 4))) * b * t * t)


def w_red(d):
    return math.pi * d ** 3 / 32


# ---------------------------------------------------------------------- cargas
PESO = dim.massa_total() * dim.G
PICO_00 = dim.CAPACIDADE["P"][1]
PICO_06 = dim.CAPACIDADE["G"][1]
# o que a cintura carrega: tudo do piso da bateria para cima (a bateria apoia
# no piso, mas empurra as paredes quando o robô balança)
M_CIMA = dim.massa_tronco() - dim.m("pelve") + 2 * dim.massa_braco()
# torque no ombro com o braço esticado na horizontal segurando a carga útil (N·m)
OMBRO_CARGA = [x[3] for x in dim.torques() if x[0] == "Ombro" and "segurando" in x[2]][0]
# peito: o peso de um braço com a carga útil, com o tranco (N)
PESO_BRACO = dim.FATOR_DINAMICO * (dim.massa_braco() + dim.CARGA_UTIL) * dim.G
Y_OMBRO = dim.DIST_OMBROS * 1000 / 2                # por onde o braço desce
Y_DISCO_OMBRO = P.TRONCO_LARGURA / 2 - ESP          # face do atuador da frente do ombro
Z_TETO_CAIXA = Z_CAIXA + H_CAIXA + P.TETO_BATERIA   # alto da caixa da bateria
# cabeça: servo STS3215 travado (N·m) e o centro dela, tomado no ponto mais largo
TORQUE_SERVO = 2.9
X_CABECA, Z_CABECA = P.CABECA_X, P.ALTURA - P.CABECA_RZ_CIMA
# com a cabeça inclinada, quanto o centro dela fica à frente do eixo de inclinação (mm)
BRACO_CABECA = ((Z_CABECA - P.Z_INCLINA) * math.sin(math.radians(P.INCLINA_CABECA))
                + X_CABECA * math.cos(math.radians(P.INCLINA_CABECA)))
# braço esquerdo, como em esqueleto.braco()
COMP_00 = RS00.l_corpo + RS00.l_tampa               # do rosto de fixação ao fundo do atuador
RAIO_00 = RS00.d_corpo / 2
X_OL = -COMP_00 / 2                                 # face do atuador lateral do ombro
X_COLUNA = X_OL - ESP - P.FOLGA - 2                 # face da frente da coluna do braço
Z_GB = z_giro_braco()                               # face do atuador de giro do braço
Y_COT = P.Y_OMBRO + COMP_00 / 2 - P.DESVIO_COTOVELO     # face do atuador do cotovelo
Z_TETO_GARFO = Z_GB - ESP - P.FOLGA                 # alto do teto do garfo do cotovelo
Z_ENCOSTO = Z_GB + COMP_00 + 1.0                    # alto do encosto atrás do atuador de giro
MAO = (dim.L_ANTEBRACO + 0.06) * 1000               # do cotovelo ao meio da mão (mm)
Z_MAO = P.Z_COTOVELO - MAO                          # altura do meio da mão, com o braço para baixo
Z_PISO_PUNHO = P.Z_PUNHO + P.Z_PALMA + 0.3          # face de baixo do piso da calha do antebraço
Z_PRATO = Z_PISO_PUNHO + P.PISO_PUNHO + P.FOLGA_PUNHO
Z_SERVO_PUNHO = Z_PRATO + P.PRATO_PUNHO[1] + STS3215.h_disco
Z_TRAVESSA = Z_SERVO_PUNHO + STS3215.altura + 0.3   # face de baixo da travessa, por cima do servo
Z_TETO_CALHA = P.Z_COTOVELO - P.ALTO_ANTEBRACO
R_FURO_PUNHO = P.D_PESCOCO_MAO / 2 + P.FOLGA_PUNHO
R_APOIO_PUNHO = (R_FURO_PUNHO + P.PRATO_PUNHO[0] / 2) / 2   # meio do anel em que o prato apoia
R_APOIO_MAO = (R_FURO_PUNHO + P.BATENTE_MAO / 2) / 2        # e o do anel em que o batente apoia
ATRITO = 0.3                                        # plástico com plástico, a seco
# garganta: a seção mais fina do pescoço, onde o cone da frente encontra a bola
Z_GARGANTA = P.Z_INCLINA - P.BOLA_PESCOCO * math.cos(math.radians(P.GARGANTA[0]))


FUROS_CUNHA = 0.20              # parte da seção do teto do garfo que os rebaixos tiram
TORQUE_SERVO_NOMINAL = 0.98     # 10 kg·cm a 12 V, do fabricante: o que o servo segura sem parar
# parafusos dos servos: raio do círculo dos M3 do disco, e distância de cada
# furo da carcaça ao meio dos quatro, na tampa de cima e na de baixo
R_DISCO_SERVO = STS3215.d_circ_disco / 2
R_CARCACA_CIMA = math.hypot((STS3215.furos_cima[1] - STS3215.furos_cima[0]) / 2, STS3215.meio_furos)
R_CARCACA_BAIXO = math.hypot((STS3215.furos_baixo[1] - STS3215.furos_baixo[0]) / 2,
                             STS3215.meio_furos)
D_PA2 = 2.0                     # parafuso autoatarraxante da carcaça do servo


def medidas_mao():
    """Medidas da pinça da mão, em mm, a partir do eixo em que os dedos giram.
    Seguem esqueleto.mao(); se a peça mudar lá, tem de mudar aqui."""
    a = math.radians(P.POLEGAR[1])
    m = P.LADO_POLEGAR / 2
    comp = P.POLEGAR[0]

    def face(ao_longo):
        """Ponto da face do polegar virada para os dedos, medido da raiz."""
        return (-P.RAIZ_POLEGAR[0] - ao_longo * math.sin(a) + m * math.cos(a),
                P.RAIZ_POLEGAR[1] - ao_longo * math.cos(a) - m * math.sin(a))
    r0 = P.RAIO_PALMA + 0.8
    r_meio = r0 + P.BARRA_PENTE[0] / 2
    meio = P.DEDO[1] / 2
    frente = math.degrees(math.asin(meio / r0))
    bolso_y = STS3215.largura / 2 + 0.3
    # abertura: da ponta do polegar à face dos dedos, com eles abertos
    t = math.radians(P.CURSO_MAO[0])
    py, pz = face(comp)
    abertura = -py * math.cos(t) + pz * math.sin(t) - meio
    x_minimo = 24.4 - 3 * (P.DEDO[0] + P.VAO_DEDOS) - P.DEDO[0] / 2     # meio do dedo mínimo
    return dict(
        ponta=P.NO_DEDO + max(P.PONTAS_DEDOS) * math.cos(math.radians(P.DOBRA_DEDOS)),
        pega=math.hypot(*face(comp - m)),
        abertura=abertura,
        r_meio=r_meio, r_fora=r0 + P.BARRA_PENTE[0],
        larg_barra=r_meio * math.radians(frente + P.BARRA_PENTE[1]),
        vao_barra=STS3215.altura / 2 + STS3215.assento + 0.3 - x_minimo,
        larg_braco=2 * meio + 4.0,
        parede_y=P.MEIA_PALMA[1] - bolso_y,
        polegar_fora=comp - m - (P.RAIZ_POLEGAR[1] + P.BASE_POLEGAR[1]) / math.cos(a),
        polegar_eixo=comp - m - P.RAIZ_POLEGAR[1] / math.cos(a),
        esp_base=P.RAIZ_POLEGAR[0] + P.RAIZ_POLEGAR[1] * math.tan(a) + m / math.cos(a) - bolso_y,
        z_teto=P.Z_PUNHO + P.Z_PALMA - P.TETO_PALMA / 2,
        vao_teto=STS3215.altura / 2 + 0.3 - P.D_PESCOCO_MAO / 2)


def aperto_da_carga():
    """Torque (N·m) que o servo dos dedos faz para segurar a carga útil só por
    atrito, apertada entre os dedos e o polegar, com o fator do tranco."""
    aperto = dim.FATOR_DINAMICO * dim.CARGA_UTIL * dim.G / (2 * ATRITO)
    return aperto * medidas_mao()["pega"] / 1000


def casos():
    v = dim.FATOR_DINAMICO * PESO
    ponta = dim.PE_COMPRIMENTO - dim.PE_CALCANHAR
    abaixo = (dim.m("pe") + 2 * dim.m("atuador_pequeno") + dim.m("canela") + dim.m("biela")
              + dim.m("pino_tornozelo") + 0.5 * dim.m("atuador_grande"))
    joelho_30 = (dim.massa_total() - abaixo) * dim.G * dim.L_CANELA * math.sin(math.radians(15))
    # cintura: o que fica do piso da bateria para cima, e o braço esticado com a carga útil
    v_cima = dim.FATOR_DINAMICO * M_CIMA * dim.G
    bateria = dim.FATOR_DINAMICO * dim.m("bateria") * dim.G
    braco = dim.FATOR_DINAMICO * OMBRO_CARGA * 1000
    normal = dict(
        nome="Passo normal",
        texto=(f"o peso todo numa perna, vezes {dim.FATOR_DINAMICO:.0f} pelo impacto do passo, "
               "com o apoio no meio do pé; tornozelo da frente com 40% do torque que tomba o "
               "robô na ponta do pé; joelho dobrado 30°"),
        V=v, H=0.0, y_cop=Y_MEIO_PE, x_cop=0.4 * ponta * 1000 * PESO / v,
        biela=-v * (Y_MEIO_PE - yq) / rb,
        frente=0.4 * PESO * ponta * 1000,
        joelho=dim.FATOR_DINAMICO * joelho_30 * 1000,
        giro=0.0,
        tronco=dict(
            texto=(f"um braço esticado para a frente e o outro para o lado, cada um segurando "
                   f"{dim.CARGA_UTIL * 1000:.0f} g, vezes {dim.FATOR_DINAMICO:.0f} pelo tranco"),
            V=v_cima, H=0.0, frente=braco, lado=braco, giro=0.0, bateria=bateria))
    h = dim.EMPURRAO_LATERAL * v
    extremo = dict(
        nome="Caso extremo",
        texto=(f"o mesmo peso apoiado na borda de dentro do pé, com força de lado de "
               f"{dim.EMPURRAO_LATERAL * 100:.0f}% dele, e os atuadores do tornozelo, do joelho e "
               "do giro da perna todos no torque de pico ao mesmo tempo"),
        V=v, H=h, y_cop=Y_DENTRO, x_cop=PICO_00 * 1000 / v,
        biela=PICO_00 * 1000 / rb,
        frente=PICO_00 * 1000, joelho=PICO_06 * 1000, giro=PICO_00 * 1000,
        tronco=dict(
            texto=(f"os quatro atuadores dos ombros no torque de pico ao mesmo tempo (dois "
                   f"empurrando para a frente e dois para o lado), força de lado de "
                   f"{dim.EMPURRAO_LATERAL * 100:.0f}% do peso de cima, na altura dos ombros, e os "
                   "dois atuadores de giro das pernas no pico"),
            V=v_cima, H=dim.EMPURRAO_LATERAL * v_cima, frente=2 * PICO_00 * 1000,
            lado=2 * PICO_00 * 1000, giro=2 * PICO_00 * 1000, bateria=bateria))
    # cabeça: o peso dela com o tranco; inclinada, o peso fica à frente do eixo
    v_cab = dim.FATOR_DINAMICO * dim.m("cabeca") * dim.G
    normal["cabeca"] = dict(
        texto=(f"o peso da cabeça ({dim.m('cabeca') * 1000:.0f} g) vezes {dim.FATOR_DINAMICO:.0f}, com "
               f"ela inclinada {P.INCLINA_CABECA:.0f}°"),
        V=v_cab, H=0.0, inclina=v_cab * BRACO_CABECA, giro=0.0)
    extremo["cabeca"] = dict(
        texto=(f"o mesmo peso, com força de lado de {dim.EMPURRAO_LATERAL * 100:.0f}% dele, e os "
               f"dois servos do pescoço travados no torque máximo ({num(TORQUE_SERVO)} N·m cada)"),
        V=v_cab, H=dim.EMPURRAO_LATERAL * v_cab, inclina=TORQUE_SERVO * 1000,
        giro=TORQUE_SERVO * 1000)
    # braço: o que manda é momento. No uso normal, o braço esticado na
    # horizontal com a carga útil; no extremo, o torque de pico do atuador em
    # qualquer direção, em cada junta
    alem_do_giro = [
        (dim.m("atuador_pequeno"), dim.L_BRACO),
        (dim.m("antebraco"), dim.L_BRACO + dim.L_ANTEBRACO / 2),
        (dim.m("servo"), dim.L_BRACO + dim.L_ANTEBRACO - 0.01),
        (dim.m("garra") + dim.m("servo"), dim.L_BRACO + dim.L_ANTEBRACO + 0.03),
        (dim.CARGA_UTIL, dim.L_BRACO + dim.L_ANTEBRACO + 0.06)]
    d_giro = dim.Z_OMBRO - Z_GB / 1000
    no_giro = sum(m * dim.G * (d - d_giro) for m, d in alem_do_giro)
    no_cotovelo = [x[3] for x in dim.torques() if x[0] == "Cotovelo"][0]
    fator = dim.FATOR_DINAMICO * 1000
    normal["braco"] = dict(
        texto=(f"o braço esticado na horizontal segurando {dim.CARGA_UTIL * 1000:.0f} g, vezes "
               f"{dim.FATOR_DINAMICO:.0f} pelo tranco"),
        ombro=fator * OMBRO_CARGA, giro=fator * no_giro, cotovelo=fator * no_cotovelo,
        torce=fator * dim.CARGA_UTIL * dim.G * 0.05, mao=aperto_da_carga() * 1000,
        peso_giro=dim.FATOR_DINAMICO * sum(m for m, _ in alem_do_giro) * dim.G,
        peso_cotovelo=dim.FATOR_DINAMICO * sum(m for m, _ in alem_do_giro[1:]) * dim.G)
    pico = PICO_00 * 1000
    extremo["braco"] = dict(
        texto=(f"{num(PICO_00)} N·m, o torque de pico do atuador, em qualquer direção e em cada "
               f"junta. No cotovelo isso é uma força de {pico / MAO:.0f} N na mão. Torcendo o "
               f"antebraço, o servo do punho travado ({num(TORQUE_SERVO)} N·m). Na mão, o servo "
               "dos dedos travado, com a força toda num dedo só"),
        ombro=pico, giro=pico, cotovelo=pico, torce=TORQUE_SERVO * 1000,
        mao=TORQUE_SERVO * 1000,
        peso_giro=normal["braco"]["peso_giro"], peso_cotovelo=normal["braco"]["peso_cotovelo"])
    return normal, extremo


def forcas_no_pino(c):
    """Força do pino em cada orelha do berço (N), no pior sinal do torque da
    frente. Equilíbrio do berço: o pé empurra para cima no meio, a biela puxa
    ou empurra a orelha de trás, 36 mm atrás do meio, e o pino segura."""
    pior_t = pior_f = 0.0
    for sinal_b in (1, -1):
        for sinal_t in (1, -1):
            f, t = sinal_b * abs(c["biela"]), sinal_t * c["frente"]
            if c["nome"] == "Passo normal" and sinal_b == 1:
                continue            # no passo normal a biela tem sentido certo
            if c["nome"] == "Passo normal":
                f = c["biela"]
            tras = (X_FRENTE * (c["V"] + f) - X_BIELA * f - t) / (X_FRENTE - X_TRAS)
            frente = c["V"] + f - tras
            pior_t, pior_f = max(pior_t, abs(tras)), max(pior_f, abs(frente))
    return pior_t, pior_f


def momento_lado(c, y_ref, z_ref):
    """Momento em torno do eixo de frente para trás numa peça que fica em
    y_ref, na altura z_ref: o peso fora de linha mais a força de lado (N·mm)."""
    return c["V"] * abs(y_ref - c["y_cop"]) + c["H"] * z_ref


# ------------------------------------------------------------- casca da canela
def secao_casca(z, com_antepara=True):
    """Seção da casca da canela na altura z, como tubo de parede fina, sem a
    tampa de trás (que é aparafusada e não conta). Devolve área, módulos de
    flexão nos dois sentidos, área fechada pela antepara e soma de s·t³/3."""
    cx, cy, ax, ay, n = perfil_canela().em(z)
    ax, ay = ax - PAREDE / 2, ay - PAREDE / 2
    pts = []
    for i in range(1441):
        t = 2 * math.pi * i / 1440
        co, si = math.cos(t), math.sin(t)
        pts.append((cx + ax * math.copysign(abs(co) ** (2 / n), co),
                    cy + ay * math.copysign(abs(si) ** (2 / n), si)))
    x_meio = X_ANT + ESP / 2
    elementos = []                         # (x, y, comprimento, espessura)
    contorno = []
    for a, b in zip(pts, pts[1:]):
        xm, ym = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if xm < X_ANT:
            continue                       # tampa de trás
        elementos.append((xm, ym, math.hypot(b[0] - a[0], b[1] - a[1]), PAREDE))
        if xm >= x_meio:
            contorno.append(a)
    z_haste = za - RS00.d_corpo / 2 - 1.0
    if com_antepara and z_haste <= z <= za + RS00.d_corpo / 2 + 13.5:
        dentro = [p[1] for p in pts if abs(p[0] - x_meio) < 0.6]
        y0, y1 = min(dentro), max(dentro)
        dz = abs(z - za)
        furo = (yq - math.sqrt(19 ** 2 - dz ** 2), yq + rb + 12) if dz < 19 else None
        passo = 0.5
        y = y0 + passo / 2
        while y < y1:
            if furo is None or not furo[0] < y < furo[1]:
                elementos.append((x_meio, y, passo, ESP))
            y += passo
    area = sum(s * t for _, _, s, t in elementos)
    xg = sum(x * s * t for x, _, s, t in elementos) / area
    yg = sum(y * s * t for _, y, s, t in elementos) / area
    i_y = sum((x - xg) ** 2 * s * t for x, _, s, t in elementos)      # flexão em torno de Y
    i_x = sum((y - yg) ** 2 * s * t for _, y, s, t in elementos)      # flexão em torno de X
    w_y = i_y / max(abs(x - xg) for x, _, _, _ in elementos)
    w_x = i_x / max(abs(y - yg) for _, y, _, _ in elementos)
    # área fechada: da antepara para a frente
    celula = 0.0
    for a, b in zip(contorno, contorno[1:] + contorno[:1]):
        celula += a[0] * b[1] - b[0] * a[1]
    aberta = sum(s * t ** 3 / 3 for _, _, s, t in elementos)
    return dict(area=area, w_y=w_y, w_x=w_x, celula=abs(celula) / 2, aberta=aberta,
                largura=2 * ay + PAREDE, fundo=2 * ax + PAREDE)


def massa_casca(z0, z1, passo=2.0):
    """Massa da casca com a parede dada, entre duas alturas (g)."""
    volume = 0.0
    z = z0 + passo / 2
    while z < z1:
        cx, cy, ax, ay, n = perfil_canela().em(z)
        ax, ay = ax - PAREDE / 2, ay - PAREDE / 2
        per = 0.0
        ant = None
        for i in range(361):
            t = 2 * math.pi * i / 360
            co, si = math.cos(t), math.sin(t)
            p = (ax * math.copysign(abs(co) ** (2 / n), co), ay * math.copysign(abs(si) ** (2 / n), si))
            if ant:
                per += math.hypot(p[0] - ant[0], p[1] - ant[1])
            ant = p
        volume += per * PAREDE * passo
        z += passo
    return volume / 1000 * P.DENSIDADE["PA-CF"]


# ----------------------------------------------------------------- verificações
def conta(c):
    """Lista de (peça, verificação, tensão ou carga, admissível, unidade)."""
    r = []
    biela = abs(c["biela"])
    tras, frente = forcas_no_pino(c)

    # ---- biela
    r.append(("Biela", "terminal rotular M5: carga radial", biela, ROTULA, "N"))
    r.append(("Biela", "haste roscada M5: tração", biela / M5_AREA, ACO_88, "MPa"))
    critica = math.pi ** 2 * E_ACO * (math.pi * M5_RAIZ ** 4 / 64) / (za - zp) ** 2
    r.append(("Biela", "flambagem da biela inteira (carga crítica dividida por 3)",
              biela, critica / 3, "N"))
    r.append(("Biela", "parafuso M5 10.9 de cada rótula: flexão, com a força a 4 mm da peça",
              biela * 4.0 / w_red(M5_RAIZ), ACO_109, "MPa"))

    # ---- manivela (7 mm, impressa deitada)
    e_man = ESP - RS00.h_flange
    r_par = RS00.d_circ_m4 / 2
    por_parafuso = PICO_00 * 1000 / (RS00.n_m4 * r_par) * biela / (PICO_00 * 1000 / rb) + biela / RS00.n_m4
    sob_man = P.ASSENTO_FLANGE_PERNA[4] - RS00.h_flange     # plástico sob a cabeça
    r.append(("Manivela", f"furos dos {RS00.n_m4} parafusos M3 do flange, nos {num(sob_man)} mm "
              "que ficam sob a cabeça: pressão", por_parafuso / (3.0 * sob_man), ESMAGA, "MPa"))
    # a biela fica 4 mm atrás da manivela e tenta descolar a manivela do flange
    puxa_man = 2 * biela * (4.0 + e_man) / (RS00.n_m4 * r_par)
    r.append(("Manivela", "parafuso M3 do flange mais puxado, sem arruela: plástico sob a cabeça "
              "de 5,5 mm", puxa_man / CABECA_M3, ESMAGA, "MPa"))
    r.append(("Manivela", f"o mesmo parafuso: a cabeça furando os {num(sob_man)} mm de plástico "
              "sob ela: corte", fura(puxa_man, 5.5, sob_man), CORTE_CAMADAS, "MPa"))
    d = RS00.d_flange / 2                               # o braço começa na borda do flange
    largura = 2 * (18.0 - (18.0 - 11.0) * d / rb)
    no_plano = biela * (rb - d) / w_ret(e_man, largura)
    fora = biela * (4.0 + e_man / 2) / w_ret(largura, e_man)
    r.append(("Manivela", "braço, na borda do flange: flexão no plano mais flexão pela biela "
              "estar 4 mm atrás", no_plano + fora, PLANO, "MPa"))
    r.append(("Manivela", "furo do pivô da biela (parafuso de cabeça chata): pressão",
              biela / (5.0 * (e_man - 1.2 - 3.1) + 8.1 * 3.1), ESMAGA, "MPa"))
    aperto = 2000.0
    arruela = math.pi / 4 * (15.0 ** 2 - 5.5 ** 2)
    w_arr = math.pi * (15.0 ** 4 - 5.5 ** 4) / (32 * 15.0)
    r.append(("Manivela", "plástico sob a arruela de 15 mm da rótula, com 2 kN de aperto",
              aperto / arruela + biela * 4.0 / w_arr, ESMAGA, "MPa"))

    # ---- berço (impresso com as orelhas deitadas)
    braco = yf - yq                                    # do pino à raiz da orelha
    raiz = 25.7                                        # altura da orelha na raiz (z de 81 a 106,7)
    r.append(("Berço", f"orelha de trás ({E_TRAS:.0f} mm): flexão na raiz",
              tras * braco / w_ret(E_TRAS, raiz), PLANO, "MPa"))
    r.append(("Berço", f"orelha da frente ({E_FRENTE:.0f} mm): flexão na raiz",
              frente * braco / w_ret(E_FRENTE, raiz), PLANO, "MPa"))
    r.append(("Berço", "furo do pino na orelha de trás: pressão",
              tras / (D_PINO * E_TRAS), ESMAGA, "MPa"))
    r.append(("Berço", "furo do pivô da biela na orelha de trás: pressão",
              biela / (5.0 * (E_TRAS - 1.2 - 3.1) + 8.1 * 3.1), ESMAGA, "MPa"))
    # chapa do berço, fora do plano: pino de um lado, biela do outro
    if c["nome"] == "Passo normal":
        m_chapa = abs((c["V"] + c["biela"]) * (Y_BERCO - yq) - c["biela"] * (Y_BERCO - yq - rb))
    else:
        m_chapa = (c["V"] + biela) * (Y_BERCO - yq) - biela * (Y_BERCO - yq - rb)
    largura_chapa = X_OR + E_FRENTE + X_OR + E_TRAS
    r.append(("Berço", f"chapa de {E_BERCO:.0f} mm entre as orelhas e os parafusos do atuador: flexão",
              m_chapa / w_ret(largura_chapa, E_BERCO), PLANO, "MPa"))
    # parafusos M3 da carcaça do atuador da frente: a chapa faz alavanca na borda de baixo
    r_car = RS00.d_circ_m3 / 2
    bracos = [RS00.d_corpo / 2 + r_car * math.cos(math.radians(60 * k)) for k in range(6)]
    tracao = m_chapa * max(bracos) / sum(b * b for b in bracos)
    r.append(("Berço", "parafuso M3 da carcaça mais puxado: plástico sob arruela de 7 mm",
              tracao / ARRUELA_M3, ESMAGA, "MPa"))
    r.append(("Berço", f"o mesmo parafuso: a arruela furando os {num(P.SOB_CABECA_PERNA[5])} mm de "
              "plástico sob a cabeça: corte", fura(tracao, 7.0, P.SOB_CABECA_PERNA[5]),
              CORTE_CAMADAS, "MPa"))

    # ---- pino e buchas
    a_pino = E_TRAS / 2 + 2.0 + BUCHA / 2              # do meio da orelha ao meio da bucha
    r.append(("Pino", "parafuso M8 10.9: flexão entre a orelha de trás e a bucha",
              tras * a_pino / w_red(D_PINO), ACO_109, "MPa"))
    r.append(("Pino", "parafuso M8: corte", tras / (math.pi / 4 * D_PINO ** 2), 0.58 * ACO_109, "MPa"))
    apoio = MEIO_OLHAL - BUCHA / 2                     # meio de cada bucha
    na_bucha = (tras * (apoio - X_TRAS) + frente * (X_FRENTE - apoio)) / (2 * apoio)
    r.append(("Pino", "bucha de bronze 8 x 12 x 12: pressão", na_bucha / (D_PINO * BUCHA),
              BRONZE, "MPa"))
    r.append(("Canela", "olhal, em volta da bucha: pressão", na_bucha / (BUCHA * BUCHA), ESMAGA, "MPa"))

    # ---- canela (impressa com a frente para baixo: camadas no plano Y-Z)
    m_haste = biela * abs(X_BIELA) + c["frente"]
    r.append(("Canela", "haste de 32 x 24 mm acima do pino: flexão (a biela fica 36 mm atrás) "
              "mais compressão", m_haste / w_ret(24.0, 32.0) + (c["V"] + biela) / (32.0 * 24.0),
              PLANO, "MPa"))
    r.append(("Canela", "haste: torção do giro da perna (corte entre camadas)",
              c["giro"] / (0.22 * 32.0 * 24.0 ** 2), CORTE_CAMADAS, "MPa"))
    por_m3 = PICO_00 * 1000 / (4 * r_car) * biela / (PICO_00 * 1000 / rb) + biela / 4
    sob_ant = P.SOB_CABECA_PERNA[4]
    r.append(("Canela", f"antepara: furos dos 4 parafusos M3 do atuador lateral, nos {num(sob_ant)} "
              "mm que ficam sob a cabeça: pressão", por_m3 / (3.0 * sob_ant), ESMAGA, "MPa"))
    # a biela puxa 12 mm atrás da face do atuador e tenta arrancá-lo da
    # antepara. Seguram os 4 parafusos: o de cima, o de baixo e os dois de dentro
    alturas = [r_car * math.cos(math.radians(a)) for a in (0, 180, 240, 300)]
    puxa_ant = biela * (ESP + 4.0) * r_car / sum(z * z for z in alturas)
    r.append(("Canela", "antepara: parafuso M3 mais puxado da carcaça do atuador lateral, sem "
              "arruela: plástico sob a cabeça de 5,5 mm", puxa_ant / CABECA_M3, ESMAGA, "MPa"))
    r.append(("Canela", f"antepara: o mesmo parafuso: a cabeça furando os {num(sob_ant)} mm de "
              "plástico sob ela: corte", fura(puxa_ant, 5.5, sob_ant), CORTE_CAMADAS, "MPa"))
    pior_s = pior_t = 0.0
    for z in ALTURAS:
        s = secao_casca(z)
        sigma = ((c["V"] + biela) / s["area"] + c["joelho"] / s["w_y"]
                 + momento_lado(c, yq, zj) / s["w_x"])
        pior_s = max(pior_s, sigma)
        pior_t = max(pior_t, c["giro"] / (2 * s["celula"] * PAREDE))
    r.append(("Canela", f"casca de {PAREDE:.1f} mm na panturrilha".replace(".", ",") + ": flexão nos dois sentidos mais "
              "compressão, somadas", pior_s, PLANO, "MPa"))
    r.append(("Canela", "casca na panturrilha: torção, com a antepara fechando a seção",
              pior_t, CORTE_CAMADAS, "MPa"))
    m_joelho = momento_lado(c, Y_CANELA, zj)
    e_pescoco = ESP + yj + E_DISCO - yf     # reforço de 8 mm mais a chapa, que acaba na face do disco
    r.append(("Canela", f"pescoço da chapa de fora, abaixo do joelho, com o reforço ({e_pescoco:.0f} mm): "
              "flexão", m_joelho / w_ret(55.0, e_pescoco), PLANO, "MPa"))
    # disco da canela, preso à carcaça do atuador do joelho por 8 parafusos M3.
    # O momento de lado entra por baixo e tem de passar pela linha dos dois
    # parafusos de baixo, onde o disco já não tem o reforço do pescoço. Se o
    # disco tenta descolar da carcaça, esses dois parafusos seguram, com
    # alavanca até a fileira seguinte
    m_disco = momento_lado(c, Y_DISCO, zj)
    r_m3 = RS06.d_circ_m3 / 2
    z_baixo, z_seguinte = (r_m3 * math.sin(math.radians(a)) for a in (67.5, 22.5))
    corda = 2 * math.sqrt((D_DISCO / 2) ** 2 - z_baixo ** 2)
    r.append(("Canela", f"disco de {E_DISCO:.0f} mm preso ao atuador do joelho, na linha dos 2 parafusos "
              "de baixo, descontados os furos e os rebaixos das cabeças: flexão",
              m_disco / w_com_furos(corda, E_DISCO, p_rebaixo=E_DISCO - P.SOB_CABECA_PERNA[3]),
              PLANO, "MPa"))
    por_m3_disco = m_disco / (z_baixo - z_seguinte) / 2
    r.append(("Canela", "2 parafusos M3 de baixo do disco do joelho: plástico sob arruela de 7 mm",
              por_m3_disco / (math.pi / 4 * (7.0 ** 2 - 3.4 ** 2)), ESMAGA, "MPa"))
    r.append(("Canela", "os mesmos parafusos M3, classe 8.8: tração", por_m3_disco / M3_AREA,
              ACO_88, "MPa"))
    r.append(("Canela", f"os mesmos parafusos: a arruela furando os {num(P.SOB_CABECA_PERNA[3])} "
              "mm de plástico sob a cabeça: corte", fura(por_m3_disco, 7.0, P.SOB_CABECA_PERNA[3]),
              CORTE_CAMADAS, "MPa"))
    r += conta_coxa(c)
    r += conta_pelve(c)
    r += conta_cintura(c)
    r += conta_peito(c)
    r += conta_cabeca(c)
    r += conta_braco(c)

    # ---- pé
    m_pe = momento_lado(c, Y_SUPORTE, 0.0)
    r.append(("Suporte do pé", "chapa em pé de 10 x 56 mm: flexão", m_pe / w_ret(56.0, 10.0),
              PLANO, "MPa"))
    por_m4 = m_pe / 28.0 / 2                            # duas fileiras de 2 parafusos, a 28 mm
    r.append(("Suporte do pé", "4 parafusos M4 da aba, com porca: plástico sob arruela de 9 mm",
              por_m4 / (math.pi / 4 * (9.0 ** 2 - 4.3 ** 2)), ESMAGA, "MPa"))
    por_flange = m_pe / (3 * RS00.d_circ_m4 / 2)
    r.append(("Suporte do pé", "parafuso M3 do flange mais puxado: plástico sob arruela de 7 mm",
              por_flange / (math.pi / 4 * (7.0 ** 2 - 3.4 ** 2)), ESMAGA, "MPa"))
    return r


ALTURAS = (140.0, 150.0, za, 185.0, 200.0)


# canaleta dos fios na face de dentro da chapa da coxa, do cubo do joelho para cima
CANALETA_COXA = (-P.CANALETA_FIOS[0] / 2, P.CANALETA_FIOS[0] / 2, P.CANALETA_FIOS[1],
                 zj + 17.5, zj + P.ALTO_CANALETA_COXA)


def pior_secao(c, y0, z0, z1, canaleta=None):
    """Maior tensão de flexão na chapa de fora da coxa entre duas alturas:
    (tensão, altura)."""
    pior = (0.0, z0)
    z = z0
    while z <= z1:
        w, cg, _, _ = secao_coxa(z, y0, canaleta=canaleta)
        pior = max(pior, (momento_lado(c, cg, z) / w, z))
        z += 2.0
    return pior


def conta_coxa(c):
    """Coxa e quadril. As chapas ficam só do lado de fora da perna, e o peso
    desce pelo meio: o que manda é o momento de lado (em torno do eixo de
    frente para trás)."""
    r = []
    # ---- coxa (do joelho ao atuador de giro), impressa de lado
    sigma, z = pior_secao(c, Y_CJ, zj + 20.0, Z_CX - E_GIRO, canaleta=CANALETA_COXA)
    r.append(("Coxa", "chapa de fora, do joelho à prateleira do giro, no pior ponto, com a "
              "canaleta dos fios: flexão", sigma, PLANO, "MPa"))
    _, _, area, media = secao_coxa(zj + 40.0, Y_CJ, canaleta=CANALETA_COXA)
    r.append(("Coxa", "chapa de fora: torção do giro da perna (corte entre camadas)",
              tau_torcao(c["giro"], 56.0, media), CORTE_CAMADAS, "MPa"))
    r.append(("Coxa", f"prateleira de {E_GIRO:.0f} mm sob o atuador de giro, no canto com a chapa de "
              "fora: flexão", momento_lado(c, Y_CJ, Z_CX) / w_ret(56.0, E_GIRO), PLANO, "MPa"))
    # o atuador de giro fica no caminho: por ele passam o momento de lado e o
    # momento do joelho (em torno do eixo lateral), somados
    m_giro = math.hypot(momento_lado(c, y_giro, z_giro), c["joelho"])
    por_flange = 2 * m_giro / (RS00.n_m4 * RS00.d_circ_m4 / 2)
    r.append(("Coxa", "6 parafusos M3 8.8 do flange do atuador de giro: tração no mais puxado",
              por_flange / M3_AREA, ACO_88, "MPa"))
    r.append(("Coxa", "o mesmo parafuso: plástico sob arruela larga, de 9 mm",
              por_flange / ARRUELA_LARGA_M3, ESMAGA, "MPa"))
    # flange do joelho: o momento de lado e o giro da perna, somados, tentam
    # descolar a coxa do flange
    m_fl_joelho = math.hypot(momento_lado(c, yj + RS06.h_flange, zj), c["giro"])
    por_fl_joelho = 2 * m_fl_joelho / (RS06.n_m4 * RS06.d_circ_m4 / 2)
    r.append(("Coxa", "6 parafusos M4 8.8 do flange do atuador do joelho: tração no mais puxado",
              por_fl_joelho / M4_AREA, ACO_88, "MPa"))
    r.append(("Coxa", "o mesmo parafuso: plástico sob arruela de 9 mm",
              por_fl_joelho / ARRUELA_M4, ESMAGA, "MPa"))
    # ---- suporte do giro (do atuador de giro ao da frente do quadril), impresso de lado
    y_perto = y_giro + RS00.d_circ_m3 / 2 * math.cos(math.radians(30))
    r.append(("Suporte do giro", f"prateleira de {E_GIRO:.0f} mm, na linha dos 2 parafusos M3 mais "
              "perto da chapa de fora, descontados furos e rebaixos: flexão",
              momento_lado(c, y_perto, Z_SH)
              / w_com_furos(56.0, E_GIRO, p_rebaixo=E_GIRO - P.SOB_CABECA_PERNA[2]), PLANO, "MPa"))
    por_carcaca = m_giro / (2 * (y_perto - y_giro)) / 2
    r.append(("Suporte do giro", "2 parafusos M3 mais puxados da carcaça do atuador de giro: "
              "plástico sob arruela de 7 mm", por_carcaca / ARRUELA_M3, ESMAGA, "MPa"))
    r.append(("Suporte do giro", f"os mesmos parafusos: a arruela furando os "
              f"{num(P.SOB_CABECA_PERNA[2])} mm de plástico sob a cabeça: corte",
              fura(por_carcaca, 7.0, P.SOB_CABECA_PERNA[2]), CORTE_CAMADAS, "MPa"))
    sigma, z = pior_secao(c, Y_CQ, z_giro, zq - 18.0)
    r.append(("Suporte do giro", "chapa de fora, do atuador de giro ao quadril, no pior ponto: "
              "flexão", sigma, PLANO, "MPa"))
    m_quadril = momento_lado(c, yh + RS06.h_flange, zq)
    r.append(("Suporte do giro", "6 parafusos M4 8.8 do flange do atuador da frente do quadril: "
              "tração no mais puxado", 2 * m_quadril / (RS06.n_m4 * RS06.d_circ_m4 / 2) / M4_AREA,
              ACO_88, "MPa"))
    r.append(("Suporte do giro", "o mesmo parafuso: plástico sob arruela de 9 mm",
              2 * m_quadril / (RS06.n_m4 * RS06.d_circ_m4 / 2) / ARRUELA_M4, ESMAGA, "MPa"))
    # ---- elo do quadril (do atuador da frente ao lateral), impresso deitado
    # sobre a chapa de lado. O momento de lado da perna sai do atuador da
    # frente pelo disco e vai para trás, até a chapa de trás, torcendo a
    # chapa de lado
    m_elo = momento_lado(c, yh + E_DISCO / 2, zq)
    r.append(("Elo do quadril", f"chapa de lado de {E_DISCO:.0f} mm, entre o atuador e a chapa de "
              "trás: torção com o momento de lado", tau_torcao(m_elo, 57.0, E_DISCO), CORTE_PLANO,
              "MPa"))
    r_m3 = RS06.d_circ_m3 / 2
    braco = r_m3 * (math.sin(math.radians(67.5)) - math.sin(math.radians(22.5)))
    r.append(("Elo do quadril", "2 parafusos M3 mais puxados do disco, na carcaça do atuador da "
              "frente: plástico sob arruela de 7 mm",
              m_elo / braco / 2 / ARRUELA_M3, ESMAGA, "MPa"))
    r.append(("Elo do quadril", f"os mesmos parafusos: a arruela furando os "
              f"{num(P.SOB_CABECA_PERNA[1])} mm de plástico sob a cabeça: corte",
              fura(m_elo / braco / 2, 7.0, P.SOB_CABECA_PERNA[1]), CORTE_CAMADAS, "MPa"))
    # a chapa de trás fica atrás da linha da perna: o peso, que desce mais à
    # frente, dobra essa chapa
    x_meio = X_ELO - E_ELO / 2
    m_tras = c["V"] * (c["x_cop"] - x_meio)
    largura = yh + E_DISCO - (yq - 28.0)
    l_can, f_can = P.CANALETA_FIOS
    r.append(("Elo do quadril", f"chapa de trás de {E_ELO:.0f} mm, com a canaleta dos fios: flexão, "
              "com o peso descendo à frente dela", m_tras / w_com_canaleta(largura, E_ELO, l_can, f_can),
              PLANO, "MPa"))
    # torção: a canaleta tira rigidez na proporção de t³ no trecho dela
    perda = 1 - l_can / largura * (1 - ((E_ELO - f_can) / E_ELO) ** 3)
    r.append(("Elo do quadril", "chapa de trás, com a canaleta: torção do giro da perna (corte "
              "entre camadas)", tau_torcao(c["giro"], largura, E_ELO) / perda, CORTE_CAMADAS, "MPa"))
    m_lado = c["V"] * (c["x_cop"] - (P.X_QUADRIL_LADO - RS06.h_flange))
    r.append(("Elo do quadril", "6 parafusos M4 8.8 do flange do atuador lateral do quadril: tração "
              "no mais puxado", 2 * m_lado / (RS06.n_m4 * RS06.d_circ_m4 / 2) / M4_AREA, ACO_88, "MPa"))
    r.append(("Elo do quadril", "o mesmo parafuso: plástico sob arruela de 9 mm",
              2 * m_lado / (RS06.n_m4 * RS06.d_circ_m4 / 2) / ARRUELA_M4, ESMAGA, "MPa"))
    return r


def conta_pelve(c):
    """Estrutura da pelve. Cada atuador lateral do quadril é preso pela face
    na chapa de trás, por 8 parafusos M3. O peso desce à frente dessa chapa e
    tenta arrancar o atuador dela. A conta supõe que só seguram os 4
    parafusos que têm o bloco logo à frente: 2 junto do piso e 2 junto da
    espinha do meio."""
    r = []
    raio = RS06.d_circ_m3 / 2
    m_y = c["V"] * (c["x_cop"] - P.X_QUADRIL_LADO)                  # peso à frente da chapa
    m_z = c["giro"] + c["H"] * (c["x_cop"] - P.X_QUADRIL_LADO)      # giro da perna e força de lado
    pos = [(raio * math.cos(math.radians(a)), raio * math.sin(math.radians(a)))
           for a in (67.5, 112.5, 157.5, 202.5)]
    cy = sum(p[0] for p in pos) / 4
    cz = sum(p[1] for p in pos) / 4
    i_y = sum((p[1] - cz) ** 2 for p in pos)
    i_z = sum((p[0] - cy) ** 2 for p in pos)
    tracao = max(abs(m_y * (p[1] - cz) / i_y) + abs(m_z * (p[0] - cy) / i_z) for p in pos)
    r.append(("Pelve", "parafuso M3 8.8 mais puxado da carcaça do atuador lateral do quadril, "
              "contando só os 4 que têm o bloco logo à frente: tração", tracao / M3_AREA, ACO_88,
              "MPa"))
    r.append(("Pelve", "o mesmo parafuso: plástico sob arruela de 7 mm",
              tracao / ARRUELA_M3, ESMAGA, "MPa"))
    sob = P.SOB_CABECA_PERNA[0]
    r.append(("Pelve", f"o mesmo parafuso: a arruela furando os {num(sob)} mm de plástico sob a "
              "cabeça: corte", fura(tracao, 7.0, sob), CORTE_CAMADAS, "MPa"))
    braco = R_FURO_PELVE - raio
    r.append(("Pelve", f"chapa de trás de {E_PELVE:.0f} mm, do parafuso mais puxado até o bloco "
              f"({braco:.0f} mm), descontados o furo e o rebaixo da cabeça: flexão",
              tracao * braco / w_com_furos(7.0 + 2 * braco, E_PELVE, n=1, p_rebaixo=E_PELVE - sob),
              PLANO, "MPa"))
    # no plano da chapa: o torque de abrir a perna e o peso, nos 8 parafusos
    torque = min(PICO_06 * 1000, momento_lado(c, yq, P.Z_QUADRIL_LADO))
    corte = torque / (8 * raio) + math.hypot(c["V"], c["H"]) / 8
    r.append(("Pelve", "furos dos 8 parafusos M3 na chapa de trás: pressão, com o torque de abrir "
              "a perna e o peso", corte / (3.0 * sob), ESMAGA, "MPa"))
    return r


def conta_cintura(c):
    """Caixa da bateria, que é a cintura do robô. Só as duas paredes de lado
    entram na conta: o piso e o teto fecham o tubo, e as tampas da frente e
    de trás são aparafusadas. Os esforços entram por cima, onde o peito é
    preso nas duas paredes, e são calculados na base delas."""
    r = []
    t = c["tronco"]
    s = secao_cintura()
    alto = dim.Z_OMBRO * 1000 - Z_CAIXA                 # dos ombros à base das paredes
    m_lado = t["lado"] + t["H"] * alto
    r.append(("Cintura", "as duas paredes de lado da caixa da bateria, na base: flexão nos dois "
              "sentidos mais compressão, somadas",
              t["V"] / (2 * s["area"]) + t["frente"] / s["w_frente"] + m_lado / s["w_lado"],
              PLANO, "MPa"))
    r.append(("Cintura", "uma parede de lado sozinha, dobrando para o lado com a força de lado, "
              "sem a ajuda do teto nem das tampas: flexão",
              t["H"] / 2 * H_CAIXA / s["w_so"], PLANO, "MPa"))
    r.append(("Cintura", "paredes de lado: corte com o giro do tronco (entre camadas)",
              1.5 * t["giro"] / (2 * s["y_meio"]) / s["area"], CORTE_CAMADAS, "MPa"))
    # piso: faixa apoiada nas duas paredes, com o peso da bateria espalhado
    pressao = t["bateria"] / (P.BATERIA[0] * P.BATERIA[1])
    r.append(("Cintura", f"piso de {P.PISO_BATERIA:.0f} mm sob a bateria, apoiado nas duas paredes: "
              "flexão com o peso dela", pressao * (2 * Y_CAIXA) ** 2 / 8 / (P.PISO_BATERIA ** 2 / 6),
              PLANO, "MPa"))
    return r


def conta_peito(c):
    """Estrutura do peito. Cada atuador da frente do ombro é preso pela face
    num disco, por 6 parafusos M3. O torque de levantar o braço para a frente
    corta esses parafusos; o de abrir o braço para o lado, que vem do outro
    atuador do ombro, tenta arrancar o atuador do disco. Dali os esforços
    descem pelo berço até a parede da caixa da bateria, onde o peito é preso
    por 4 parafusos M4 de cada lado."""
    r = []
    t = c["tronco"]
    frente, lado = t["frente"] / 2, t["lado"] / 2           # de um ombro só
    raio = RS00.d_circ_m3 / 2
    m_lado = lado + PESO_BRACO * (Y_OMBRO - Y_DISCO_OMBRO)
    # 6 parafusos num círculo: o mais puxado fica a 0,866 do raio da linha do meio
    tracao = m_lado * 0.866 * raio / (3 * raio ** 2)
    r.append(("Peito", "parafuso M3 8.8 mais puxado da carcaça do atuador da frente do ombro, "
              "com o braço abrindo para o lado: tração", tracao / M3_AREA, ACO_88, "MPa"))
    r.append(("Peito", "o mesmo parafuso: plástico sob arruela de 7 mm",
              tracao / (math.pi / 4 * (7.0 ** 2 - 3.4 ** 2)), ESMAGA, "MPa"))
    braco = P.D_DISCO_OMBRO / 2 - raio
    r.append(("Peito", f"disco do ombro de {ESP:.0f} mm, do parafuso mais puxado até a borda "
              f"({braco:.0f} mm), descontados o furo e o rebaixo da cabeça: flexão (entre camadas)",
              tracao * braco / w_com_furos(7.0 + 2 * braco, ESP, n=1,
                                           p_rebaixo=ESP - P.SOB_CABECA_CARCACA), CAMADAS, "MPa"))
    corte = frente / (RS00.n_m3 * raio) + PESO_BRACO / RS00.n_m3
    r.append(("Peito", "furos dos 6 parafusos M3 no disco do ombro: pressão, com o torque de "
              "levantar o braço e o peso dele", corte / (3.0 * P.SOB_CABECA_CARCACA), ESMAGA, "MPa"))
    # as duas chapas que ligam um ombro ao outro, quando os dois braços abrem juntos
    alto = Z_ALTO_PEITO - 2.0 - Z_TETO_CAIXA
    r.append(("Peito", f"chapa das costas de {P.CHAPA_COSTAS:.0f} mm, no meio do peito, com os dois "
              "braços abrindo para o lado ao mesmo tempo: flexão",
              m_lado / w_ret(P.CHAPA_COSTAS, alto), PLANO, "MPa"))
    # a mesma chapa na seção da janela dos cabos, ao lado do mini PC
    _, _, za, zb = P.JANELA_COSTAS
    r.append(("Peito", f"a mesma chapa na seção da janela dos cabos, de {zb - za:.0f} mm de altura, "
              "onde sobram uma tira embaixo e outra em cima: flexão",
              m_lado / w_com_janela(P.CHAPA_COSTAS, alto, za - Z_TETO_CAIXA, zb - Z_TETO_CAIXA),
              PLANO, "MPa"))
    # fixação na cintura: 4 parafusos de cada lado, todos trabalhando em corte.
    # Soma o pior de cada esforço, como se caíssem no mesmo parafuso
    x, z0, z1 = P.PARAFUSOS_PEITO
    r_grupo = math.hypot(x, (z1 - z0) / 2)
    entre_paredes = 2 * secao_cintura()["y_meio"]
    por_m4 = (math.hypot(t["V"], t["H"]) / 8            # peso e força de lado, nos 8
              + frente / (4 * r_grupo)                  # torque de um ombro, nos 4 do lado dele
              + (t["lado"] + t["H"] * (dim.Z_OMBRO * 1000 - (z0 + z1) / 2)) / entre_paredes / 4
              + t["giro"] / entre_paredes / 4)
    r.append(("Peito", "parafuso M4 8.8 mais carregado entre o berço e a parede da caixa da "
              "bateria (4 de cada lado): corte", por_m4 / M4_AREA, 0.58 * ACO_88, "MPa"))
    r.append(("Peito", "o mesmo parafuso: pressão no furo da parede da caixa, na espessura média "
              "dela, descontada a cabeça escareada",
              por_m4 / (4.0 * (secao_cintura()["media"] - 2.3)), ESMAGA, "MPa"))
    return r


def conta_cabeca(c):
    """Pescoço e estrutura da cabeça. O torque do servo de inclinação passa
    pela chapa presa ao disco dele e desce pelo pescoço; o do servo de giro
    torce o pescoço. A seção que manda é a garganta."""
    r = []
    t = c["cabeca"]
    s = secao_garganta()
    m_lado = t["H"] * (Z_CABECA - Z_GARGANTA)
    r.append(("Pescoço", f"garganta, de {s['fundo']:.0f} mm da frente para trás: flexão nos dois "
              "sentidos mais compressão, somadas (entre camadas)",
              t["V"] / s["area"] + t["inclina"] / s["w_frente"] + m_lado / s["w_lado"],
              CAMADAS, "MPa"))
    r.append(("Pescoço", "garganta: torção com o servo de giro, no círculo que cabe dentro da "
              "seção (entre camadas)", 2 * t["giro"] / (math.pi * s["raio"] ** 3),
              CORTE_CAMADAS, "MPa"))
    # chapa que pendura a cabeça no disco do servo: leva o torque de inclinar
    # no plano dela, mais a parte dela do peso e da força de lado
    e, largura = P.CHAPA_CABECA, 20.0
    alto = math.hypot(STS3215.tras, STS3215.largura / 2) + 2.0
    r.append(("Cabeça", f"chapa de {e:.0f} x {largura:.0f} mm presa ao disco do servo de "
              "inclinação: flexão no plano, com o torque de inclinar, mais a força de lado e o peso",
              t["inclina"] / w_ret(e, largura) + t["H"] / 2 * alto / w_ret(largura, e)
              + t["V"] / 2 / (e * largura), PLANO, "MPa"))
    r.append(("Cabeça", "chapa da esquerda no disco do servo de inclinação, três M3 no círculo de "
              f"{2 * R_DISCO_SERVO:.0f} mm, com {num(P.SOB_CABECA_DISCO)} mm de plástico sob a "
              "cabeça: pressão nos furos",
              t["inclina"] / R_DISCO_SERVO / 3 / (3.0 * P.SOB_CABECA_DISCO), ESMAGA, "MPa"))
    r.append(("Pescoço", "coluna no disco do servo de giro, três M3 no mesmo círculo: pressão "
              "nos furos, com o torque de girar mais a força de lado",
              (t["giro"] / R_DISCO_SERVO + t["H"]) / 3 / (3.0 * P.SOB_CABECA_DISCO), ESMAGA, "MPa"))
    por_parafuso = t["inclina"] / R_CARCACA_CIMA / 4
    r.append(("Pescoço", f"garfo do servo de inclinação, quatro parafusos de {num(D_PA2)} mm "
              f"na carcaça, com {num(P.SOB_CABECA_PA2)} mm de plástico sob a cabeça: pressão nos "
              "furos, se o torque de inclinar passasse só por eles e não pelo bolso",
              por_parafuso / (D_PA2 * P.SOB_CABECA_PA2), ESMAGA, "MPa"))
    alto, esp, rasgo, meia = P.GARFO_PESCOCO
    r.append(("Pescoço", f"dente do garfo, de {num(meia - rasgo / 2)} x {num(esp)} mm, com a força do "
              "parafuso de cima: flexão no plano dele, onde ele sai da bola (mesma hipótese)",
              por_parafuso * (STS3215.furos_cima[1] - 6.0) / w_ret(esp, meia - rasgo / 2),
              PLANO, "MPa"))
    r.append(("Peito", f"prateleira do servo de giro, quatro parafusos de {num(D_PA2)} mm na "
              "carcaça: pressão nos furos, se o torque de girar passasse só por eles",
              t["giro"] / R_CARCACA_BAIXO / 4 / (D_PA2 * P.SOB_CABECA_PA2), ESMAGA, "MPa"))
    return r


def conta_braco(c):
    """Braço. As quatro peças são em L e seguram o atuador só de um lado: o
    que manda é o momento, que pode vir em qualquer direção conforme a pose.
    Cada seção é conferida no sentido mais fraco dela."""
    r = []
    b = c["braco"]
    # ---- suporte do ombro, impresso com o disco de trás na mesa e a luva de pé
    s = secao_sela()
    r.append(("Suporte do ombro", "luva mais sela, entre o disco de trás e o cubo: flexão no "
              "sentido mais fraco (entre camadas)", b["ombro"] / min(s["w_u"], s["w_v"]), CAMADAS,
              "MPa"))
    r_meio = P.RAIO_LUVA - P.LUVA_OMBRO / 2
    r.append(("Suporte do ombro", f"luva de {num(P.LUVA_OMBRO)} mm: torção, como tubo fechado (corte "
              "entre camadas)", b["ombro"] / (2 * math.pi * r_meio ** 2 * P.LUVA_OMBRO),
              CORTE_CAMADAS, "MPa"))
    # o atuador é preso pela face no disco de trás e o corpo dele apoia na
    # ponta da luva: o momento de lado vira um par de forças, uma em cada ponta
    alavanca = P.X_LUVA - X_OL - 10.0 + ESP / 2
    r.append(("Suporte do ombro", "luva: tração, como uma cinta, nos 20 mm da ponta, com o corpo do "
              "atuador forçando para fora", b["ombro"] / alavanca / 2 / (20.0 * P.LUVA_OMBRO), PLANO,
              "MPa"))
    # o cubo tem os seis rebaixos dos parafusos do flange, de onde o cubo
    # acaba para fora
    r_reb, r_circ = P.D_REBAIXO_ARRUELA_M3 / 2, RS00.d_circ_m4 / 2
    i_cubo = (math.pi * 18.0 ** 4 / 4 - 6 * math.pi * r_reb ** 4 / 4
              - 3 * math.pi * r_reb ** 2 * r_circ ** 2)
    r.append(("Suporte do ombro", "cubo de 36 mm, na junção com a sela, descontados os seis "
              f"rebaixos de {num(P.D_REBAIXO_ARRUELA_M3)} mm dos parafusos do flange: flexão",
              b["ombro"] / (i_cubo / 18.0), PLANO, "MPa"))
    # ---- as quatro juntas: parafusos
    por_flange = 2 * b["ombro"] / (RS00.n_m4 * RS00.d_circ_m4 / 2)
    r.append(("Braço, as quatro juntas", "parafuso M3 8.8 mais puxado do flange do atuador (6 no "
              f"círculo de {RS00.d_circ_m4:.0f} mm): tração", por_flange / M3_AREA, ACO_88, "MPa"))
    arruela = math.pi / 4 * (7.0 ** 2 - 3.4 ** 2)
    r.append(("Braço, as quatro juntas", "o mesmo parafuso: plástico sob arruela de 7 mm",
              por_flange / arruela, ESMAGA, "MPa"))
    por_carcaca = 2 * b["ombro"] / (RS00.n_m3 * RS00.d_circ_m3 / 2)
    r.append(("Braço, as quatro juntas", "parafuso M3 mais puxado da carcaça do atuador (6 no "
              f"círculo de {RS00.d_circ_m3:.0f} mm): plástico sob arruela de 7 mm",
              por_carcaca / arruela, ESMAGA, "MPa"))
    r.append(("Braço, as quatro juntas", "o mesmo parafuso: a arruela furando os "
              f"{num(P.SOB_CABECA_CARCACA)} mm de plástico que ficam sob a cabeça, no fundo do "
              "rebaixo: corte", por_carcaca / (math.pi * 7.0 * P.SOB_CABECA_CARCACA),
              CORTE_CAMADAS, "MPa"))
    # ---- braço, impresso com o piso na mesa e a coluna de pé
    s = secao_coluna(Z_ENCOSTO + 2.0)
    r.append(("Braço", "coluna de trás, logo acima do atuador de giro: flexão no sentido mais fraco "
              "(entre camadas)", b["ombro"] / min(s["w_u"], s["w_v"]), CAMADAS, "MPa"))
    r.append(("Braço", "coluna de trás, na mesma altura: torção (corte entre camadas)",
              tau_secao(b["ombro"], s), CORTE_CAMADAS, "MPa"))
    s = secao_coluna(Z_GB + COMP_00 - 6.5)
    r.append(("Braço", "coluna com o encosto, na altura do bolso do plugue: flexão no sentido mais "
              "fraco (entre camadas)", b["ombro"] / min(s["w_u"], s["w_v"]), CAMADAS, "MPa"))
    r.append(("Braço", "coluna com o encosto, na mesma altura: torção (corte entre camadas)",
              tau_secao(b["ombro"], s), CORTE_CAMADAS, "MPa"))
    piso = largura_casca(perfil_braco(), Z_GB - ESP / 2, X_COLUNA, "y")
    r.append(("Braço", f"piso de {ESP:.0f} mm, entre a coluna e o atuador de giro, sem contar o "
              "encosto: flexão",
              b["giro"] / w_ret(piso, ESP), PLANO, "MPa"))
    r.append(("Braço", "piso, no mesmo lugar: torção", tau_torcao(b["giro"], piso, ESP),
              CORTE_PLANO, "MPa"))
    # ---- garfo do cotovelo, impresso com a chapa de lado na mesa
    gola = perfil_gola_braco()
    chapa = largura_casca(gola, P.Z_COTOVELO + 33.0, Y_COT + ESP / 2, "x", P.FRENTE_GARFO)
    r.append(("Garfo do cotovelo", f"chapa de lado de {ESP:.0f} mm, entre o atuador do cotovelo e o "
              "teto: flexão para o lado", b["cotovelo"] / w_ret(chapa, ESP), PLANO, "MPa"))
    r.append(("Garfo do cotovelo", "chapa de lado, no mesmo lugar: torção",
              tau_torcao(b["cotovelo"], chapa, ESP), CORTE_PLANO, "MPa"))
    t = secao_teto_garfo()
    # os rebaixos dos parafusos do flange do giro atravessam o teto e a cunha.
    # Medido no modelo, eles tiram até 18,4% da seção, a 12 mm do eixo; a conta
    # desconta 20% da seção do canto, que é mais fina
    r.append(("Garfo do cotovelo", "teto com a cunha, no canto com a chapa de lado, descontados "
              "os rebaixos dos parafusos: flexão (entre camadas)",
              b["giro"] / (t["w"] * (1 - FUROS_CUNHA)), CAMADAS, "MPa"))
    r.append(("Garfo do cotovelo", "teto com a cunha, no mesmo lugar: torção (corte entre camadas)",
              b["giro"] * t["grossa"] / (t["j"] * (1 - FUROS_CUNHA)), CORTE_CAMADAS, "MPa"))
    # a canaleta do cabo corta a cunha de lado a lado: ali só o teto trabalha.
    # Ele só existe do eixo para fora, mas nessa linha tem a largura toda da gola
    tc = secao_teto_garfo(canaleta=True)
    r.append(("Garfo do cotovelo", "teto com a cunha, na linha da canaleta do cabo, onde a cunha "
              "só existe por cima do túnel e, na curva, sobra só o teto, descontados os rebaixos "
              "dos parafusos: flexão (entre camadas)",
              b["giro"] / (tc["w"] * (1 - FUROS_CUNHA)), CAMADAS, "MPa"))
    r.append(("Garfo do cotovelo", "teto com a cunha, no mesmo lugar: torção (corte entre camadas)",
              b["giro"] * tc["grossa"] / (tc["j"] * (1 - FUROS_CUNHA)), CORTE_CAMADAS, "MPa"))
    # ---- antebraço, impresso com a chapa de fora na mesa
    dobra = math.radians(120.0)
    na_ombreira = (P.FUNDO_DO_BRACO + 36.0 * math.cos(dobra)) / math.sin(dobra)
    chapa = P.MEIA_CHAPA_ANTEBRACO + min(P.MEIA_CHAPA_ANTEBRACO, na_ombreira)
    r.append(("Antebraço", f"chapa de fora de {ESP:.0f} mm, entre o disco e a ombreira: flexão para "
              "o lado", b["cotovelo"] / w_ret(chapa, ESP), PLANO, "MPa"))
    r.append(("Antebraço", "a mesma chapa: flexão no plano dela, com o torque do cotovelo",
              b["cotovelo"] / w_ret(ESP, chapa), PLANO, "MPa"))
    r.append(("Antebraço", "a mesma chapa: torção", tau_torcao(b["torce"], chapa, ESP),
              CORTE_PLANO, "MPa"))
    # corpo do antebraço: a calha. A força é a do cotovelo, aplicada no meio
    # da mão, para a frente ou para o lado
    forca = b["cotovelo"] / MAO
    t = P.PAREDE_ANTEBRACO
    z_meio = Z_SERVO_PUNHO + STS3215.altura / 2
    s = secao_calha(z_meio)
    r.append(("Antebraço", f"calha de {num(t)} mm de parede, aberta do lado do tronco, no meio do "
              "servo e sem contar a tampa: flexão com a mão forçada de lado",
              forca * (z_meio - Z_MAO) / s["w_v"], PLANO, "MPa"))
    r.append(("Antebraço", "a mesma seção: flexão com a mão forçada para a frente",
              forca * (z_meio - Z_MAO) / s["w_u"], PLANO, "MPa"))
    # torção: a calha é aberta, mas fica presa nos dois colares do servo. A
    # torção passa de um colar para o outro pela parede da frente e pela de
    # trás, cada uma com uma força de lado, como vigas curtas presas nas duas
    # pontas. A de trás é a mais fina: o bolso do servo come um pouco dela
    cortante = b["torce"] / s["dentro_x"]
    vao = STS3215.altura - 2 * P.COLAR_PUNHO
    fundo = s["fora_y"] - (P.Y_OMBRO - P.CORTE_TAMPA_ANTEBRACO)
    r.append(("Antebraço", f"calha entre os dois colares do servo: torção, pela parede da frente "
              f"e pela de trás, que atrás do servo tem {num(parede_atras_do_servo())} mm (flexão "
              "no plano delas)", cortante * vao / 2 / w_ret(parede_atras_do_servo(), fundo),
              PLANO, "MPa"))
    # a força de lado passa da chapa de fora para a calha pela parede de fora,
    # que embaixo do teto tem a espessura da chapa e afina até o colar de cima
    # do servo. Ela trabalha como viga em pé, apoiada no teto e no colar
    z_teto = Z_TETO_CALHA - P.TETO_ANTEBRACO / 2
    z_colar = Z_TRAVESSA + (P.TRAVESSA_PUNHO - P.COLAR_PUNHO) / 2
    no_teto = forca * (z_teto - Z_MAO)
    alto = secao_calha(Z_TETO_CALHA - P.TETO_ANTEBRACO)
    r.append(("Antebraço", f"parede de fora da calha, de {ESP:.0f} mm embaixo do teto: flexão com a "
              "mão forçada de lado", no_teto / w_ret(alto["dentro_x"], ESP), PLANO, "MPa"))
    colar = secao_calha(z_colar)
    faixa = colar["fora_y"] - t - (P.Y_OMBRO + STS3215.largura / 2 + 0.3)
    apoio = no_teto / (z_teto - z_colar)
    r.append(("Antebraço", f"colar de cima do servo, na faixa de {faixa:.0f} mm entre o bolso e a "
              "parede de fora: flexão no plano dele, com a força que a parede de fora descarrega",
              apoio * colar["dentro_x"] / 8 / w_ret(P.COLAR_PUNHO + P.TRAVESSA_PUNHO, faixa),
              PLANO, "MPa"))
    # ---- punho: a mão forçada de lado apoia no piso por baixo, pelo batente,
    # e por cima, pelo prato
    par = forca * (Z_PISO_PUNHO + P.PISO_PUNHO / 2 - Z_MAO) / (R_APOIO_PUNHO + R_APOIO_MAO)
    f = faixa_piso_punho()
    r.append(("Antebraço", f"piso do punho, de {num(P.PISO_PUNHO)} mm, na faixa ao lado do furo do "
              "lado do tronco, com a aba: flexão com a força do prato ou do batente",
              par * 2 * R_FURO_PUNHO / 8 / f["w"], PLANO, "MPa"))
    # o rasgo do cabo do servo dos dedos corta o prato e o pescoço da mão. Na
    # conta ele cai sempre no pior lugar: dentro do quarto do anel que apoia
    quarto = math.pi * ((P.PRATO_PUNHO[0] / 2) ** 2 - R_FURO_PUNHO ** 2) / 4
    largura_rasgo, fundo_rasgo = P.RASGO_CABO_PUNHO[1], P.RASGO_CABO_PUNHO[2]
    rasgo_prato = largura_rasgo * (P.PRATO_PUNHO[0] / 2 - R_FURO_PUNHO) + 2.5 * 2.0   # com a boca
    r.append(("Prato do punho", "apoio no piso, num quarto do anel, descontado o rasgo do cabo: "
              "pressão", par / (quarto - rasgo_prato), ESMAGA, "MPa"))
    r.append(("Prato do punho", "borda além do pescoço da mão, descontado o rasgo do cabo: flexão",
              par * (R_APOIO_PUNHO - P.D_PESCOCO_MAO / 2)
              / w_ret(math.pi / 2 * P.D_PESCOCO_MAO / 2 - largura_rasgo, P.PRATO_PUNHO[1]),
              PLANO, "MPa"))
    r.append(("Mão", "pescoço, descontados quatro furos de parafuso e o rasgo do cabo: tração "
              "(entre camadas)",
              par / (math.pi * P.D_PESCOCO_MAO ** 2 / 4 - 4 * math.pi * P.D_FURO_M3 ** 2 / 4
                     - largura_rasgo * (P.D_PESCOCO_MAO / 2 - fundo_rasgo)),
              CAMADAS, "MPa"))
    # os quatro M3 que prendem a mão e o prato no disco do servo: os dois do
    # lado para onde a mão é forçada levam a força do batente
    coroa = math.pi / 4 * (5.7 ** 2 - P.D_FURO_M3 ** 2)
    r.append(("Mão", "cabeça abaulada de 5,7 mm de cada M3 do punho no fundo do rebaixo do teto, "
              "dois parafusos levando a força: pressão", par / 2 / coroa, ESMAGA, "MPa"))
    r.append(("Mão", "os mesmos parafusos, M3 8.8: tração", par / 2 / M3_AREA, ACO_88, "MPa"))
    r.append(("Prato do punho", "quatro M3 no círculo de "
              f"{2 * R_DISCO_SERVO:.0f} mm, com o torque do servo do punho: pressão nos furos",
              TORQUE_SERVO * 1000 / R_DISCO_SERVO / 4 / (3.0 * P.PRATO_PUNHO[1]), ESMAGA, "MPa"))
    r.append(("Antebraço", f"prateleira do servo do punho, dois parafusos de {num(D_PA2)} mm na "
              "carcaça: pressão nos furos, se o torque do servo passasse só por eles e não pelos "
              "colares", TORQUE_SERVO * 1000 / STS3215.meio_furos / 2 / (D_PA2 * P.SOB_CABECA_PA2),
              ESMAGA, "MPa"))
    r.append(("Servo do punho", f"atrito do prato e do batente no piso (coeficiente {num(ATRITO)}), "
              "contra o torque do servo", ATRITO * par * (R_APOIO_PUNHO + R_APOIO_MAO) / 1000,
              TORQUE_SERVO,
              "N·m"))
    # ---- mão: é uma pinça. O torque do servo dos dedos chega ao que ela
    # segura por um dedo só, que é o pior caso, e volta pelo polegar
    m = medidas_mao()
    t_mao = b["mao"]
    f_ponta = t_mao / m["ponta"]
    r.append(("Dedos", f"um dedo só, de {num(P.DEDO[0])} x {num(P.DEDO[1])} mm, levando o torque "
              "todo do servo, com a força na ponta: flexão onde ele sai da barra",
              f_ponta * (m["ponta"] - m["r_fora"]) / w_ret(P.DEDO[0], P.DEDO[1]), PLANO, "MPa"))
    r.append(("Dedos", "barra que junta os dedos, com a força no mínimo, o dedo mais longe do "
              "braço que o servo move: torção (corte entre camadas)",
              tau_torcao(f_ponta * (m["ponta"] - m["r_meio"]), m["larg_barra"], P.BARRA_PENTE[0]),
              CORTE_CAMADAS, "MPa"))
    r.append(("Dedos", "a mesma barra: flexão, do mínimo até o braço da frente",
              f_ponta * m["vao_barra"] / w_ret(P.BARRA_PENTE[0], m["larg_barra"]), PLANO, "MPa"))
    r.append(("Dedos", f"braço da frente, de {num(P.BRACO_PENTE)} mm, entre o disco e a barra: "
              "flexão", (t_mao - f_ponta * P.DISCO_PENTE / 2)
              / w_ret(P.BRACO_PENTE, m["larg_braco"]), PLANO, "MPa"))
    r.append(("Dedos", "braço da frente no disco do servo, quatro M3 no círculo de "
              f"{2 * R_DISCO_SERVO:.0f} mm, com {num(P.SOB_CABECA_DISCO)} mm de plástico sob a "
              "cabeça: pressão nos furos",
              t_mao / R_DISCO_SERVO / 4 / (3.0 * P.SOB_CABECA_DISCO), ESMAGA, "MPa"))
    r.append(("Dedos", "braço de trás no disco de trás do servo, que gira solto no pino de 6 mm "
              "do corpo: a força do dedo sobre esse pino, de plástico (pressão no furo do disco, "
              f"de {num(STS3215.e_disco_tras)} mm)", f_ponta / (6.0 * STS3215.e_disco_tras),
              ESMAGA, "MPa"))
    r.append(("Palma", f"parede da frente, quatro parafusos de {num(D_PA2)} mm na carcaça do "
              "servo dos dedos: pressão nos furos, se o torque do servo passasse só por eles",
              t_mao / R_CARCACA_CIMA / 4 / (D_PA2 * P.SOB_CABECA_PA2), ESMAGA, "MPa"))
    f_pega = t_mao / m["pega"]
    r.append(("Polegar", "os dedos apertando a ponta dele: flexão onde ele sai do reforço da "
              "palma (entre camadas)",
              f_pega * m["polegar_fora"] / w_ret(P.LADO_POLEGAR, P.LADO_POLEGAR), CAMADAS, "MPa"))
    r.append(("Palma", "parede do lado da coxa com o reforço e o polegar, na altura do eixo dos "
              "dedos: flexão com o polegar apertado (entre camadas)",
              f_pega * m["polegar_eixo"] / w_ret(P.LADO_POLEGAR, m["esp_base"]), CAMADAS, "MPa"))
    # o servo travado gira o corpo dele dentro do bolso da palma: uma ponta
    # empurra a parede do lado da coxa e a outra empurra a tampa das costas
    f_corpo = t_mao / (2 / 3 * STS3215.comprimento)
    r.append(("Palma", f"parede do lado da coxa e tampa das costas, de {num(m['parede_y'])} mm, "
              "com o corpo do servo empurrando metade da altura: flexão, como faixa apoiada nas "
              "duas bordas", f_corpo * (STS3215.altura + 0.6) / 8
              / w_ret(STS3215.comprimento / 2, m["parede_y"]), PLANO, "MPa"))
    # a mão forçada de lado: o momento passa das paredes da palma para o
    # pescoço pelo teto, que tem o bolso do servo por baixo
    momento = forca * (m["z_teto"] - Z_MAO)
    # do lado de trás a passagem do plugue e o rasgo do cabo tiram um canto
    # dessa faixa: da borda dela até onde o rasgo acaba, na linha em que a
    # passagem termina. O rasgo só corta 4 dos 6 mm, mas é descontado inteiro
    x_fim = -(STS3215.altura / 2 + 0.3) - P.CANAL_CABO_MAO[0] + P.PASSAGEM_TETO_MAO[0]
    tirado = P.D_PESCOCO_MAO / 2 + x_fim + P.RASGO_CABO_PUNHO[1] / 2 * math.sqrt(2)
    r.append(("Palma", f"teto de {num(P.TETO_PALMA)} mm por cima do servo, entre a parede e o "
              "pescoço da mão, do lado em que passam o plugue e o cabo do servo dos dedos, com a "
              "mão forçada de lado: flexão",
              momento / (1.178 * P.D_PESCOCO_MAO / 2) * m["vao_teto"]
              / w_ret(P.D_PESCOCO_MAO - tirado, P.TETO_PALMA), PLANO, "MPa"))
    # os rebaixos das cabeças dos M3 do punho ficam no teto, mas todos dentro
    # do círculo do pescoço da mão, que é maciço por cima deles: a seção que
    # manda continua sendo a da borda do pescoço, a da linha acima
    return r


def atuadores(c):
    """Esforços que passam pelo rolamento de saída de cada atuador e que o
    manual não diz se ele aguenta: (atuador, força radial N, momento N·m)."""
    biela = abs(c["biela"])
    return [
        ("Tornozelo, lado (RobStride 00)", biela, biela * (abs(X_BIELA) - 24.0 - RS00.h_flange) / 1000),
        ("Tornozelo, frente (RobStride 00)", c["V"], momento_lado(c, Y_SUPORTE, 0.0) / 1000),
        ("Joelho (RobStride 06)", c["V"], momento_lado(c, Y_CANELA, zj) / 1000),
        ("Giro do quadril (RobStride 00); a força é ao longo do eixo", c["V"],
         math.hypot(momento_lado(c, y_giro, z_giro), c["joelho"]) / 1000),
        ("Quadril, frente (RobStride 06)", c["V"], momento_lado(c, yh + RS06.h_flange, zq) / 1000),
        ("Quadril, lado (RobStride 06)", c["V"],
         c["V"] * (c["x_cop"] - (P.X_QUADRIL_LADO - RS06.h_flange)) / 1000),
        ("Ombro, frente (RobStride 00)", PESO_BRACO,
         (c["tronco"]["lado"] / 2 + PESO_BRACO * (Y_OMBRO - Y_DISCO_OMBRO)) / 1000),
        ("Ombro, lado (RobStride 00)", PESO_BRACO, c["tronco"]["frente"] / 2 / 1000),
        ("Giro do braço (RobStride 00); a força é ao longo do eixo", c["braco"]["peso_giro"],
         c["braco"]["giro"] / 1000),
        ("Cotovelo (RobStride 00)", c["braco"]["peso_cotovelo"], c["braco"]["cotovelo"] / 1000),
        ("Pescoço, giro (STS3215); a força é ao longo do eixo", c["cabeca"]["V"],
         (c["cabeca"]["inclina"] + c["cabeca"]["H"] * (Z_CABECA - P.Z_PESCOCO)) / 1000),
    ]


def teto_sela(graus):
    """Espessura da sela do suporte do ombro num ângulo (180 é o meio dela), em mm."""
    borda = P.Y_OMBRO - (P.TRONCO_LARGURA / 2 + P.FOLGA + P.COLAR_OMBRO)
    return borda / math.cos(math.radians(180.0 - graus)) - RAIO_00 - P.FOLGA_SELA


def num(v):
    if v >= 100:
        return f"{v:.0f}"
    duas = v > 10 and round(v, 1) != round(v, 2)       # 15,85 kg, mas 35,0 MPa
    return (f"{v:.2f}" if duas and v < 20 else f"{v:.1f}").replace(".", ",")


TEXTO_PARAFUSOS_SERVO_CABECA = (
    "Parafusos dos dois servos do pescoço, pelas medidas do modelo 3D do fabricante:\n\n"
    f"- **Servo de giro**: fica de pé no peito, preso na prateleira por quatro parafusos "
    f"autoatarraxantes de {num(D_PA2)} x 6 mm, que sobem por baixo dela e entram nos furos da tampa "
    f"de baixo do servo. A cabeça fica num rebaixo de {num(P.D_CABECA_PA2)} mm, com "
    f"{num(P.SOB_CABECA_PA2)} mm de plástico sob ela. Em volta de cada furo um pilar de "
    f"{num(P.D_PILAR_SERVO)} mm sobe {num(STS3215.apoio_baixo)} mm até a carcaça, que ali é mais "
    "baixa. Os conectores do servo ficam nessa mesma tampa: a prateleira tem uma janela de "
    f"{num(P.JANELA_PLUGUE_SERVO[1] - P.JANELA_PLUGUE_SERVO[0])} x "
    f"{num(2 * P.JANELA_PLUGUE_SERVO[2])} mm por onde os plugues entram.\n"
    "- **Coluna do pescoço**: presa no disco desse servo por três M3 x 6, o de trás e os dois do "
    f"lado, com {num(P.SOB_CABECA_DISCO)} mm de plástico sob a cabeça. Eles são apertados por cima, "
    "pelo fundo do bolso do servo de inclinação, antes de ele entrar. Falta o da frente: o furo "
    "dele abriria na garganta.\n"
    "- **Servo de inclinação**: do lado do disco de saída a bola continua "
    f"{num(P.GARFO_PESCOCO[1] + 0.3)} mm além do servo, e dela sobe um garfo de dois dentes, até "
    f"{num(P.GARFO_PESCOCO[0])} mm acima do eixo. O servo é preso nele por quatro parafusos de "
    f"{num(D_PA2)} x 6 mm, nos furos da tampa de cima, que entram pela esquerda. O rasgo entre "
    f"os dentes, de {num(P.GARFO_PESCOCO[2])} mm, é por onde o eixo passa quando o servo entra "
    "por cima, sem o disco. A fixação não vai na tampa de baixo porque é nela que ficam os "
    "conectores.\n"
    "- **Cabeça**: a chapa da esquerda é presa no disco de saída por três M3 x 6, e a da direita "
    "no disco de trás por três M3 x 8, todos de cabeça abaulada. Em cada uma falta o parafuso de baixo, que ficaria com "
    "a cabeça para fora da casca. O disco de trás substitui o pino M4 que havia ali.\n"
    "- **Conectores**: os do servo de inclinação ficam virados para a direita, entre o servo e "
    f"a chapa da direita da cabeça, que passa a {num(P.PAREDE_BOLA + P.FOLGA_BOLA)} mm da tampa. "
    "Se o plugue com os fios dobrados não couber nesse vão, a chapa da direita sai e a cabeça "
    "fica presa só pelo disco de saída.\n\n"
    "O que não dá para tirar do modelo do fabricante: a profundidade dos furos da carcaça, o "
    "material do disco (a rosca dele tem só 2,5 mm) e a folga do disco de trás no pino. É para "
    "conferir com o servo na mão antes de imprimir.\n")

TEXTO_PARAFUSOS_SERVO_BRACO = (
    "- **Parafusos do punho e da mão**: o servo do punho é preso na prateleira por dois parafusos "
    f"autoatarraxantes de {num(D_PA2)} x 6 mm, nos furos de trás da tampa de cima dele; a chave "
    f"entra por dois furos de {num(P.ACESSO_PUNHO)} mm no piso do punho. Os colares continuam "
    "segurando o corpo contra o torque. Os conectores desse servo ficam virados para cima: a "
    "travessa tem uma janela por onde os plugues entram, vindos da calha. A mão é presa por quatro M3 x 16 de cabeça abaulada, que "
    "sobem de dentro da palma, atravessam o teto, o pescoço da mão e o prato e pegam a rosca do "
    "disco do servo: entram antes do servo dos dedos. O servo dos dedos é preso na parede da "
    f"frente da palma por quatro parafusos de {num(D_PA2)} x 6 mm, de fora para dentro; os dois "
    "de baixo ficam sob o braço dos dedos e entram antes dele. Cada braço dos dedos leva "
    "quatro M3 de cabeça abaulada no disco dele: M3 x 6 no da frente e M3 x 8 no de trás.")


def relatorio():
    normal, extremo = casos()
    r = ["# Resistência das pernas, da pelve, da cintura, do peito, da cabeça e dos braços\n",
         "Gerado por `cad/resistencia.py`. É conta de mão, com fórmulas de viga e de junta "
         "aparafusada, peça por peça. Serve para achar o que está fraco antes de imprimir. "
         "Não substitui o ensaio da perna impressa, na etapa 3.\n",
         "## Cargas\n",
         f"O robô pesa {num(dim.massa_total())} kg ({PESO:.0f} N). A conta usa dois casos:\n"]
    for c in (normal, extremo):
        r.append(f"- **{c['nome']}**: {c['texto']}. Peso na perna: {c['V']:.0f} N; força de lado: "
                 f"{c['H']:.0f} N; biela: {abs(c['biela']):.0f} N; tornozelo da frente: "
                 f"{c['frente'] / 1000:.1f} N·m; joelho: {c['joelho'] / 1000:.1f} N·m; "
                 f"giro: {c['giro'] / 1000:.1f} N·m.".replace(".", ",").replace(",;", ".;")
                 .replace(", Peso", ". Peso").rstrip(",") + ".")
    tn, fn = forcas_no_pino(normal)
    te, fe = forcas_no_pino(extremo)
    r.append(f"\nForça do pino em cada orelha do berço: {tn:.0f} N atrás e {fn:.0f} N na frente no "
             f"passo normal; {te:.0f} N atrás e {fe:.0f} N na frente no caso extremo. A orelha de "
             "trás leva mais porque a biela fica 36 mm atrás do meio da perna.\n")
    r.append("O caso extremo soma coisas que quase nunca acontecem juntas. Ele existe para mostrar "
             "o que quebra primeiro numa queda ou num tranco.\n")
    r.append(f"Para a cintura a carga é outra: o que fica do piso da bateria para cima, que pesa "
             f"{num(M_CIMA)} kg com os dois braços. No passo normal: {normal['tronco']['texto']} "
             f"({num(normal['tronco']['frente'] / 1000)} N·m em cada sentido). No caso extremo: "
             f"{extremo['tronco']['texto']} ({num(extremo['tronco']['frente'] / 1000)} N·m para a "
             f"frente, {num(extremo['tronco']['lado'] / 1000)} N·m para o lado, "
             f"{num(extremo['tronco']['giro'] / 1000)} N·m de giro e {extremo['tronco']['H']:.0f} N "
             "de lado).\n")

    r.append("## Material e tensões admissíveis\n")
    r.append("Peças impressas em PA-CF, secas. As folhas de dados consultadas dão de 63 a 88 MPa "
             "de tração no plano das camadas e de 47 a 64 MPa entre camadas, conforme a marca. A "
             "conta parte de 70 e de 40 MPa e divide por 2:\n")
    r.append("| Esforço | Admissível |")
    r.append("|---|---|")
    for nome, v in (("Tração, compressão e flexão no plano das camadas", PLANO),
                    ("Tração entre camadas", CAMADAS),
                    ("Corte entre camadas", CORTE_CAMADAS),
                    ("Pressão de parafuso ou pino no furo", ESMAGA),
                    ("Parafuso de aço 8.8 (escoamento de 640 MPa dividido por 1,5)", ACO_88),
                    ("Parafuso de aço 10.9 (940 MPa dividido por 1,5)", ACO_109),
                    ("Bucha de bronze sinterizado (carga estática de catálogo)", BRONZE)):
        r.append(f"| {nome} | {v:.0f} MPa |")
    r.append(f"\nTerminal rotular M5: {ROTULA:.0f} N, a menor carga estática radial entre os "
             "modelos consultados.\n")
    r.append("Para a conta valer, cada peça tem de ser impressa com as camadas no sentido do "
             "esforço:\n")
    r.append("| Peça | Como imprimir | Por quê |")
    r.append("|---|---|---|")
    for linha in (
            ("Canela (casca, chapa do joelho e haste numa peça só)",
             "com a frente da canela na mesa e a abertura de trás para cima",
             "o esforço ao longo da perna fica no plano das camadas; o furo do pino sai de pé, redondo"),
            ("Antepara da panturrilha", "deitada", "é uma chapa"),
            ("Manivela", "deitada", "é uma chapa"),
            ("Berço do tornozelo", "com a orelha de trás na mesa, e suporte sob a orelha da frente",
             "as duas orelhas e a flexão da chapa ficam no plano das camadas"),
            ("Suporte do pé", "de lado, com o perfil em L na mesa",
             "a dobra do L não fica entre camadas"),
            ("Chapa do pé", "deitada", "é uma chapa"),
            ("Coxa e suporte do giro (chapa de fora, prateleira e disco numa peça só)",
             "de lado, com o perfil em L na mesa",
             "a dobra do L e a flexão da chapa de fora ficam no plano das camadas"),
            ("Estrutura da pelve, com a caixa da bateria",
             "com a chapa de trás na mesa, os furos dos atuadores de pé e a caixa da bateria "
             "aberta para cima",
             "a flexão da chapa de trás e a das paredes da caixa ficam no plano das camadas, os "
             "furos saem redondos e nada precisa de suporte por baixo"),
            ("Tampa da bateria e tampa de trás da cintura", "de pé, como ficam no robô",
             "não levam carga na conta; a face de fora sai lisa"),
            ("Pescoço", "de cabeça para baixo, com o alto da bola na mesa",
             "a bola e a garganta sobem sem suporte, e o fundo do bolso do servo sai em ponte de "
             "26 mm. A flexão e a torção da garganta ficam entre camadas, e a conta usa os "
             "valores mais baixos"),
            ("Estrutura da cabeça", "de cabeça para baixo, com o prato na mesa",
             "as duas chapas sobem de pé, e a flexão delas com o torque de inclinar fica no plano "
             "das camadas"),
            ("Suporte do ombro", "com o disco de trás na mesa e a luva de pé, com suporte sob o cubo",
             "a luva trabalha como cinta e o disco como chapa, os dois no plano das camadas. A "
             "flexão e a torção do conjunto ficam entre camadas, e a conta usa os valores mais "
             "baixos"),
            ("Braço", "com o piso na mesa e a coluna de pé, com suporte sob o cubo",
             "a flexão e a torção do piso ficam no plano das camadas, e o encosto sobe sem "
             "suporte. As da coluna ficam entre camadas, e a conta usa os valores mais baixos"),
            ("Garfo do cotovelo", "com a chapa de lado na mesa e o teto de pé",
             "a flexão e a torção da chapa de lado ficam no plano das camadas. As do teto ficam "
             "entre camadas; por isso a cunha"),
            ("Antebraço", "com a chapa de fora na mesa e a calha aberta para cima, com suporte "
             "sob a parede de fora da calha",
             "a flexão e a torção da chapa e a flexão das paredes da calha ficam no plano das "
             "camadas. O bolso do servo, os colares, o piso e o teto sobem de pé, sem suporte "
             "por dentro. A torção da calha fica entre camadas, e a conta usa o valor mais baixo"),
            ("Tampa do antebraço", "com a face de fora para baixo", "não leva carga na conta"),
            ("Prato do punho", "deitado", "é um disco"),
            ("Palma, com o polegar", "de cabeça para baixo, com o pescoço na mesa",
             "as paredes, o polegar e o bolso do servo sobem de pé, sem suporte por dentro, e a "
             "flexão do teto fica no plano das camadas. A flexão do polegar e a tração do "
             "pescoço ficam entre camadas, e a conta usa os valores mais baixos"),
            ("Tampa da palma", "deitada", "a flexão fica no plano das camadas"),
            ("Dedos", "deitados, com as costas dos dedos na mesa e os dois braços de pé",
             "a flexão dos dedos, da barra e dos braços fica no plano das camadas. A torção da "
             "barra fica entre camadas, e a conta usa o valor mais baixo"),
            ("Estrutura do peito", "com a chapa das costas na mesa e a frente aberta para cima",
             "a flexão da chapa das costas fica no plano das camadas e os furos dos discos dos "
             "ombros saem de pé. Foi desenhada para sair sem suporte; falta conferir no fatiador "
             "o alto do furo de cada disco e a borda de baixo dos discos. A flexão dos discos "
             "fica entre camadas, e a conta usa o valor mais baixo para ela"),
            ("Elo do quadril", "deitado sobre a chapa de lado, com o disco na mesa",
             "a torção da chapa de lado e a flexão da chapa de trás ficam no plano das camadas")):
        r.append("| " + " | ".join(linha) + " |")

    r.append("\n## Verificações\n")
    r.append("Folga é o admissível dividido pelo valor calculado. Abaixo de 1,0x não passa.\n")
    r.append("| Peça | Verificação | Passo normal | Folga | Caso extremo | Folga | Admissível |")
    r.append("|---|---|---|---|---|---|---|")
    fracos = []
    for a, b in zip(conta(normal), conta(extremo)):
        peca, item, vn, adm, un = a
        ve = b[2]
        fn_, fe_ = adm / max(vn, 1e-9), adm / max(ve, 1e-9)

        def folga(f):
            return "mais de 20x" if f > 20 else f"{f:.1f}x".replace(".", ",")
        marca = " **não passa**" if fe_ < 1.0 else ""
        r.append(f"| {peca} | {item} | {num(vn)} {un} | {folga(fn_)} | {num(ve)} {un} | "
                 f"{folga(fe_)}{marca} | {num(adm)} {un} |")
        if fe_ < 1.3:
            fracos.append((peca, item, fn_, fe_))
    r.append("\n### O que ficou com menos de 1,3x no caso extremo\n")
    for peca, item, f1, f2 in fracos:
        r.append(f"- {peca}, {item}: {f2:.1f}x no caso extremo e {f1:.1f}x no passo normal."
                 .replace(".", ",").replace(",x", "x").rstrip(",") + ".")

    r.append("\n## Casca da canela como estrutura\n")
    r.append(f"Da panturrilha para baixo a casca é a estrutura, com parede de {num(PAREDE)} mm, "
             "impressa numa peça só com a chapa do joelho e a haste do tornozelo. A antepara de "
             f"{ESP:.0f} mm, com o contorno de dentro da casca, segura o atuador lateral pela face e "
             "fecha a seção. A parte de trás da antepara é uma tampa aparafusada, que a conta não "
             "considera. Seções, sem a tampa:\n")
    r.append("| Altura (mm) | Largura x fundo (mm) | Área (mm²) | Módulo de flexão, frente-trás "
             "(mm³) | Módulo de flexão, lado (mm³) | Tensão no caso extremo (MPa) | Torção com a "
             "seção fechada (MPa) | Torção se a antepara não fechasse (MPa) |")
    r.append("|---|---|---|---|---|---|---|---|")
    biela = abs(extremo["biela"])
    for z in ALTURAS:
        s = secao_casca(z)
        sigma = ((extremo["V"] + biela) / s["area"] + extremo["joelho"] / s["w_y"]
                 + momento_lado(extremo, yq, zj) / s["w_x"])
        fechada = extremo["giro"] / (2 * s["celula"] * PAREDE)
        aberta = extremo["giro"] * PAREDE / secao_casca(z, com_antepara=False)["aberta"]
        r.append(f"| {z:.0f} | {s['largura']:.0f} x {s['fundo']:.0f} | {s['area']:.0f} | "
                 f"{s['w_y']:.0f} | {s['w_x']:.0f} | {num(sigma)} | {num(fechada)} | {num(aberta)} |")
    r.append(f"\nA casca com parede de {num(PAREDE)} mm, do tornozelo até abaixo do joelho, pesa "
             f"perto de {massa_casca(zp - 7, 209):.0f} g em PA-CF.\n")
    r.append("O que essa conta supõe: a seção inteira trabalha junta (a chapa do joelho entra só "
             "de um lado, e a carga leva alguns centímetros para se espalhar); a antepara, "
             "aparafusada em volta, fecha a seção para a torção, apesar da abertura da manivela. "
             "A última coluna mostra quanto a torção sobe se ela não fechar.\n")

    r.append("## Joelho, coxa e quadril\n")
    r.append("As chapas da perna ficam só do lado de fora, e o peso desce pelo meio. No caso "
             "extremo isso dá de 31 a 44 N·m de momento de lado, do joelho ao quadril. Com as "
             "chapas de 8 mm da versão 0.15, o disco do joelho ficava em 0,7x, a chapa da coxa em "
             "0,6x e a do suporte do giro em 0,5x. O que mudou:\n")
    w_j, _, _, media_j = secao_coxa(zj + 40.0, Y_CJ)
    w_q, _, _, media_q = secao_coxa(z_giro + 40.0, Y_CQ)
    r.append(f"- **Atuadores recuados**: o do joelho foi {P.RECUO_JOELHO:.0f} mm para dentro e o da "
             f"frente do quadril, {P.RECUO_QUADRIL:.0f} mm. A espessura a mais das chapas cresce para "
             "dentro, e a perna não alarga por fora.")
    r.append(f"- **Discos presos às carcaças** (o da canela, no joelho, e o do elo, no quadril): "
             f"{E_DISCO:.0f} mm. A conta desconta os furos e os rebaixos das cabeças, com arruela: "
             f"{num(P.D_REBAIXO_ARRUELA_M3)} mm de diâmetro e 3,5 mm de fundo.")
    s = P.SOB_CABECA_PERNA
    r.append("- **Parafusos das seis juntas da perna**: os furos e os rebaixos estão no modelo. O "
             "corpo de cada atuador é preso pela face com parafusos M3, com a cabeça e a arruela "
             f"de 7 mm escondidas num rebaixo de {num(P.D_REBAIXO_ARRUELA_M3)} mm: M3 x 12 na chapa "
             f"de trás da pelve ({num(s[0])} mm de plástico sob a cabeça), M3 x 16 nos discos do "
             f"quadril e do joelho ({num(s[1])} mm), M3 x 12 na prateleira do giro ({num(s[2])} mm), "
             f"M3 x 10 no berço ({num(s[5])} mm) e M3 x 8 na antepara ({num(s[4])} mm). A rosca no "
             "atuador fica com 5 a 6 mm no RobStride 06, que tem 8,5 mm de furo, e 3,5 a 4 mm no "
             "00, que tem 5. No flange a cabeça fica num rebaixo na face de fora da peça, sempre "
             "dentro da área do cubo, e o parafuso atravessa o cubo: M4 x 20 no quadril de lado, "
             "M4 x 25 no quadril da frente e no joelho, com arruela de 9 mm; M3 x 25 com arruela "
             "larga, de 9 mm, no giro; M3 x 20 no tornozelo da frente; M3 x 8 na manivela. No "
             "atuador lateral do tornozelo os parafusos vão sem arruela, os 4 da carcaça e os 6 do "
             "flange: o rebaixo da arruela deixaria menos de 1 mm de parede na antepara e na "
             "manivela. Na pelve, 5 dos 8 rebaixos de cada lado passam 0,3 mm da borda do anel e "
             "ficam abertos de lado; a arruela ainda apoia inteira.")
    r.append("- **Chapas de fora da coxa**: enchem a casca, de dentro até "
             f"{P.PELE_COXA:.0f} mm da superfície. Ficam com {media_j:.0f} mm de espessura média "
             f"abaixo do atuador de giro e {media_q:.0f} mm acima dele, mais grossas no meio que "
             "nas bordas. Por fora a peça tem a forma da casca e é pintada de branco, como a canela.")
    r.append(f"- **Prateleiras do atuador de giro**: {E_GIRO:.0f} mm cada, no lugar de 8. A emenda "
             f"da coxa desceu {E_GIRO - ESP:.0f} mm.")
    r.append(f"- **Elo do quadril**: a chapa de lado tem {E_DISCO:.0f} mm e a de trás, {E_ELO:.0f} "
             "mm, engrossada para trás, por baixo da almofada branca. Com 8 mm, a de trás já "
             "ficava no limite no passo normal, porque o peso desce 7 cm à frente dela.")
    r.append(f"- **Passagens dos fios** (versão 0.27): a canaleta de {num(P.CANALETA_FIOS[0])} x "
             f"{num(P.CANALETA_FIOS[1])} mm na face de dentro da chapa da coxa e na face da frente da "
             "chapa de trás do elo entra nas contas acima. O rasgo de saída da espiral, nos discos "
             "do elo e da canela, fica entre dois parafusos e acaba antes da linha dos dois de "
             "baixo, que é a seção conferida; a chapa de lado do elo, que trabalha na torção, não "
             "foi cortada. Não entram na conta: a canaleta do suporte do giro, na altura do cubo, "
             "acima do trecho conferido da chapa; o rasgo e a canaleta da chapa de trás da pelve; e "
             f"o rebaixo de {num(P.RELEVO_CANELA[4])} mm na parede de dentro da canela, ao lado do atuador "
             "lateral do tornozelo, que tira cerca de 2% da área da seção da casca.\n")

    r.append("## Pelve\n")
    r.append("Os dois atuadores laterais do quadril ficam lado a lado, a 16 mm um do outro, com a "
             "saída para trás. Uma peça só segura os dois e leva o peso do tronco até eles:\n")
    r.append(f"- **Chapa de trás** de {E_PELVE:.0f} mm, onde cada atuador é aparafusado pela face, "
             "com 8 parafusos M3. Para ela ter essa espessura, os dois atuadores foram 2 mm para a "
             "frente.")
    r.append(f"- **Bloco** à frente da chapa, com um furo de {2 * R_FURO_PELVE:.0f} mm para cada "
             "atuador, que entra pela frente. Entre os dois furos sobra a espinha do meio, com "
             f"{2 * (yq - R_FURO_PELVE):.0f} mm no ponto mais estreito; ela continua "
             f"{P.QUILHA_PELVE:.0f} mm abaixo do eixo, como quilha. Do eixo para cima o bloco enche "
             "a bacia branca até 1 mm da superfície.")
    r.append(f"- **Piso da bateria**, de {P.PISO_BATERIA:.0f} mm, em cima. Ele é o fundo da caixa "
             "da bateria, que sai na mesma peça (ver a seção da cintura).")
    r.append("- **Rasgo do conector**: o conector de cada atuador aponta 45° para cima e para o "
             "meio do robô. O rasgo vai da frente do bloco até ele e serve de canal para o cabo.\n")
    r.append("O peso desce à frente da chapa de trás e tenta arrancar o atuador dela. A conta "
             "supõe que só seguram os 4 parafusos que têm o bloco logo à frente. Entre a espinha e "
             "o bloco de cima os esforços são baixos, porque ali a peça é maciça. Por baixo de cada "
             "atuador fica só o anel da chapa de trás, que a conta não aproveita.\n")

    s = secao_cintura()
    r.append("## Cintura\n")
    r.append("A cintura é a caixa da bateria, que sai na mesma peça da estrutura da pelve: o piso, "
             f"duas paredes de lado e um teto de {num(P.TETO_BATERIA)} mm. É um tubo aberto na frente "
             "e atrás. A bateria entra pela frente, como uma gaveta, e as duas aberturas são "
             "fechadas por tampas aparafusadas. Por fora as paredes são a faixa preta da cintura:\n")
    r.append(f"- **Paredes de lado**: {num(s['grossa'])} mm de espessura no meio e "
             f"{num(s['fina'])} mm nas pontas, onde a faixa faz a curva ({num(s['media'])} mm em "
             f"média), por {X_CAIXA[1] - X_CAIXA[0]:.0f} mm de comprimento e {H_CAIXA:.0f} mm de "
             "altura livre. Elas nascem do bloco da pelve e da chapa de trás, sem emenda.")
    r.append("- **Seção da faixa**: os cantos ficaram um pouco mais cheios (expoente 5 no lugar de "
             "4, cerca de 2 mm a mais na diagonal). Com a forma antiga, os cantos da bateria "
             "furavam a faixa. A largura e a profundidade da cintura são as mesmas.")
    r.append(f"- **Tampa da frente**: a frente da faixa, presa por 4 parafusos M3 em dois batentes "
             f"de {P.BATENTE_TAMPA:.0f} mm, um sob o piso e outro sobre o teto. O batente de baixo é "
             "estreito, porque dos lados dele passam os dois atuadores do quadril na montagem.")
    r.append(f"- **Tampa de trás**: as costas da faixa, da pelve até 2 mm abaixo do mini PC, com um "
             f"canal de {P.DUTO_CABOS[0]:.0f} x {P.CANAL_CABOS:.0f} mm por dentro.")
    r.append(f"- **Caminho dos cabos**: um duto de {P.DUTO_CABOS[0]:.0f} x {P.DUTO_CABOS[1]:.0f} mm "
             "por cima da espinha da pelve e por baixo do piso, da frente do bloco (onde saem os "
             "cabos dos dois atuadores) até as costas; dali os cabos sobem pelo canal da tampa de "
             "trás e entram no peito por baixo do mini PC.\n")
    r.append("A conta só usa as duas paredes de lado, e supõe que o peito é preso nas duas: assim "
             "o momento de lado vira compressão numa parede e tração na outra. Os esforços são "
             "baixos, porque as paredes são largas e ficam longe uma da outra. O que manda na "
             "cintura não é a resistência das paredes, e sim o que ainda não foi desenhado: os "
             "parafusos das tampas e a fixação da bateria. A fixação do peito está na seção "
             "seguinte. A "
             "medida da bateria no modelo é a das células; com fitas, isolamento e a placa de "
             "proteção o pacote real pode ser alguns milímetros maior, e cada milímetro a mais de "
             "largura sai da espessura das paredes.\n")

    x_m4, z0_m4, z1_m4 = P.PARAFUSOS_PEITO
    r.append("## Peito\n")
    r.append("O peito é uma peça só, como uma banheira aberta na frente. Ela fica por dentro da "
             f"casca branca, a {P.PELE_COXA:.0f} mm da superfície, e segura os dois atuadores da "
             "frente dos ombros, o servo de giro do pescoço e o mini PC:\n")
    r.append(f"- **Chapa das costas** de {P.CHAPA_COSTAS:.0f} mm, do teto da caixa da bateria até "
             "o alto do peito. O mini PC encosta nela por trás. De cada lado dele ela tem uma "
             f"janela de {P.JANELA_COSTAS[1] - P.JANELA_COSTAS[0]:.0f} x "
             f"{P.JANELA_COSTAS[3] - P.JANELA_COSTAS[2]:.0f} mm para os cabos (versão 0.28), que entra "
             "na conta. A conta toma a chapa sozinha, sem a parede de cima e sem os berços, que "
             "ajudam.")
    r.append(f"- **Disco do ombro**, de {ESP:.0f} mm, de cada lado: fecha a ponta da banheira. O "
             f"atuador é aparafusado nele pela face, com {RS00.n_m3} parafusos M3, e a saída "
             "passa pelo furo do meio, para o braço.")
    r.append(f"- **Berço** por baixo de cada atuador: enche o espaço entre o arco de baixo do "
             f"peito e o corpo do atuador, e desce por fora da parede da caixa da bateria. Atrás "
             f"do eixo do ombro ele sobe {P.BERCO_OMBRO:.0f} mm acima dele; à frente fica abaixo "
             "do atuador, que entra reto pela frente.")
    r.append(f"- **Parede** de {P.PAREDE_PEITO:.0f} mm que acompanha a casca por dentro, dos "
             "discos à chapa das costas e de um ombro ao outro por cima, com o furo do pescoço.")
    r.append(f"- **Prateleira e duas nervuras** de {P.PRATELEIRA_PESCOCO:.0f} mm para o servo de "
             "giro do pescoço, presas na chapa das costas. O servo entra por cima.")
    r.append(f"- **Fixação na cintura**: 4 parafusos M4 de cada lado, de dentro da caixa da "
             f"bateria para o berço, a {x_m4:.0f} mm à frente e atrás do eixo dos ombros, nas "
             f"alturas de {z0_m4:.0f} e {z1_m4:.0f} mm. Só dá para apertar com a bateria fora.\n")
    r.append("A conta supõe que o torque de cada ombro desce pelo berço do lado dele até a parede "
             "da caixa, sem passar pelo meio do peito: a peça é aberta na frente e torce com "
             "facilidade de um ombro para o outro. Quando os dois braços abrem para o lado ao "
             "mesmo tempo, os dois momentos se anulam pela chapa das costas, e é essa a linha da "
             "chapa na tabela. Nos parafusos da cintura a conta soma o pior de cada esforço no "
             "mesmo parafuso. Os furos dos parafusos, os insertos de rosca e a fixação do mini PC "
             "e do servo do pescoço não estão no modelo.\n")

    g = secao_garganta()
    r.append("## Pescoço e cabeça\n")
    r.append(f"A carga aqui é pequena. No passo normal: {normal['cabeca']['texto']} "
             f"({num(normal['cabeca']['inclina'] / 1000)} N·m no eixo de inclinação). No caso "
             f"extremo: {extremo['cabeca']['texto']}. São duas peças:\n")
    r.append(f"- **Pescoço**: gira com o servo de giro, que fica dentro do peito. Embaixo é uma "
             f"coluna de {2 * P.RAIO_PESCOCO:.0f} mm, aparafusada no disco desse servo. Em cima é "
             f"uma bola de {2 * P.BOLA_PESCOCO:.0f} mm, centrada no eixo de inclinação, com um bolso "
             "onde o servo de inclinação entra por cima. Entre as duas fica a garganta: a "
             f"metade da frente da coluna afina em cone, até {g['fundo']:.0f} mm da frente para "
             "trás, para a borda da cabeça passar quando ela olha para baixo. Atrás, um canal de "
             f"{P.CANAL_PESCOCO[0]:.0f} mm de largura leva os cabos da cabeça para baixo.")
    r.append(f"- **Estrutura da cabeça**: duas chapas de {P.CHAPA_CABECA:.0f} mm descem até o eixo "
             "de inclinação, uma de cada lado do pescoço. A da esquerda é aparafusada no disco de "
             "saída do servo; a da direita, no disco de trás dele, que gira solto no mesmo eixo. "
             "Em cima elas são unidas "
             f"pelo prato de {P.PRATO_CABECA:.0f} mm, que passa por cima do servo e vai até a casca. "
             "A casca, a câmera e o alto-falante são presos nele.")
    r.append(f"- **Soquete**: por baixo, a casca da cabeça tem um furo redondo em volta da bola, "
             f"com {P.FOLGA_BOLA:.0f} mm de folga. Como a bola é centrada no eixo, o furo continua "
             "fechado por ela quando a cabeça inclina.\n")
    r.append("O pescoço e a cabeça sobram em todas as linhas da tabela. O que essa conta não "
             "cobre é a queda do robô sobre a cabeça, que só se resolve com ensaio.\n")
    r.append(TEXTO_PARAFUSOS_SERVO_CABECA)

    r.append("## Braço\n")
    coluna, teto = secao_coluna(Z_ENCOSTO + 2.0), secao_teto_garfo()
    r.append("No braço o que manda é momento, e ele pode vir em qualquer direção, conforme a pose. "
             f"No uso normal: {normal['braco']['texto']} ({num(normal['braco']['ombro'] / 1000)} N·m "
             f"no ombro, {num(normal['braco']['giro'] / 1000)} N·m no atuador de giro e "
             f"{num(normal['braco']['cotovelo'] / 1000)} N·m no cotovelo). No caso extremo: "
             f"{extremo['braco']['texto']}. A força que acompanha esses momentos é pequena e não "
             "entra na conta.\n")
    r.append("As quatro peças são em L e seguram o atuador só de um lado, pela face. Para "
             "aguentar o momento no sentido mais fraco, elas enchem a casca por dentro, como as "
             "chapas de fora da coxa:\n")
    r.append(f"- **Suporte do ombro**: do atuador da frente do ombro para o lateral. Atrás, um disco "
             f"de {ESP:.0f} mm, onde o atuador lateral é preso pela face. Em volta do corpo dele, uma "
             f"luva de {num(P.LUVA_OMBRO)} mm de parede e {num(P.X_LUVA - X_OL)} mm de comprimento, "
             "que cobre três quartos dele; mais à frente a casca do braço fecha e não sobra "
             "espaço. Do lado do tronco, uma sela que "
             f"enche o espaço entre o tronco e o atuador, de {teto_sela(180.0):.0f} mm no meio a "
             f"{teto_sela(P.SELA_OMBRO[0]):.0f} mm em "
             "cima, e que liga tudo ao cubo do atuador da frente. Sem a luva, o disco de trás "
             "sozinho dobraria quando o braço é forçado de lado. A luva é redonda em volta do "
             "eixo em que o braço abre, e a casca do braço gira por fora dela. O cubo tem "
             f"{P.ASSENTO_FLANGE_BRACO[0]:.0f} mm, porque atravessa o colar do ombro, de "
             f"{P.COLAR_OMBRO:.0f} mm, onde fica a espiral do cabo; uma aba de "
             f"{num(P.ABA_COLAR)} mm fecha o colar do lado do braço. A ponta da frente da sela é "
             "cortada embaixo, onde o cabo sai do colar, e a luva ganha uma lingueta ao lado do "
             "plugue, onde o cabo é preso.")
    r.append(f"- **Braço**: do atuador lateral do ombro para o de giro. Atrás, uma coluna que enche a "
             f"casca, com {coluna['dv']:.0f} mm de largura e {coluna['du']:.0f} mm de espessura. "
             f"Embaixo, um piso de {ESP:.0f} mm com o contorno de dentro da casca, onde o atuador de "
             "giro é preso pela face. Atrás desse atuador a coluna avança até o corpo "
             f"dele, dos dois lados do plugue, e para a frente até {P.ENCOSTO_BRACO:.0f} mm do eixo: "
             "é o encosto. Nessa altura a coluna tem um bolso para o plugue, e sozinha não "
             "aguentava a torção. O atuador entra pela frente, já com o cabo ligado. Do lado do "
             f"tronco o piso tem um rasgo de {num(2 * P.RASGO_PISO[0])} mm de largura, entre dois "
             "parafusos da carcaça, por onde os fios descem para o garfo; ele fica longe da "
             "seção conferida, que é a de trás, junto da coluna.")
    r.append(f"- **Garfo do cotovelo**: do atuador de giro para o do cotovelo. Um teto de {ESP:.0f} mm "
             f"e uma chapa de lado de {ESP:.0f} mm, que vai para trás até a casca, por dentro da "
             f"cotoveleira. No canto de dentro, por cima do atuador, uma cunha deixa o teto com "
             f"{teto['fina']:.0f} a {teto['grossa']:.0f} mm. O teto só existe do eixo do giro para o "
             "lado de fora; do outro lado fica só o cubo, e é por ali que os fios cruzam a junta "
             "do giro. Por baixo, rente ao atuador do cotovelo, a cunha tem "
             f"uma canaleta de {num(P.CANALETA_CUNHA[0])} x {num(P.CANALETA_CUNHA[3])} mm por "
             "onde os fios seguem para trás.")
    calha = secao_calha(Z_SERVO_PUNHO + STS3215.altura / 2)
    r.append(f"- **Antebraço**: uma chapa de fora de {2 * P.MEIA_CHAPA_ANTEBRACO:.0f} mm de largura, "
             "que desce do eixo do cotovelo, com um canto chanfrado para o cotovelo dobrar 120°. "
             f"Dela para baixo o corpo é uma calha oca, de {num(P.PAREDE_ANTEBRACO)} mm de parede, "
             f"que segue a casca por dentro e é aberta do lado do tronco; no meio do servo ela "
             f"tem {calha['du']:.0f} mm de frente a trás. O servo do punho entra por essa abertura "
             "e fica entre uma prateleira e uma travessa, com um colar em cada ponta. Uma tampa "
             "fecha a abertura, mas ela não entra na conta. Sem os colares, como seção aberta, "
             "a calha não aguentava a torção com o servo do punho travado: daria "
             f"{num(extremo['braco']['torce'] * P.PAREDE_ANTEBRACO / calha['j_aberta'])} MPa entre "
             f"camadas, para {num(CORTE_CAMADAS)} admissíveis. Com eles a calha fica presa de "
             f"{STS3215.altura - 2 * P.COLAR_PUNHO:.0f} em {STS3215.altura - 2 * P.COLAR_PUNHO:.0f} "
             "mm, e a torção passa pela parede da frente e pela de trás. "
             f"Embaixo do teto a parede de fora tem os {ESP:.0f} mm da chapa e "
             "afina até o colar de cima do servo: é por ela que a força de lado na mão passa da "
             "chapa para a calha.")
    r.append(f"- **Punho**: o piso da calha, de {num(P.PISO_PUNHO)} mm, tem um furo de "
             f"{num(2 * R_FURO_PUNHO)} mm. O pescoço da mão passa por ele e é preso num prato de "
             f"{P.PRATO_PUNHO[0]:.0f} mm, que fica por cima do piso e é mais largo que o furo; o "
             "prato é preso no disco do servo. Por baixo do piso a mão tem um batente de "
             f"{P.BATENTE_MAO:.0f} mm. Forçada de lado, a mão apoia no piso pelo batente e pelo prato, e o "
             "servo só leva o giro. O piso faz de mancal, plástico com plástico.")
    m = medidas_mao()
    aperto = aperto_da_carga()
    r.append("- **Mão**: é uma pinça com forma de mão. O servo fica de pé dentro da palma, com o "
             "eixo atravessado, na linha dos nós dos dedos. Os quatro dedos são uma peça só: um "
             "braço de cada lado da palma e, por baixo dela, a barra de onde os dedos saem. O "
             "braço da frente é preso no disco de saída do servo e o de trás no disco de trás "
             "dele, que gira solto no mesmo eixo. O "
             "polegar é fixo, nasce num reforço da palma do lado da coxa e desce quase paralelo "
             f"aos dedos. Os dedos giram {num(P.CURSO_MAO[1] - P.CURSO_MAO[0])}°: abertos, ficam a "
             f"{num(m['abertura'])} mm da ponta do polegar; fechados, encostam nele. O servo "
             f"travado aperta com {TORQUE_SERVO * 1000 / m['pega']:.0f} N na ponta do polegar. "
             f"Para segurar os {dim.CARGA_UTIL * 1000:.0f} g só por atrito (coeficiente "
             f"{num(ATRITO)}, vezes {dim.FATOR_DINAMICO:.0f} pelo tranco) ele precisa de "
             f"{num(aperto)} N·m, e segura {num(TORQUE_SERVO_NOMINAL)} N·m sem parar: "
             f"{num(TORQUE_SERVO_NOMINAL / aperto)}x.")
    r.append(TEXTO_PARAFUSOS_SERVO_BRACO)
    r.append("- **Parafusos das quatro juntas**: em cada junta o corpo do atuador é preso pela "
             f"face com seis M3 x 8, que atravessam a chapa de {ESP:.0f} mm e têm a cabeça e a "
             f"arruela num rebaixo de {num(P.D_REBAIXO_ARRUELA_M3)} mm; sobram "
             f"{num(P.SOB_CABECA_CARCACA)} mm de plástico sob a cabeça e 3,5 mm de rosca no "
             "atuador. A peça que o atuador move é presa no flange com seis M3 e três pinos de "
             "3 mm. A cabeça desses assenta onde o cubo acaba: M3 x 12 no ombro da frente, no "
             "giro e no cotovelo, e M3 x 16 no ombro de lado, com 3,5 mm de rosca no flange. Em "
             "todas as juntas a peça movida cobre as cabeças dos parafusos da carcaça: a ordem "
             "de montagem é prender primeiro o atuador e depois a peça no flange dele. No ombro "
             "da frente e no giro, os parafusos do flange ficam virados para o corpo do atuador "
             "seguinte, e têm de entrar antes dele.\n")
    r.append("O que essa conta não cobre: a queda do robô sobre o braço, e o robô se apoiando ou "
             "se levantando com as mãos. A luva só trabalha como cinta se ficar justa no corpo "
             f"do atuador; o modelo deixa {num(P.FOLGA_SELA)} mm, a acertar na impressão. Os furos "
             "e rebaixos dos parafusos das quatro juntas, dos dois servos, do prato e da mão "
             "estão no modelo; os das duas tampas, a do antebraço e a da palma, não.\n")

    r.append("## O que a conta não fecha: os rolamentos dos atuadores\n")
    r.append("Nos atuadores abaixo, a peça presa ao flange puxa de lado, e esse esforço passa "
             "pelo rolamento de saída. Os manuais não dizem quanto ele aguenta de lado. Reforçar as "
             "chapas não muda esses números.\n")
    r.append("| Atuador | Passo normal: força (N) | Momento de lado (N·m) | Caso extremo: força (N) "
             "| Momento de lado (N·m) |")
    r.append("|---|---|---|---|---|")
    for a, b in zip(atuadores(normal), atuadores(extremo)):
        r.append(f"| {a[0]} | {a[1]:.0f} | {num(a[2])} | {b[1]:.0f} | {num(b[2])} |")
    r.append("\nÉ para medir na bancada (etapa 2) e perguntar ao fabricante. Regra para o "
             "tornozelo lateral: se o rolamento do RobStride 00 não aguentar a força da biela, "
             "entram duas bielas, uma de cada lado do eixo, que dão torque puro e metade da força "
             "em cada uma.\n")
    return "\n".join(r) + "\n"


if __name__ == "__main__":
    texto = relatorio()
    saida = RAIZ / "saida" / "resistencia-pernas.md"
    saida.write_text(texto, encoding="utf-8", newline="\n")
    print(f"Gravado {saida}")
