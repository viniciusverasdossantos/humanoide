"""Cascas desenhadas pela silhueta.

Fica separado de carenagem.py porque o esqueleto também precisa da forma da
canela: da panturrilha para baixo a casca dela é a própria estrutura, e a
antepara que segura o atuador lateral do tornozelo tem o contorno de dentro
dessa casca.
"""
import bisect
import math

from build123d import Edge, Vector, extrude, loft, make_face

from . import parametros as P
from .atuadores import RS00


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

    def miolo(self, parede, z0, z1, passo=6.0):
        """O que fica por dentro de uma parede da espessura dada, entre duas
        alturas: é a casca encolhida `parede` para dentro em cada seção."""
        partes = max(1, round((z1 - z0) / passo))
        faces = []
        for i in range(partes + 1):
            z = z0 + (z1 - z0) * i / partes
            cx, cy, ax, ay, n = self.em(z)
            faces.append(secao(z, cx, cy, ax - parede, ay - parede, n))
        return loft(faces)


def perfil_canela():
    """Canela numa peça só, do joelho ao tornozelo. Do joelho até a panturrilha
    ela é cheia: ali dentro ficam o atuador do joelho e, deitado, o que inclina
    o pé para o lado. Abaixo desse atuador ela afina: vista de frente, em
    linha quase reta até o tornozelo; vista de lado, depressa, até os 39 mm
    que passam entre as duas orelhas do berço. Embaixo fecha em cúpula, logo
    acima do pino. Da panturrilha para baixo ela é estrutura: em volta do
    atuador deitado sobra parede de pelo menos P.PAREDE_CANELA."""
    yq, zp, za = P.Y_QUADRIL, P.Z_TORNOZELO_LADO, P.Z_ATUADOR_TORNOZELO
    return Perfil([
        (zp - 7, -19.5, 19.5, yq - 18.5, yq + 18.5, 4.0),
        (zp + 5, -19.5, 19.5, yq - 20, yq + 20.5, 4.0),
        (zp + 17, -19.5, 19.5, yq - 23, yq + 24, 4.0),
        (za - 31, -34.5, 28.5, yq - 27, yq + 28.5, 4.2),
        (za - 16, -46, 34, yq - 31.5, yq + 34.5, 5.2),
        (za, -48, 35, yq - 33.5, yq + 36.5, 5.6),
        (za + 24, -46.5, 36, yq - 33.7, yq + 37.5, 4.2),
        (218, -44, 37.5, yq - 34, yq + 37.5, 3.4),
        (250, -41, 38, yq - 32, yq + 37, 3.0),
        (262, -40, 38, yq - 31, yq + 37, 3.0),
    ], fecho=(12, 0))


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


def chaves_cintura():
    """Faixa preta em volta da bateria, que fica de comprido (71 mm de
    largura, 106 da frente para trás). A seção é oval até onde os cantos da
    bateria deixam: com n = 5 sobram perto de 3 mm de parede em cada canto da
    caixa da bateria (com n = 4 a caixa furava a faixa nos quatro cantos)."""
    return [(584, -54, 70, -45, 45, 5.0), (652, -54, 70, -45, 45, 5.0)]


def faixa_cintura(z0, z1):
    """Sólido com a seção da faixa preta da cintura, de z0 a z1. A seção é a
    mesma em toda a altura. Acima de 660 ele fica por dentro do peito."""
    _, xt, xf, y0, y1, n = chaves_cintura()[0]
    face = secao(z0, (xt + xf) / 2, (y0 + y1) / 2, (xf - xt) / 2, (y1 - y0) / 2, n)
    return extrude(face, amount=z1 - z0, dir=(0, 0, 1))


Z_PEITO = 722.0          # centro do arco da borda de baixo do peito
R_PEITO = 86.0
# alto do peito: 16 mm abaixo do queixo, para o pescoço aparecer. A cúpula é
# mais reta (p = 4) para ainda cobrir os atuadores da frente dos ombros
Z_ALTO_PEITO = 752.0


def perfil_peito():
    """Largo na altura dos ombros (os atuadores dos ombros ficam dentro),
    afinando em V para a cintura. Em cima ele fecha em cúpula, descendo do
    pescoço para os ombros."""
    base = [(z, xt - 1.5, xf + 1.5, y0 - 1.5, y1 + 1.5, n)
            for z, xt, xf, y0, y1, n in chaves_cintura()]
    base[0] = (Z_PEITO - R_PEITO,) + base[0][1:]
    return Perfil(base + [
        (670, -62, 75, -64, 64, 3.6),
        (684, -67, 77.5, -81, 81, 3.1),      # daqui para cima, os atuadores da frente dos ombros
        (690, -68, 78, -81.5, 81.5, 3.0),
        (706, -70, 79, -86, 86, 2.9),
        (Z_PEITO, -67, 75, -87, 87, 2.8),
        (Z_ALTO_PEITO, -65, 73, -87, 87, 2.8),
    ], fecho=(0, Z_ALTO_PEITO - Z_PEITO), p=4.0)


def perfil_bacia():
    """Bacia branca da pelve: larga na altura dos atuadores laterais do
    quadril, fechando para a cintura. Em cima ela fecha por dentro da cintura."""
    z_lado, yq = P.Z_QUADRIL_LADO, P.Y_QUADRIL
    r = P.RAIO_LOBO_PELVE - 1.5
    x_tras, x_frente = P.PELVE_X[0], 44.0
    return Perfil([
        (z_lado - 14, x_tras - 1, x_frente + 1, -(yq + r + 0.5), yq + r + 0.5, 3.0),
        (z_lado, x_tras - 1, x_frente + 1, -(yq + r + 0.5), yq + r + 0.5, 3.0),
        (z_lado + 18, -49, 49, -(yq + 45), yq + 45, 3.0),
        (z_lado + 32, -55, 57, -(yq + 39), yq + 39, 3.0),
        (z_lado + 50, -62, 66, -(yq + 24), yq + 24, 3.2),
    ], fecho=(14, 12), p=2.2)


# ------------------------------------------------------------------------ braço
MEIO_BRACO = 31.8        # meia largura da casca do braço, do atuador de giro para baixo


def z_giro_braco():
    """Face de fixação do atuador de giro do braço (saída para baixo). Os
    16 mm acima dele são para o plugue do atuador lateral do ombro."""
    return int(P.Z_OMBRO - RS00.d_corpo / 2 - 16 - RS00.l_corpo - RS00.l_tampa)


def perfil_braco():
    """Seção oval do atuador de giro até o ombro, com uma calota em cima,
    redonda em volta do eixo que abre o braço. Na altura do ombro a seção é
    mais cheia nos cantos: com ela oval, os ocos do atuador lateral e do disco
    do suporte furavam a parede na frente e atrás."""
    ys, zs = P.Y_OMBRO, P.Z_OMBRO
    z_gb = z_giro_braco()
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
    ys, zc = P.Y_OMBRO, P.Z_COTOVELO
    z_gb = z_giro_braco()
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
    y_fora = (ys + (RS00.l_corpo + RS00.l_tampa) / 2 - P.DESVIO_COTOVELO + 2 * P.ESP + P.FOLGA
              + 0.5)
    return Perfil([
        (zp + 9, -36, 31, ys - 20, ys + 20.5, 3.8),
        (zp + 22, -38, 32, ys - 21, ys + 23, 3.8),          # cantos cheios: cobre o servo do punho
        (zp + 40, -38, 33, ys - 22.5, ys + 26, 4.0),
        (zc - 95, -37.5, 33, ys - 22.5, ys + 30, 3.9),
        (zc - 78, -36.5, 33, ys - 22.5, ys + 34.5, 3.8),
        (zc - 60, -35, 33, ys - 22.5, y_fora + 2.5, 3.6),
        (zc - 33, -33, 32, ys - 22.5, y_fora + 3.5, 3.4),   # 2,5 mm abaixo do disco do garfo do cotovelo
    ], fecho=(4, 3))
