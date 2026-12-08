"""Prévia de forma da carenagem, por cima do esqueleto de layout.

Serve para ver a proporção e o visual do robô com as cascas, antes de comprar
qualquer coisa. Cada casca é um volume fechado que envolve as chapas e os
atuadores daquele trecho; ainda não tem espessura, encaixes, divisão para
impressão nem passagem de cabo, e não entra no teste de colisão de cad/gerar.py.

Linguagem de forma, tirada da imagem de referência: cascas brancas de seção
oval no peito, na pelve, nas coxas, nas canelas, nos braços e na cabeça, que
terminam em arco em volta das juntas; juntas, cintura, pescoço, mãos e sapatos
pretos.
"""
import bisect
import math
from dataclasses import replace

from build123d import (Axis, Box, Circle, Cylinder, Edge, Ellipse, Line, Plane, Polygon, Pos,
                       Rectangle, Rot, Sphere, Spline, Vector, extrude, fillet, loft, make_face,
                       revolve, scale, make_hull)

from . import parametros as P
from .atuadores import RS00, RS06
from .esqueleto import (DESVIO_COTOVELO, Peca, centro_da_cabeca, circulos_pe, contorno_pe,
                        espelhar, meia_largura_pe, montar, ovo)

# peças do esqueleto que a carenagem substitui ou escurece
SUBSTITUIDAS = ("Tronco", "Pelve", "Cabeça", "Visor")
ESCURAS = ("Pé", "Palma")


# ------------------------------------------------------------------ utilitários
def secao(z, cx, cy, ax, ay, n, pontos=64):
    """Superelipse horizontal: n = 2 é uma elipse, n maior deixa mais quadrada.
    Os pontos ficam à mesma distância um do outro ao longo da curva, a partir
    da frente. Assim todas as seções têm a mesma parametrização e a superfície
    que passa por elas não sai enrugada."""
    fino = []
    for i in range(721):
        t = 2 * math.pi * i / 720
        c, s = math.cos(t), math.sin(t)
        fino.append((cx + ax * math.copysign(abs(c) ** (2 / n), c),
                     cy + ay * math.copysign(abs(s) ** (2 / n), s)))
    soma = [0.0]
    for a, b in zip(fino, fino[1:]):
        soma.append(soma[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    pts, j = [], 0
    for i in range(pontos):
        alvo = soma[-1] * i / pontos
        while soma[j + 1] < alvo:
            j += 1
        f = (alvo - soma[j]) / (soma[j + 1] - soma[j])
        pts.append(Vector(fino[j][0] + f * (fino[j + 1][0] - fino[j][0]),
                          fino[j][1] + f * (fino[j + 1][1] - fino[j][1]), z))
    curva = Edge.make_spline(pts, periodic=True, scale=False,
                             parameters=[i / pontos for i in range(pontos + 1)])
    return make_face(curva)


def _curva(xs, ys):
    """Curva suave que passa pelos pontos sem criar barriga entre eles
    (interpolação cúbica monótona)."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        i = max(0, min(n - 2, bisect.bisect_right(xs, x) - 1))
        t = (x - xs[i]) / h[i]
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])
    return f


class Perfil:
    """Casca desenhada pela silhueta. Cada chave dá, numa altura z, onde a casca
    passa atrás e na frente (x) e dos dois lados (y), e quão quadrada é a seção:
    (z, x de trás, x da frente, y de um lado, y do outro[, n]). Entre as chaves
    as quatro linhas seguem curvas suaves, como numa vista de frente e numa de
    lado. `fecho` é a altura das pontas de baixo e de cima que fecham em cúpula.
    """

    def __init__(self, chaves, n=2.6, fecho=(0.0, 0.0), p=2.4):
        chaves = sorted(chaves)
        zs = [c[0] for c in chaves]
        self.z0, self.z1 = zs[0], zs[-1]
        colunas = zip(*[(c[1], c[2], c[3], c[4], c[5] if len(c) > 5 else n) for c in chaves])
        self._linhas = [_curva(zs, list(coluna)) for coluna in colunas]
        self.fecho, self.p = fecho, p

    def _fator(self, z):
        baixo, cima = self.fecho
        u = 0.0
        if cima and z > self.z1 - cima:
            u = (z - (self.z1 - cima)) / cima
        elif baixo and z < self.z0 + baixo:
            u = (self.z0 + baixo - z) / baixo
        return (1 - min(u, 1.0) ** self.p) ** (1 / self.p)

    def em(self, z):
        """(x do centro, y do centro, meia medida em x, meia medida em y, n)."""
        xt, xf, y0, y1, n = (linha(z) for linha in self._linhas)
        k = self._fator(z)
        return (xt + xf) / 2, (y0 + y1) / 2, k * (xf - xt) / 2, k * (y1 - y0) / 2, n

    def contem(self, x, y, z, folga=0.0):
        if not self.z0 <= z <= self.z1:
            return False
        cx, cy, ax, ay, n = self.em(z)
        ax, ay = ax - folga, ay - folga
        if ax <= 0 or ay <= 0:
            return False
        return (abs(x - cx) / ax) ** n + (abs(y - cy) / ay) ** n <= 1.0

    def alturas(self, passo):
        baixo, cima = self.fecho
        a, b = self.z0 + baixo, self.z1 - cima
        partes = max(1, round((b - a) / passo))
        zs = [a + (b - a) * i / partes for i in range(partes + 1)]
        graus = (12, 24, 36, 48, 59, 69, 78, 86)
        if baixo:
            zs = [a - baixo * math.sin(math.radians(g)) for g in reversed(graus)] + zs
        if cima:
            zs += [b + cima * math.sin(math.radians(g)) for g in graus]
        return zs

    def solido(self, passo=6.0, liso=True):
        faces = [secao(z, *self.em(z)) for z in self.alturas(passo)]
        return loft(faces, ruled=not liso)


def perfil_xz(y0, y1, desenho):
    """Sólido de perfil constante ao longo de Y, de y0 a y1. O desenho é feito
    no plano XZ (x para a frente, z para cima)."""
    return extrude(Plane.XZ.offset(-y0) * desenho, amount=-(y1 - y0))


def faixa_y(forma, y0, y1):
    """Parte da forma entre dois planos y = constante."""
    return forma & (Pos(0, (y0 + y1) / 2, 450) * Box(900, y1 - y0, 1100))


def setor(raio, ang0, ang1, passos=24):
    """Fatia de círculo no plano do desenho, de ang0 a ang1 graus."""
    pts = [(0, 0)]
    for i in range(passos + 1):
        a = math.radians(ang0 + (ang1 - ang0) * i / passos)
        pts.append((raio * math.cos(a), raio * math.sin(a)))
    return Polygon(*pts, align=None)


def recorte_junta(forma, z_eixo, raio, manter=None, y=(-400, 400)):
    """Abre espaço em volta de uma junta de eixo lateral (Y) na altura z_eixo:
    tira o cilindro de raio dado e, se `manter` for dado, deixa a casca só na
    fatia de ângulos (graus; 0 = para a frente, 90 = para cima). O resto é por
    onde passa a peça vizinha quando a junta dobra."""
    fora = Circle(raio)
    if manter is not None:
        fora += setor(700, manter[1], manter[0] + 360, passos=48)
    return forma - perfil_xz(*y, Pos(0, z_eixo) * fora)


# ---------------------------------------------------------------------- tronco
Z_PEITO = 722.0          # centro do arco da borda de baixo do peito
R_PEITO = 86.0
# alto do peito: 16 mm abaixo do queixo, para o pescoço aparecer. A cúpula é
# mais reta (p = 4) para ainda cobrir os atuadores da frente dos ombros
Z_ALTO_PEITO = 752.0


def perfil_cintura():
    """Faixa preta em volta da bateria, que fica de comprido (71 mm de
    largura, 106 da frente para trás). A seção é oval até onde os cantos da
    bateria deixam."""
    return [(584, -54, 70, -45, 45, 4.0), (652, -54, 70, -45, 45, 4.0)]


def perfil_peito():
    """Largo na altura dos ombros (os atuadores dos ombros ficam dentro),
    afinando em V para a cintura. Em cima ele fecha em cúpula, descendo do
    pescoço para os ombros."""
    base = [(z, xt - 1.5, xf + 1.5, y0 - 1.5, y1 + 1.5, n)
            for z, xt, xf, y0, y1, n in perfil_cintura()]
    base[0] = (Z_PEITO - R_PEITO,) + base[0][1:]
    return Perfil(base + [
        (670, -62, 75, -64, 64, 3.6),
        (684, -67, 77.5, -81, 81, 3.1),      # daqui para cima, os atuadores da frente dos ombros
        (690, -68, 78, -81.5, 81.5, 3.0),
        (706, -70, 79, -86, 86, 2.9),
        (Z_PEITO, -67, 75, -87, 87, 2.8),
        (Z_ALTO_PEITO, -65, 73, -87, 87, 2.8),
    ], fecho=(0, Z_ALTO_PEITO - Z_PEITO), p=4.0)


def peito():
    """A borda de baixo é um arco: desce no meio do peito e sobe dos lados,
    onde aparece a cintura preta. Em cima tem a gola rebaixada do pescoço."""
    s = perfil_peito().solido()
    embaixo = Pos(0, 0, Z_PEITO - 150) * Box(400, 400, 300)
    embaixo -= Pos(0, 0, Z_PEITO) * Cylinder(R_PEITO, 400).rotate(Axis.Y, 90)
    return s - embaixo - Pos(*P.GOLA_CENTRO) * Sphere(P.GOLA_RAIO)


def cintura():
    """Sobe um pouco por dentro do peito, para aparecer preta abaixo do arco
    da borda dele."""
    chaves = perfil_cintura()
    chaves[-1] = (660,) + chaves[-1][1:]
    return Perfil(chaves).solido()


def costas():
    """Costas do peito, abauladas por cima do mini PC. Com a bateria de
    comprido ele não cabe mais dentro do tronco e fica para trás, como uma
    mochila baixa. A seção é oval e larga, para ler como costas e não como
    uma caixa."""
    cx, cy, cz = P.MINI_PC
    x0, x1 = P.MINI_PC_X - cx - 7, P.MINI_PC_X + 7
    y = cy / 2 + 27
    z0, z1 = P.MINI_PC_Z - 18, P.MINI_PC_Z + cz + 14
    return Perfil([(z0, x0, x1, -y, y, 2.6), (z1, x0, x1, -y, y, 2.6)],
                  fecho=(22, 26), p=2.2).solido()


def pelve():
    """Bacia arredondada, com um lobo em volta de cada atuador lateral do
    quadril. Por baixo os lobos são redondos em volta do eixo, que é a forma
    que deixa a perna abrir e fechar. Devolve a parte branca e a parte preta:
    a divisão é uma linha em V, como a de uma sunga, e abaixo dela os lobos
    ficam pretos e se juntam às juntas do quadril."""
    z_lado, yq = P.Z_QUADRIL_LADO, P.Y_QUADRIL
    r = P.RAIO_LOBO_PELVE - 1.5          # 1,5 mm de folga para o atuador da frente do quadril
    x_tras, x_reto, x_frente = P.PELVE_X[0], 12.0, 44.0

    # lobo: sólido de revolução em volta do eixo lateral do quadril (X)
    canto = [(x_tras + 6 * (1 - math.cos(math.radians(a))), r - 6 + 6 * math.sin(math.radians(a)))
             for a in range(0, 91, 15)]
    cupula = [(x_reto + (x_frente - x_reto) * math.sin(math.radians(a)),
               r * math.cos(math.radians(a)) ** (2 / 2.4)) for a in (0, 10, 20, 30, 40, 50, 60, 70, 80)]
    cupula.append((x_frente, 0.0))
    bordas = [
        Line((x_tras, 0), canto[0]),
        Spline(*canto, tangents=[(0, 1), (1, 0)]),
        Line(canto[-1], cupula[0]),
        Spline(*cupula, tangents=[(1, 0), (0, -1)]),
        Line(cupula[-1], (x_tras, 0)),
    ]
    lobo = revolve(make_face(bordas), Axis.X)

    bacia = Perfil([
        (z_lado - 14, x_tras - 1, x_frente + 1, -(yq + r + 0.5), yq + r + 0.5, 3.0),
        (z_lado, x_tras - 1, x_frente + 1, -(yq + r + 0.5), yq + r + 0.5, 3.0),
        (z_lado + 18, -49, 49, -(yq + 45), yq + 45, 3.0),
        (z_lado + 32, -55, 57, -(yq + 39), yq + 39, 3.0),
        (z_lado + 50, -62, 66, -(yq + 24), yq + 24, 3.2),
    ], fecho=(14, 12), p=2.2).solido()       # em cima ela fecha por dentro da cintura
    # quilha no meio, entre os dois elos do quadril
    quilha = Pos(-6, 0, z_lado - 12) * scale(Sphere(14), by=(32 / 14, min(11.0, yq - 39.0) / 14, 1.0))
    s = bacia + quilha
    for lado in (1, -1):
        s += Pos(0, lado * yq, z_lado) * lobo

    def z_v(y):
        return z_lado - 26 + 40 * (abs(y) / 96) ** 1.6

    pts = [(-112, 380), (112, 380)] + [(y, z_v(y)) for y in range(112, -113, -4)]
    embaixo = extrude(Plane.YZ.offset(-120) * Polygon(*pts, align=None), amount=240)
    return s - embaixo, s & embaixo


def cabeca():
    """Capacete branco em forma de ovo, com visor preto oval na frente e um
    disco em cada lado."""
    centro = Pos(*centro_da_cabeca())
    casco = ovo()
    janela = Pos(12, 0, -9) * extrude(Plane.YZ * Ellipse(42, 53), amount=120)
    visor = casco & janela
    casco = casco - janela
    disco = Pos(-8, 0, -8) * Cylinder(15, 2 * P.CABECA_RY + 5).rotate(Axis.X, 90)
    return centro * casco, centro * visor, centro * disco


# ----------------------------------------------------------------------- perna
MEIA_FAIXA = 34.0        # meia largura da faixa de fora da coxa, na altura do joelho


def perfil_coxa():
    """Seção oval que afina do quadril para o joelho. Por dentro ela afina
    mais; por fora ela cobre a chapa que desce do quadril ao joelho."""
    yq = P.Y_QUADRIL
    return Perfil([
        (222, -37, 38, yq - 20, yq + 47, 3.8),      # cantos cheios: cobre a chapa da coxa
        (255, -38, 39, yq - 21, yq + 47, 3.8),
        (300, -39, 40, yq - 25, yq + 47, 3.4),
        (346, -43, 44, yq - 30, yq + 47, 2.8),
        (375, -46, 46, yq - 32, yq + 47, 2.5),
        (405, -47, 46, yq - 33, yq + 47, 2.5),
        (440, -45, 45, yq - 33, yq + 47, 2.5),
        (474, -42, 42, yq - 30, yq + 47, 2.5),
    ], fecho=(24, 30))


def perfil_canela():
    """Canela numa peça só, do joelho ao tornozelo. Do joelho até a panturrilha
    ela é cheia: ali dentro ficam o atuador do joelho e, deitado, o que inclina
    o pé para o lado. Abaixo desse atuador ela afina: vista de frente, em
    linha quase reta até o tornozelo; vista de lado, depressa, até os 39 mm
    que passam entre as duas orelhas do berço. Embaixo fecha em cúpula, logo
    acima do pino."""
    yq, zp, za = P.Y_QUADRIL, P.Z_TORNOZELO_LADO, P.Z_ATUADOR_TORNOZELO
    return Perfil([
        (zp - 7, -19.5, 19.5, yq - 18.5, yq + 18.5, 4.0),
        (zp + 5, -19.5, 19.5, yq - 20, yq + 20.5, 4.0),
        (zp + 17, -19.5, 19.5, yq - 23, yq + 24, 4.0),
        (za - 31, -34.5, 27.5, yq - 27, yq + 28.5, 4.2),
        (za - 16, -44.5, 33, yq - 31.5, yq + 34.5, 4.8),
        (za, -46, 34.5, yq - 33.5, yq + 36.5, 5.0),
        (za + 24, -45, 36, yq - 33.7, yq + 37.5, 4.2),
        (218, -44, 37.5, yq - 34, yq + 37.5, 3.4),
        (250, -41, 38, yq - 32, yq + 37, 3.0),
        (262, -40, 38, yq - 31, yq + 37, 3.0),
    ], fecho=(12, 0))


def passagem_da_biela():
    """Espaço que a manivela, a biela e o terminal de cima dela varrem quando o
    pé inclina 20° para cada lado, com pelo menos 1 mm de folga. É tirado da
    casca da canela: por dentro é um oco, e a biela sai dele por um rasgo
    atrás, do lado de fora. Devolve (oco da manivela, rasgo da biela)."""
    yq, zp, za, rb = P.Y_QUADRIL, P.Z_TORNOZELO_LADO, P.Z_ATUADOR_TORNOZELO, P.BRACO_BIELA
    x0 = -40.8                       # 1 mm atrás da rótula
    pontas = [(yq + rb * math.cos(math.radians(a)), za + rb * math.sin(math.radians(a)))
              for a in (-21, 0, 21)]
    arestas = [e for y, z in pontas for e in (Pos(y, z) * Circle(10.2)).edges()]
    manivela = make_hull(arestas + (Pos(yq, za) * Circle(19.3)).edges())
    y_min = min(y for y, _ in pontas)
    haste = Pos((y_min + yq + rb) / 2, (zp - 20 + za) / 2) * Rectangle(
        yq + rb - y_min + 8.4, za - zp + 20)
    return (extrude(Plane.YZ.offset(x0) * manivela, amount=-24.5 - x0),
            extrude(Plane.YZ.offset(x0) * haste, amount=-31.5 - x0))


def perfil_cabedal():
    """Parte de cima do sapato. É desenhada por seções verticais ao longo do
    pé: aqui o "z" do perfil é o x do pé e o "x" é a altura. Cada seção é a
    metade de cima de uma oval com o centro no chão, da largura do contorno
    do pé naquele ponto. O calcanhar e o bico fecham em meia-lua. Não há
    atuador na frente do pé, então o bico é uma cúpula baixa; o ponto mais
    alto é o peito do pé, logo à frente do tornozelo."""
    yp = P.Y_QUADRIL + P.PE_PARA_FORA
    (xc, rc), _, (xb, rb) = circulos_pe()
    alturas = [(xc - rc - 0.5, 28), (xc, 30), (16, 36), (45, 41), (xb, 37), (xb + rb + 0.5, 37)]
    chaves = []
    for x, h in alturas:
        a = meia_largura_pe(min(max(x, xc), xb)) + 0.5
        chaves.append((x, -h, h, yp - a, yp + a, 2.5))
    return Perfil(chaves, fecho=(rc + 0.5, rb + 0.5), p=2.0)


def sapato():
    """Sapato preto em forma de tamanco, em duas partes. A sola tem 14 mm e o
    contorno do pé, 3,5 mm maior de cada lado, com as bordas arredondadas. O
    cabedal é baixo, do calcanhar ao bico. O atuador da frente do tornozelo
    fica por cima dele, preso ao berço: o cabedal é aberto em volta do atuador
    e do disco do berço (gola de 32 mm de raio em volta do eixo), e por dentro
    tem o espaço que o plugue dele varre quando o pé sobe e desce."""
    yp = P.Y_QUADRIL + P.PE_PARA_FORA
    sola = extrude(contorno_pe(3.5), 14)
    try:
        cima = sola.edges().group_by(Axis.Z)[-1]
        baixo = sola.edges().group_by(Axis.Z)[0]
        sola = fillet(cima, 3.0)
        sola = fillet(sola.edges().group_by(Axis.Z)[0], 1.5)
    except Exception:       # o arredondamento é só acabamento
        pass
    cabedal = Rot(0, 90, 0) * perfil_cabedal().solido(passo=8.0)
    cabedal &= Pos(0, yp, 10 + 150) * Box(600, 400, 300)      # da sola para cima
    yq, zt = P.Y_QUADRIL, P.Z_TORNOZELO
    y0, y1 = yq + 24 - RS00.l_corpo - RS00.l_tampa - 1.5, yq + 24 + P.ESP + 0.5
    cabedal -= perfil_xz(y0, y1, Pos(0, zt) * Circle(32))
    y_pl = y0 + 1.5 + 6.5                 # meio do plugue, a 6,5 mm do fundo do atuador
    # o plugue tem 17 mm de largura: visto do pé, ele vai 54° para a frente
    # (pé 35° para baixo) e 64° para trás (pé 45° para cima)
    cabedal -= perfil_xz(y_pl - 5, y_pl + 5, Pos(0, zt) * setor(43, -154, -36, 32))
    return sola, cabedal


def perna():
    """Cascas da perna esquerda. O elo de cada uma é o da peça do esqueleto que
    ela acompanha (ver esqueleto.JUNTAS_PERNA)."""
    g = "perna_e"
    yq = P.Y_QUADRIL
    zq, zj, zt = P.Z_QUADRIL, P.Z_JOELHO, P.Z_TORNOZELO
    y_div = yq + 32.5                # daqui para fora ficam as chapas externas da coxa
    z_emenda = P.Z_GIRO_COXA - P.ESP - 0.5   # onde a coxa gira (atuador de giro)
    em_cima = Pos(0, 0, z_emenda + 0.5 + 300) * Box(600, 600, 600)
    em_baixo = Pos(0, 0, z_emenda - 0.5 - 300) * Box(600, 600, 600)
    p = []

    # quadril: uma almofada branca cobre, por trás, o elo que desce do atuador
    # lateral (dentro da pelve) ao atuador da frente. Ela abre e fecha com a
    # perna.
    x_elo = P.X_QUADRIL_LADO - 2 * P.ESP - P.FOLGA        # face de trás do elo
    z_lado = P.Z_QUADRIL_LADO
    z_meio = (zq - 10 + z_lado + 30) / 2
    s = perfil_xz(yq - 30, yq + 34, Pos(x_elo - 8, z_meio)
                  * Rectangle(16, z_lado + 30 - (zq - 10)))
    try:
        s = fillet(s.edges().filter_by(Axis.X), 30)
    except Exception:       # o arredondamento é só acabamento
        pass
    # abaulada para trás, como um glúteo: mais cheia no meio, fina nas bordas
    s &= Pos(x_elo, yq + 2, z_meio) * scale(Sphere(16), by=(1.0, 60 / 16, 110 / 16))
    p.append(Peca("Casca do quadril", s, "casca", g, elo=1))

    # luvas brancas em volta dos atuadores da frente do quadril e do joelho,
    # presas ao corpo de cada um. Ficam dentro do raio que as cascas da coxa e
    # da canela já deixam livre em volta da junta, então nada passa por elas.
    y0, y1 = yq + 24 - RS06.l_corpo + 0.5, yq + 24 - 0.5     # trecho do corpo de 84 mm
    r0, r1 = RS06.d_orelhas / 2 + 0.6, RS06.d_orelhas / 2 + 4.3
    # no quadril ela para antes do alto, onde o atuador passa a 2,5 mm da pelve
    s = perfil_xz(y0, y1, Pos(0, zq) * (setor(r1, -75, 55, 32) - Circle(r0)))
    p.append(Peca("Casca da junta do quadril", s, "casca", g, elo=1))
    s = perfil_xz(y0, y1, Pos(0, zj) * (setor(r1, -120, 120, 48) - Circle(r0)))
    p.append(Peca("Casca do joelho", s, "casca", g, elo=4))

    # coxa: a metade de cima é presa ao suporte do giro, a de baixo gira com a
    # coxa. As duas terminam em arco em volta das juntas pretas. Do lado de
    # dentro o arco é largo (o atuador inteiro); do lado de fora ela vai até o
    # disco da chapa. Atrás do joelho ela é cortada em diagonal, para a canela
    # caber quando o joelho dobra 120°.
    coxa = perfil_coxa().solido()
    s = recorte_junta(coxa & em_cima, zq, 49.5, (-134, -34), y=(-400, y_div))
    s = recorte_junta(s, zq, 31.5, y=(y_div, 400))
    p.append(Peca("Casca da coxa, em cima", s, "casca", g, elo=2))
    s = recorte_junta(coxa & em_baixo, zj, 50.5, (-5, 112), y=(-400, y_div))
    # por fora, a coxa fica numa faixa em volta da chapa dela, reta atrás, e a
    # canela dá passagem a essa faixa quando o joelho dobra. Na frente a casca
    # fica inteira: ali a faixa não passa pela canela
    faixa = Circle(44.5) + Pos((80 - MEIA_FAIXA + 1) / 2, 150) * Rectangle(80 + MEIA_FAIXA - 1, 300)
    s -= perfil_xz(y_div, 400, Pos(0, zj) * (Rectangle(700, 900) - faixa))
    s = recorte_junta(s, zj, 31.5, y=(y_div, 400))
    p.append(Peca("Casca da coxa, embaixo", s, "casca", g, elo=3))

    # canela: termina em arco embaixo do joelho. Do lado de fora, perto do
    # joelho, ela dá passagem à chapa da coxa, que fica por fora da chapa dela.
    # Embaixo ela afina até o pino do tornozelo.
    y_ch = yq + 32.4
    canela = perfil_canela().solido()
    s = recorte_junta(canela, zj, 50.5, (-124, 5), y=(-400, y_ch))
    varrido = Circle(45)
    for dobra in range(0, 121, 8):       # a faixa da coxa, vista da canela, joelho de 0 a 120°
        varrido += Rot(0, 0, dobra) * Pos(0, 200) * Rectangle(2 * MEIA_FAIXA, 400)
    s -= perfil_xz(y_ch, 400, Pos(0, zj) * (varrido + Pos(0, 100 - 46) * Rectangle(400, 200)))
    # atrás do joelho os dois cortes deixavam uma quina fina; ela fica reta,
    # na mesma altura do corte do lado de fora
    s -= Pos(-60, yq, zj - 46 + 50) * Box(80, 200, 100)
    oco, rasgo = passagem_da_biela()
    s -= oco + rasgo
    p.append(Peca("Casca da canela", s, "casca", g, elo=4))
    sola, cabedal = sapato()
    p.append(Peca("Sapato", cabedal, "borracha", g, elo=6))
    p.append(Peca("Sapato, sola", sola, "borracha", g, elo=6))
    return p


# ----------------------------------------------------------------------- braço
MEIO_BRACO = 31.8        # meia largura da casca do braço, do atuador de giro para baixo


def perfil_braco():
    """Seção oval do atuador de giro até o ombro, com uma calota em cima,
    redonda em volta do eixo que abre o braço. Na altura do ombro a seção é
    mais cheia nos cantos: com ela oval, os ocos do atuador lateral e do disco
    do suporte furavam a parede na frente e atrás."""
    ys, zs = P.Y_OMBRO, P.Z_OMBRO
    z_gb = int(zs - RS00.d_corpo / 2 - 16 - RS00.l_corpo - RS00.l_tampa)   # como no esqueleto
    return Perfil([
        (z_gb - 8.4, -50, 32.5, ys - MEIO_BRACO, ys + MEIO_BRACO, 3.0),
        (z_gb + 45, -50.5, 33, ys - MEIO_BRACO, ys + MEIO_BRACO, 3.0),
        (zs - 30, -51.5, 34.5, ys - 33.5, ys + 33.5, 3.3),
        (zs, -52, 35, ys - 34, ys + 34, 3.6),
        (zs + 38, -52, 35, ys - 34, ys + 34, 3.6),
    ], fecho=(0, 38), p=2.2)


def perfil_gola_braco():
    """Continuação do braço abaixo do atuador de giro, até o cotovelo. Gira
    com o garfo do cotovelo. Atrás ela afina na direção do cotovelo."""
    ys, zs, zc = P.Y_OMBRO, P.Z_OMBRO, P.Z_COTOVELO
    z_gb = int(zs - RS00.d_corpo / 2 - 16 - RS00.l_corpo - RS00.l_tampa)
    return Perfil([
        (zc - 34, -35, 30, ys - 33, ys + MEIO_BRACO, 2.8),
        (zc, -40, 32, ys - 33, ys + MEIO_BRACO, 2.8),
        (zc + 35, -47, 32.5, ys - 33, ys + MEIO_BRACO, 3.0),
        (z_gb - 9.4, -50, 32.5, ys - MEIO_BRACO, ys + MEIO_BRACO, 3.0),
    ])


def perfil_antebraco():
    """Começa logo abaixo da junta do cotovelo, na largura dela, e afina até o
    punho. Por dentro ele desce reto, na linha do braço; por fora ele abre
    aos poucos para cobrir a chapa que desce do eixo do cotovelo."""
    ys, zc, zp = P.Y_OMBRO, P.Z_COTOVELO, P.Z_PUNHO
    y_fora = ys + (RS00.l_corpo + RS00.l_tampa) / 2 - DESVIO_COTOVELO + 2 * P.ESP + P.FOLGA + 0.5
    return Perfil([
        (zp + 9, -36, 31, ys - 20, ys + 20.5, 3.8),
        (zp + 22, -38, 32, ys - 21, ys + 23, 3.8),          # cantos cheios: cobre o servo do punho
        (zp + 40, -38, 33, ys - 22.5, ys + 26, 4.0),
        (zc - 95, -37.5, 33, ys - 22.5, ys + 30, 3.9),
        (zc - 78, -36.5, 33, ys - 22.5, ys + 34.5, 3.8),
        (zc - 60, -35, 33, ys - 22.5, y_fora + 2.5, 3.6),
        (zc - 33, -33, 32, ys - 22.5, y_fora + 3.5, 3.4),   # 2,5 mm abaixo do disco do garfo do cotovelo
    ], fecho=(4, 3))


def braco():
    """Cascas do braço esquerdo, com o braço pendurado reto (zero das juntas)."""
    g = "braco_e"
    ys, zs, zc = P.Y_OMBRO, P.Z_OMBRO, P.Z_COTOVELO
    raio = RS00.d_corpo / 2
    comp = RS00.l_corpo + RS00.l_tampa
    p = []
    # braço: uma casca só, do atuador de giro até o alto do ombro. No meio da
    # calota ela tem um rasgo do lado do tronco, por onde entra o suporte do
    # ombro e por onde ele passa quando o braço sobe de lado; na frente e
    # atrás do suporte a calota é inteira.
    s = perfil_braco().solido()
    atras = Plane.YZ.offset(-35) * Pos(ys, zs)
    vao = setor(700, 30, 212, 48)        # o braço abre até 110°
    s -= extrude(atras * vao, amount=37)
    s -= extrude(atras * (vao - Circle(raio + 0.4)), amount=61)
    # oco onde fica o atuador lateral do ombro, que não gira com o braço
    s -= extrude(Plane.YZ.offset(-comp / 2 - 1) * Pos(ys, zs) * Circle(raio + 0.4), amount=comp + 2)
    # e o disco do suporte do ombro, atrás dele
    s -= extrude(Plane.YZ.offset(-comp / 2 - P.ESP - 1) * Pos(ys, zs) * Circle(raio + 2.7),
                 amount=P.ESP + 2)
    # embaixo do ombro, um rasgo para o plugue do atuador lateral, que não gira
    # com o braço
    x_plugue = -comp / 2 + comp - 6.5
    rasgo = setor(raio + 16.5, 200, 292) - Circle(raio + 0.4)
    s -= extrude(Plane.YZ.offset(x_plugue - 6) * Pos(ys, zs) * rasgo, amount=12)
    p.append(Peca("Casca do braço", s, "casca", g, elo=2))
    # gola: continua o braço para baixo do atuador de giro e gira com o garfo
    # do cotovelo. Na frente ela para 36,5 mm acima do eixo: o antebraço chega
    # a 35 mm com o cotovelo dobrado 120°. Atrás, onde o antebraço
    # nunca passa, ela desce em volta da junta preta como uma cotoveleira, até
    # a chapa do garfo. Em volta do eixo fica o arco por onde se vê a junta.
    y_garfo = ys + comp / 2 - DESVIO_COTOVELO + P.ESP + 0.3
    s = perfil_gola_braco().solido()
    s &= (perfil_xz(-400, 400, Pos(0, zc + 36.5 + 200) * Rectangle(400, 400))
          + perfil_xz(-400, y_garfo, Pos(0, zc) * setor(300, 87, 210, 48)))
    s -= perfil_xz(-400, 400, Pos(0, zc) * Circle(raio + 2.5))
    p.append(Peca("Casca do braço, gola", s, "casca", g, elo=3))
    # antebraço
    s = perfil_antebraco().solido()
    # entalhe na frente, perto do cotovelo: com o cotovelo dobrado 120°, é ali
    # que o antebraço encontra o fundo do braço (o garfo do cotovelo, 37 mm
    # acima do eixo, e a casca do braço, que vai até 37 mm à frente dele)
    fundo_do_braco = Pos((37 - 300) / 2, (35 + 400) / 2) * Rectangle(337, 365)
    # na largura toda: com o braço girado 90°, o lado de fora do antebraço
    # também passa embaixo do braço
    s -= perfil_xz(-400, 400, Pos(0, zc) * Rot(0, 0, -120) * fundo_do_braco)
    # rasgo por onde passa a chapa do garfo do cotovelo, entre o corpo e a
    # chapa do antebraço, com o cotovelo de 0 a 120°
    garfo = Circle(raio + 4.0) + Pos(0, 23) * Rectangle(44, 48)
    varrido = garfo + Pos(-25, 0) * Rectangle(30, 2 * (raio + 4.0))    # atrás, o rasgo sai reto
    for dobra in range(6, 121, 6):
        varrido += Rot(0, 0, -dobra) * garfo
    y_cot = ys + comp / 2 - DESVIO_COTOVELO
    s -= perfil_xz(y_cot - 0.8, y_cot + P.ESP + 0.8, Pos(0, zc) * varrido)
    y_tampa = y_cot + 2 * P.ESP + P.FOLGA + 0.5
    p.append(Peca("Casca do antebraço", s, "casca", g, elo=4))
    # o cotovelo fica preto, como na referência, com um disco abaulado por fora
    disco = perfil_xz(y_tampa, y_tampa + 5, Pos(0, zc) * Circle(28))
    disco &= Pos(0, y_tampa + 5 - 80, zc) * Sphere(80)
    p.append(Peca("Tampa do cotovelo", disco, "estrutura", g, elo=4))
    return p


# -------------------------------------------------------------------- montagem
def montar_previa():
    """Esqueleto com a carenagem por cima, com as juntas em zero. Para o robô
    em pé, com os braços em repouso, use esqueleto.posar() no resultado."""
    pecas = []
    for q in montar():
        base = q.nome.split(" (")[0]
        if base in SUBSTITUIDAS:
            continue
        if base in ESCURAS or q.cor == "flange":
            q = replace(q, cor="estrutura")
        pecas.append(q)

    g = "tronco"
    casco, visor, disco = cabeca()
    branca, preta = pelve()
    pecas += [
        Peca("Casca do peito", peito(), "casca", g),
        Peca("Cintura", cintura(), "estrutura", g),
        Peca("Casca das costas", costas(), "casca", g),
        Peca("Casca da pelve", branca, "casca", g),
        Peca("Juntas da pelve", preta, "estrutura", g),
        Peca("Casca da cabeça", casco, "casca", g),
        Peca("Visor", visor, "visor", g),
        Peca("Discos da cabeça", disco, "estrutura", g),
    ]
    for lado in (perna(), braco()):
        pecas += lado + espelhar(lado)
    return pecas
