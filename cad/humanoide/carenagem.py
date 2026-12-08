"""Prévia de forma da carenagem, por cima do esqueleto de layout.

Serve para ver a proporção e o visual do robô com as cascas, antes de comprar
qualquer coisa. Cada casca é um volume fechado que envolve as chapas e os
atuadores daquele trecho; ainda não tem espessura, encaixes, divisão para
impressão nem passagem de cabo, e não entra no teste de colisão.

Linguagem de forma, tirada da imagem de referência: cascas brancas lisas no
peito, na pelve, nas coxas, nas canelas, nos braços e na cabeça; juntas,
cintura, pescoço, mãos e pés pretos.
"""
import math
from dataclasses import replace

from build123d import (Axis, Box, Circle, Cylinder, Ellipse, Plane, Polygon, Pos,
                       Rectangle, Sphere, Spline, extrude, fillet, loft, make_face, scale)

from .atuadores import RS00

from . import parametros as P
from .atuadores import BAIXO
from .esqueleto import Peca, centro_da_cabeca, colocar, espelhar, montar, ovo

# peças do esqueleto que a carenagem substitui ou escurece
SUBSTITUIDAS = ("Tronco", "Pelve", "Cabeça", "Visor")
ESCURAS = ("Pé", "Palma")


LISO = True     # superfície curva entre as seções, em vez de faixas retas


# ------------------------------------------------------------------ utilitários
def secao(z, cx, cy, ax, ay, n, pontos=56):
    """Superelipse horizontal: n = 2 é uma elipse, n maior deixa mais quadrada."""
    pts = []
    for i in range(pontos):
        t = 2 * math.pi * i / pontos
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + ax * math.copysign(abs(c) ** (2 / n), c),
                    cy + ay * math.copysign(abs(s) ** (2 / n), s), z))
    return make_face(Spline(*pts, periodic=True))


def tubo(perfil, n=3.2, passo=4.0, chanfro=4.0, liso=None):
    """Casca por seções horizontais. perfil: lista de (z, x do centro, y do
    centro, meia medida em x, meia medida em y), de baixo para cima. Entre uma
    linha e a seguinte a forma muda suavemente; as pontas são chanfradas."""
    perfil = sorted(perfil)
    linhas = []
    for a, b in zip(perfil, perfil[1:]):
        partes = max(1, round((b[0] - a[0]) / passo))
        for i in range(partes):
            t = i / partes
            k = t * t * (3 - 2 * t)                      # transição suave
            linhas.append([a[0] + (b[0] - a[0]) * t] + [a[j] + (b[j] - a[j]) * k
                                                        for j in range(1, 5)])
    linhas.append(list(perfil[-1]))
    if chanfro:
        z, cx, cy, ax, ay = linhas[0]
        linhas.insert(0, [z - chanfro, cx, cy, ax - chanfro, ay - chanfro])
        z, cx, cy, ax, ay = linhas[-1]
        linhas.append([z + chanfro, cx, cy, ax - chanfro, ay - chanfro])
    liso = LISO if liso is None else liso
    faces = [secao(*linha, n) for linha in linhas]
    if not chanfro or len(faces) < 5:
        return loft(faces, ruled=not liso)
    # corpo liso entre as seções; os chanfros das pontas ficam retos
    return (loft(faces[:2], ruled=True) + loft(faces[1:-1], ruled=not liso)
            + loft(faces[-2:], ruled=True))


def perfil_xz(y0, y1, desenho):
    """Sólido de perfil constante ao longo de Y, de y0 a y1. O desenho é feito
    no plano XZ (x para a frente, z para cima)."""
    return extrude(Plane.XZ.offset(-y0) * desenho, amount=-(y1 - y0))


def setor(raio, ang0, ang1, passos=24):
    """Fatia de círculo no plano do desenho, de ang0 a ang1 graus."""
    pts = [(0, 0)]
    for i in range(passos + 1):
        a = math.radians(ang0 + (ang1 - ang0) * i / passos)
        pts.append((raio * math.cos(a), raio * math.sin(a)))
    return Polygon(*pts, align=None)


def recorte_junta(forma, z_eixo, raio, manter):
    """Abre espaço em volta de uma junta de eixo lateral (Y) na altura z_eixo:
    tira o cilindro de raio dado e deixa a casca só na fatia de ângulos
    `manter` (graus; 0 = para a frente, 90 = para cima). O resto é por onde
    passa a peça vizinha quando a junta dobra."""
    a0, a1 = manter
    fora = setor(700, a1, a0 + 360, passos=48) + Circle(raio)
    return forma - perfil_xz(-400, 400, Pos(0, z_eixo) * fora)


# ---------------------------------------------------------------------- tronco
def peito():
    """Largo na altura dos ombros (os atuadores dos ombros ficam dentro),
    afinando para a cintura, onde só passam a bateria e o mini PC. Em cima ele
    fecha em curva, descendo do pescoço para os ombros, e tem uma gola
    rebaixada de onde sai o pescoço."""
    linhas = [
        (652, 1, 0, 72, 67),
        (682, 3, 0, 68, 86),
        (702, 4, 0, 66, 87),
        (P.Z_OMBRO + 7, 4, 0, 64, 87),
    ]
    z0, alto = P.Z_OMBRO + 7, 30.0
    z = z0 + 3.0
    while z <= z0 + 0.96 * alto:
        h = (z - z0) / alto
        linhas.append((z, 4, 0, 64 * (1 - h ** 2.4) ** (1 / 2.4), 87 * (1 - h ** 4.0) ** (1 / 4.0)))
        z += 3.0
    s = tubo(linhas, n=3.4, chanfro=2.5)
    return s - Pos(*P.GOLA_CENTRO) * Sphere(P.GOLA_RAIO)


def cintura():
    """Faixa preta em volta da bateria (106 mm de largura) e do mini PC."""
    return tubo([(586, 0.5, 0, 69, 63), (656, 0.5, 0, 69, 63)], n=4.5, chanfro=0)


def pelve():
    """Um lobo redondo em volta de cada atuador lateral do quadril, que é a
    forma que deixa a perna abrir e fechar, e uma ponte entre os dois."""
    z_lado, yq = P.Z_QUADRIL_LADO, P.Y_QUADRIL
    r = P.RAIO_LOBO_PELVE + 2
    x0, x1 = P.PELVE_X[0] - 4, 40.0
    lobo = Cylinder(r, x1 - x0, align=BAIXO)
    lobo = fillet(lobo.edges().group_by(Axis.Z)[-1], 18)
    lobo = fillet(lobo.edges().group_by(Axis.Z)[0], 5)
    z0 = z_lado - 8
    ponte = Pos((x0 + x1) / 2, 0, (z0 + z_lado + r) / 2) * Box(x1 - x0, 2 * yq, z_lado + r - z0)
    ponte = fillet(ponte.edges().filter_by(Axis.Y).group_by(Axis.X)[-1].sort_by(Axis.Z)[-1], 18)
    ponte = fillet(ponte.edges().filter_by(Axis.Y).group_by(Axis.X)[0].sort_by(Axis.Z)[-1], 5)
    meio = Pos(-5, 0, z_lado - 21) * Box(70, 2 * min(24.0, yq - 38.0), 36)
    meio = fillet(meio.edges(), 8)
    s = ponte + meio
    for lado in (1, -1):
        s += colocar(lobo, (x0, lado * yq, z_lado), (1, 0, 0))
    return s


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
def perna():
    """Cascas da perna esquerda. O elo de cada uma é o da peça do esqueleto que
    ela acompanha (ver esqueleto.JUNTAS_PERNA)."""
    g = "perna_e"
    yq = P.Y_QUADRIL
    zq, zj, zt = P.Z_QUADRIL, P.Z_JOELHO, P.Z_TORNOZELO
    y_fora = (yq + 40.0, yq + 47.5)  # painel lateral, por fora das chapas da coxa
    z_emenda = P.Z_GIRO_COXA - P.ESP - 0.5   # onde a coxa gira (atuador de giro)
    yc, ay = yq + 6.5, 41.0          # centro e meia largura da coxa
    p = []

    # painel lateral da coxa: do eixo do quadril ao eixo do joelho
    painel = perfil_xz(*y_fora, Pos(0, zq) * Circle(47) + Pos(0, zj) * Circle(45)
                       + Pos(0, (zq + zj) / 2) * Rectangle(72, zq - zj))
    em_cima = Pos(0, 0, z_emenda + 1 + 200) * Box(400, 400, 400)
    em_baixo = Pos(0, 0, z_emenda - 1 - 200) * Box(400, 400, 400)

    # coxa: metade de cima presa ao suporte do giro, metade de baixo gira com a
    # coxa e desce pela frente do joelho. Atrás do joelho ela é cortada em
    # diagonal, para a canela caber quando o joelho dobra 120°.
    s = tubo([(z_emenda + 1, 0, yc, 50, ay), (402, 0, yc, 50, ay)])
    p.append(Peca("Casca da coxa, em cima", s + (painel & em_cima), "casca", g, elo=2))
    s = tubo([(212, 9, yc, 50, ay), (zj, 9, yc, 50, ay), (305, 4, yc, 48, ay),
              (z_emenda - 1, 0, yc, 50, ay)])
    s = recorte_junta(s, zj, 51, (-46, 114))
    p.append(Peca("Casca da coxa, embaixo", s + (painel & em_baixo), "casca", g, elo=3))

    # canela: em ponta para o joelho e recuada perto do tornozelo, para o pé
    # poder subir
    s = tubo([(98, -17, yq + 2, 19, 31), (118, -15, yq + 1, 24, 32), (160, -5, yq + 1, 34, 35),
              (215, -2, yq, 39, 36), (zj, -2, yq, 39, 36)], liso=False)   # lisa, ela enruga
    s = recorte_junta(s, zj, 51, (-126, -48))
    p.append(Peca("Casca da canela", s, "casca", g, elo=4))

    # sapato preto: sola, um bico redondo sobre o atuador deitado no pé (e sobre
    # o plugue dele, que aponta para cima perto da ponta) e um contraforte no
    # calcanhar. No meio ele é aberto: ali ficam o atuador
    # da frente do tornozelo e o suporte, que se mexem quando o pé inclina.
    x0, x1 = -P.PE_CALCANHAR - 2, P.PE_COMPRIMENTO - P.PE_CALCANHAR + 6
    meio, meia = (x0 + x1) / 2, (x1 - x0) / 2
    largura = P.PE_LARGURA / 2 + 3
    yp = yq + P.PE_PARA_FORA         # o pé fica um pouco para fora da linha da perna
    sola = tubo([(3, meio, yp, meia, largura), (10, meio, yp, meia, largura)], n=4.0, chanfro=3)
    z_lado = P.Z_TORNOZELO_LADO
    r = RS00.d_corpo / 2 + 6.5
    xb, topo = 42.0, z_lado + r + 10.0
    # cúpula: cada fatia horizontal é mais curta e mais estreita que a de baixo
    alto, longo = topo - 8, x1 - xb
    fatias, z = [], 8.0
    while z <= 8 + 0.97 * alto:
        h = (z - 8) / alto
        fatias.append((z, xb, yp, longo * (1 - h ** 6.0) ** (1 / 6.0),
                       largura * (1 - h ** 3.0) ** (1 / 3.0)))
        z += 3.0
    bico = tubo(fatias, n=3.0, chanfro=2.0)
    bico &= Pos(xb + 100, yp, 50) * Box(200, 200, 120)      # reto atrás, junto ao tornozelo
    calcanhar = tubo([(12, meio, yp, meia, largura), (40, meio + 2, yp, meia - 2, largura - 4)],
                     n=4.0, chanfro=3)
    calcanhar &= Pos(x0 + 5, yp, 30) * Box(30, 200, 60)
    p.append(Peca("Sapato", sola + bico + calcanhar, "borracha", g, elo=6))
    return p


# ----------------------------------------------------------------------- braço
def braco():
    """Cascas do braço esquerdo, com o braço pendurado reto (zero das juntas)."""
    g = "braco_e"
    ys, zs, zc = P.Y_OMBRO, P.Z_OMBRO, P.Z_COTOVELO
    raio = RS00.d_corpo / 2
    comp = RS00.l_corpo + RS00.l_tampa
    p = []
    # braço: uma casca só, do atuador de giro até o alto do ombro. Em cima ela
    # é redonda em volta do eixo que abre o braço e fica aberta do lado do
    # tronco, por onde entra o suporte do ombro e por onde ele passa quando o
    # braço sobe de lado.
    r = raio + 4.5
    x0, x1 = -comp / 2 - 26, r           # da chapa de trás à frente do atuador de giro
    cx, ax = (x0 + x1) / 2, (x1 - x0) / 2
    z_gb = int(zs - raio - 16 - comp)    # face do atuador de giro, como no esqueleto
    linhas = [(z_gb - 4, cx, ys, ax, r), (zs, cx, ys, ax, r)]
    for dz in range(3, int(r) - 1, 3):
        linhas.append((zs + dz, cx, ys, ax - 0.15 * dz, math.sqrt(r * r - dz * dz)))
    s = tubo(linhas, n=2.6)
    atras = Plane.YZ.offset(-60) * Pos(ys, zs)
    vao = setor(700, 48, 212, 48)
    s -= extrude(atras * vao, amount=62)
    s -= extrude(atras * (vao - Circle(raio + 0.4)), amount=100)
    # embaixo do ombro, um rasgo para o plugue do atuador lateral, que não gira
    # com o braço
    x_plugue = -comp / 2 + comp - 6.5
    rasgo = setor(raio + 14.5, 200, 286) - Circle(raio + 0.4)
    s -= extrude(Plane.YZ.offset(x_plugue - 6) * Pos(ys, zs) * rasgo, amount=12)
    p.append(Peca("Casca do braço", s, "casca", g, elo=2))
    # antebraço, com um painel que sobe por fora até o eixo do cotovelo
    s = tubo([(zc - 131, 0, ys + 6, 29, 24), (zc - 111, 0, ys + 12, 31, 33),
              (zc - 47, 0, ys + 12, 32, 33)])
    y_painel = ys + comp / 2 + 2 * P.ESP + P.FOLGA + 0.5
    s += perfil_xz(y_painel, y_painel + 5, Pos(0, zc) * Circle(26)
                   + Pos(0, zc - 42.5) * Rectangle(44, 85))
    p.append(Peca("Casca do antebraço", s, "casca", g, elo=4))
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
    pecas += [
        Peca("Casca do peito", peito(), "casca", g),
        Peca("Cintura", cintura(), "estrutura", g),
        Peca("Casca da pelve", pelve(), "casca", g),
        Peca("Casca da cabeça", casco, "casca", g),
        Peca("Visor", visor, "visor", g),
        Peca("Discos da cabeça", disco, "estrutura", g),
    ]
    for lado in (perna(), braco()):
        pecas += lado + espelhar(lado)
    return pecas
