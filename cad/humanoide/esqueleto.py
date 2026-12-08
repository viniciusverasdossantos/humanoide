"""Esqueleto de layout do robô inteiro, em pé, na pose neutra.

Serve para conferir se os 26 atuadores cabem, onde fica cada eixo, quanto o
robô mede e onde cai o centro de massa. As chapas que ligam os atuadores são
simplificadas: têm a espessura e a posição certas, mas ainda não têm furação
de parafuso, nervuras nem passagem de cabo. O tronco, a pelve e a cabeça são
só volumes. O desenho de cada peça para imprimir vem nas etapas seguintes.

Montagem de cada junta: a carcaça do atuador é parafusada (M3) em uma chapa
da peça de um lado; o flange de saída passa por um furo dessa chapa e é
parafusado (M4) na peça do outro lado.

Quadril (versão 2): a ordem das juntas, da pelve para a perna, é
lado -> frente -> giro. O atuador lateral fica deitado dentro da pelve, o da
frente fica no eixo do quadril e o de giro fica dentro da coxa.
"""
from dataclasses import dataclass, replace

from build123d import (Axis, Box, CenterOf, Cylinder, Plane, Polygon, Pos,
                       Sphere, Vector, extrude, fillet, mirror, scale)

from . import parametros as P
from .atuadores import (BAIXO, RS00, RS06, STS3215, envelope, modelo, modelo_servo,
                        zona_plugue)

ESP = P.ESP
FOLGA = P.FOLGA


@dataclass
class Peca:
    nome: str
    forma: object
    cor: str                  # chave de render.CORES
    grupo: str                # perna_e, perna_d, braco_e, braco_d, tronco
    massa: float = 0.0        # kg (preenchida direto ou por distribuir_massas)
    chave_massa: str = ""     # entrada de dim.MASSA repartida entre as peças
    envelope: object = None   # sólido simples para o teste de interferência
    impressa: bool = False    # chapa de estrutura com volume realista
    elo: int = 0              # juntas entre a peça e o tronco (JUNTAS_PERNA, JUNTAS_BRACO)
    posada: bool = False      # já passou por posar(): não pode ser posada de novo


# ------------------------------------------------------------------ utilitários
def plano(origem, eixo, ref=None):
    z = Vector(*eixo).normalized()
    if ref is None:
        ref = (0, 0, 1) if abs(z.Z) < 0.9 else (1, 0, 0)
    ref = Vector(*ref)
    x = (ref - z * ref.dot(z)).normalized()
    return Plane(origin=Vector(*origem), x_dir=x, z_dir=z)


def colocar(forma, origem, eixo, ref=None):
    """Leva um sólido feito em torno de +Z para a origem e o eixo dados."""
    return plano(origem, eixo, ref).location * forma


def disco(origem, eixo, d, esp=ESP):
    """Disco que começa em `origem` e cresce no sentido de `eixo`."""
    return colocar(Cylinder(d / 2, esp, align=BAIXO), origem, eixo)


def furo(origem, eixo, d, comprimento=60.0):
    return colocar(Cylinder(d / 2, comprimento), origem, eixo)


def caixa(x, y, z, raio=0.0, so_vertical=True):
    s = (Pos((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)
         * Box(x[1] - x[0], y[1] - y[0], z[1] - z[0]))
    if raio:
        arestas = s.edges().filter_by(Axis.Z) if so_vertical else s.edges()
        s = fillet(arestas, raio)
    return s


_MODELOS = {}


def _modelo(a):
    if a.nome not in _MODELOS:
        _MODELOS[a.nome] = modelo(a) + (envelope(a),)
    return _MODELOS[a.nome]


def atuador(nome, a, origem, eixo, grupo, ref=None, elo_corpo=0, elo_flange=0):
    """ref é para onde aponta o ângulo zero do atuador, que no RobStride 06 e no
    00 é o lado do conector. No 00 o plugue entra de lado, e o espaço dele vira
    uma peça à parte, para entrar nos testes de colisão."""
    corpo, flange, env = _modelo(a)
    p = [
        Peca(nome, colocar(corpo, origem, eixo, ref), "atuador", grupo,
             massa=a.massa_kg, envelope=colocar(env, origem, eixo, ref), elo=elo_corpo),
        Peca(nome + " (flange)", colocar(flange, origem, eixo, ref), "flange", grupo,
             elo=elo_flange),
    ]
    if a.conector_no_lado:
        p.append(Peca(nome + " (plugue)", colocar(zona_plugue(a), origem, eixo, ref),
                      "atuador", grupo, elo=elo_corpo))
    return p


def servo(nome, origem, eixo, grupo, ref=None, elo=0):
    corpo, disco_saida = modelo_servo()
    return [
        Peca(nome, colocar(corpo, origem, eixo, ref), "atuador", grupo,
             massa=P.dim.MASSA["servo"], elo=elo),
        Peca(nome + " (disco)", colocar(disco_saida, origem, eixo, ref), "flange", grupo,
             elo=elo),
    ]


def pino(a, face, eixo, ate):
    """Cubo da peça movida: do flange do atuador até a chapa dela."""
    face = Vector(*face)
    eixo = Vector(*eixo).normalized()
    inicio = face + eixo * a.h_flange
    return colocar(Cylinder(18.0, ate - a.h_flange, align=BAIXO), inicio, eixo)


# ------------------------------------------------------------------------ perna
# Juntas da perna esquerda, da pelve para o pé: (nome, ponto do eixo, direção).
# O elo N de uma peça é o número de juntas entre ela e a pelve.
# Ângulo positivo: lado = abre a perna; frente e joelho = leva para trás;
# giro = ponta do pé para fora; tornozelo frente = ponta do pé para baixo;
# tornozelo lado = borda de fora do pé para cima.
JUNTAS_PERNA = [
    ("Quadril, lado", (0, P.Y_QUADRIL, P.Z_QUADRIL_LADO), (1, 0, 0)),
    ("Quadril, frente", (0, P.Y_QUADRIL, P.Z_QUADRIL), (0, 1, 0)),
    ("Quadril, giro", (0, P.Y_GIRO_COXA, 0), (0, 0, 1)),
    ("Joelho", (0, P.Y_QUADRIL, P.Z_JOELHO), (0, 1, 0)),
    ("Tornozelo, frente", (0, P.Y_QUADRIL, P.Z_TORNOZELO), (0, 1, 0)),
    ("Tornozelo, lado", (0, P.Y_QUADRIL, P.Z_TORNOZELO_LADO), (1, 0, 0)),
]
# Limites de movimento da especificação, em graus, na mesma ordem e sinal.
LIMITES_PERNA = [(-20, 30), (-100, 30), (-30, 30), (0, 120), (-45, 35), (-20, 20)]


def perna():
    """Perna esquerda (Y positivo). A direita sai por espelhamento."""
    g = "perna_e"
    yq = P.Y_QUADRIL
    yf = yq + 24.0            # face de fixação dos atuadores de eixo lateral
    zq, zj, zt = P.Z_QUADRIL, P.Z_JOELHO, P.Z_TORNOZELO
    z_lado, x_lado = P.Z_QUADRIL_LADO, P.X_QUADRIL_LADO
    y_giro, z_giro = P.Y_GIRO_COXA, P.Z_GIRO_COXA
    x_tl = 50.0               # face do atuador lateral do tornozelo (saída para trás)
    z_tl = P.Z_TORNOZELO_LADO  # eixo dele, 20 mm abaixo do eixo da frente
    y_fora = yf + ESP + FOLGA  # chapas externas: elo da coxa, coxa, suporte do tornozelo

    p = []
    p += atuador("Quadril, lado", RS06, (x_lado, yq, z_lado), (-1, 0, 0), g,
                 elo_corpo=0, elo_flange=1)
    p += atuador("Quadril, frente", RS06, (0, yf, zq), (0, 1, 0), g,
                 elo_corpo=1, elo_flange=2)
    p += atuador("Giro do quadril", RS00, (0, y_giro, z_giro), (0, 0, -1), g,
                 ref=(-1, 0, 0), elo_corpo=2, elo_flange=3)
    p += atuador("Joelho", RS06, (0, yf, zj), (0, 1, 0), g, elo_corpo=4, elo_flange=3)
    p += atuador("Tornozelo, frente", RS00, (0, yf, zt), (0, 1, 0), g,
                 elo_corpo=4, elo_flange=5)
    # plugue para o lado de fora do pé, onde a sola sobra: para cima ele
    # obrigava o bico do sapato a ser 12 mm mais alto
    p += atuador("Tornozelo, lado", RS00, (x_tl, yq, z_tl), (-1, 0, 0), g,
                 ref=(0, 1, 0), elo_corpo=6, elo_flange=5)

    # elo do quadril: desce por trás, do atuador lateral (na pelve) ao da frente.
    # Abaixo do eixo do quadril ele não passa de 10 mm, para a coxa poder ir
    # para trás sem bater.
    xh = x_lado - ESP - FOLGA
    s = pino(RS06, (x_lado, yq, z_lado), (-1, 0, 0), x_lado - xh)
    s += disco((xh - ESP, yq, z_lado), (1, 0, 0), 60)
    s += caixa((xh - ESP, xh), (yq - 28, yf + ESP), (zq - 10, z_lado))
    s += caixa((xh - ESP, 0), (yf, yf + ESP), (zq - 10, zq + 47))
    s += disco((0, yf, zq), (0, 1, 0), 94)
    s -= furo((0, yf, zq), (0, 1, 0), RS06.d_ressalto + 0.4)
    p.append(Peca("Elo do quadril", s, "estrutura", g, chave_massa="coxa",
                  impressa=True, elo=1))

    # suporte do giro: do atuador da frente ao de giro, que fica dentro da coxa
    s = pino(RS06, (0, yf, zq), (0, 1, 0), y_fora - yf)
    s += disco((0, y_fora, zq), (0, 1, 0), 60)
    s += caixa((-28, 28), (y_fora, y_fora + ESP), (z_giro - ESP, zq))
    s += caixa((-28, 28), (y_giro, y_fora + ESP), (z_giro - ESP, z_giro))
    s += disco((0, y_giro, z_giro - ESP), (0, 0, 1), RS00.d_corpo + 4)
    s -= furo((0, y_giro, z_giro), (0, 0, 1), RS00.d_flange + 4)
    p.append(Peca("Suporte do giro da coxa", s, "estrutura", g, chave_massa="coxa",
                  impressa=True, elo=2))

    # coxa: do atuador de giro ao joelho
    z_cx = z_giro - ESP - FOLGA
    s = pino(RS00, (0, y_giro, z_giro), (0, 0, -1), z_giro - z_cx)
    s += disco((0, y_giro, z_cx - ESP), (0, 0, 1), 56)
    s += caixa((-28, 28), (y_giro, y_fora + ESP), (z_cx - ESP, z_cx))
    s += caixa((-28, 28), (y_fora, y_fora + ESP), (zj, z_cx))
    s += disco((0, y_fora, zj), (0, 1, 0), 60)
    s += pino(RS06, (0, yf, zj), (0, 1, 0), y_fora - yf)
    p.append(Peca("Coxa", s, "estrutura", g, chave_massa="coxa", impressa=True, elo=3))

    # canela: segura o atuador do joelho e o da frente do tornozelo. Perto do
    # tornozelo ela é estreita e fica para trás, para o pé poder subir 45°.
    perfil = Polygon((-25, zt), (8, zt), (8, zt + 75), (25, zt + 100), (25, zj), (-25, zj),
                     align=None)
    s = extrude(Plane.XZ.offset(-yf) * perfil, amount=-ESP)
    s += disco((0, yf, zj), (0, 1, 0), 96)
    s += disco((0, yf, zt), (0, 1, 0), 60)
    s -= furo((0, yf, zj), (0, 1, 0), RS06.d_ressalto + 0.4)
    s -= furo((0, yf, zt), (0, 1, 0), RS00.d_flange + 2)
    p.append(Peca("Canela", s, "estrutura", g, chave_massa="canela", impressa=True, elo=4))

    # suporte do tornozelo: do atuador da frente para o lateral. Embaixo ele
    # para 30 mm acima do chão, para não bater no pé quando o pé inclina.
    x1 = x_tl - ESP - FOLGA
    s = pino(RS00, (0, yf, zt), (0, 1, 0), y_fora - yf)
    s += disco((0, y_fora, zt), (0, 1, 0), 44)
    s += caixa((0, x1), (y_fora, y_fora + ESP), (30, zt + 22))
    s += caixa((x1 - ESP, x1), (yq, y_fora + ESP), (30, z_tl + 22))
    s += disco((x1 - ESP, yq, z_tl), (1, 0, 0), 44)
    s += pino(RS00, (x_tl, yq, z_tl), (-1, 0, 0), x_tl - x1)
    p.append(Peca("Suporte do tornozelo", s, "estrutura", g,
                  chave_massa="canela", impressa=True, elo=5))

    # pé
    xp = (-P.PE_CALCANHAR, P.PE_COMPRIMENTO - P.PE_CALCANHAR)
    yp = (yq + P.PE_PARA_FORA - P.PE_LARGURA / 2, yq + P.PE_PARA_FORA + P.PE_LARGURA / 2)
    p.append(Peca("Sola", caixa(xp, yp, (0, 3), raio=18), "borracha", g,
                  chave_massa="pe", elo=6))
    s = caixa(xp, yp, (3, 9), raio=18)
    s += caixa((x_tl - ESP, x_tl), (yq - 30, yq + 30), (9, z_tl))
    s += disco((x_tl - ESP, yq, z_tl), (1, 0, 0), RS00.d_corpo + 4)
    s -= furo((x_tl, yq, z_tl), (1, 0, 0), RS00.d_flange + 2)
    p.append(Peca("Pé", s, "casca", g, chave_massa="pe", impressa=True, elo=6))
    return p


# ------------------------------------------------------------------------ braço
# Juntas do braço esquerdo, do tronco para a mão. Ângulo positivo: ombro frente
# = braço para trás; ombro lado = abre; giro = mão para fora; cotovelo = dobra.
JUNTAS_BRACO = [
    ("Ombro, frente", (0, P.Y_OMBRO, P.Z_OMBRO), (0, 1, 0)),
    ("Ombro, lado", (0, P.Y_OMBRO, P.Z_OMBRO), (1, 0, 0)),
    ("Braço, giro", (0, P.Y_OMBRO, 0), (0, 0, 1)),
    ("Cotovelo", (0, P.Y_OMBRO, P.Z_COTOVELO), (0, -1, 0)),
]
# Pendurado reto (zero das juntas), o cotovelo passa a 0,5 mm da casca da pelve.
# O braço descansa um pouco aberto, como na imagem de referência; ali a menor
# folga é de 5 mm.
REPOUSO_BRACO = (0, 3, 0, 0)


def braco():
    """Braço esquerdo (Y positivo), pendurado reto, que é o zero das juntas.
    O direito sai por espelhamento."""
    g = "braco_e"
    a = RS00
    ys = P.Y_OMBRO
    zs, zc, zp = P.Z_OMBRO, P.Z_COTOVELO, P.Z_PUNHO
    comp = a.l_corpo + a.l_tampa          # da face de fixação ao fundo da tampa
    raio = a.d_corpo / 2
    d_chapa = a.d_corpo + 8               # disco de chapa em volta de cada atuador
    y_op = P.TRONCO_LARGURA / 2 - ESP     # face do atuador da frente do ombro
    x_ol = -comp / 2                      # face do atuador lateral do ombro (saída para trás)
    # face do atuador de giro do braço (saída para baixo); os 16 mm acima dele
    # são para o plugue do atuador lateral do ombro, que aponta para baixo
    z_gb = int(zs - raio - 16 - comp)
    y_cot = ys + comp / 2                 # face do atuador do cotovelo

    p = []
    # plugues: o da frente do ombro para trás (para cima ele ficaria no lugar da
    # gola do pescoço), o do ombro lateral para baixo, os do giro e do cotovelo
    # para trás
    p += atuador("Ombro, frente", a, (0, y_op, zs), (0, 1, 0), g, ref=(-1, 0, 0),
                 elo_corpo=0, elo_flange=1)
    p += atuador("Ombro, lado", a, (x_ol, ys, zs), (-1, 0, 0), g, ref=(0, 0, -1),
                 elo_corpo=1, elo_flange=2)
    p += atuador("Giro do braço", a, (0, ys, z_gb), (0, 0, -1), g, ref=(-1, 0, 0),
                 elo_corpo=2, elo_flange=3)
    p += atuador("Cotovelo", a, (0, y_cot, zc), (0, 1, 0), g, ref=(-1, 0, 0),
                 elo_corpo=3, elo_flange=4)

    # suporte do ombro: do atuador da frente para o lateral
    ya = P.TRONCO_LARGURA / 2 + FOLGA
    s = pino(a, (0, y_op, zs), (0, 1, 0), ya - y_op)
    s += disco((0, ya, zs), (0, 1, 0), 48, 6)
    s += caixa((x_ol - ESP, 0), (ya, ya + 6), (zs - 22, zs + 22))
    s += caixa((x_ol - ESP, x_ol), (ya, ys), (zs - 22, zs + 22))
    s += disco((x_ol - ESP, ys, zs), (1, 0, 0), d_chapa)
    s -= furo((x_ol, ys, zs), (1, 0, 0), a.d_flange + 2)
    p.append(Peca("Suporte do ombro", s, "estrutura", g, chave_massa="braco",
                  impressa=True, elo=1))

    # braço: do atuador lateral do ombro para o de giro
    xb = x_ol - ESP - FOLGA - 2
    s = pino(a, (x_ol, ys, zs), (-1, 0, 0), x_ol - xb)
    s += disco((xb - ESP, ys, zs), (1, 0, 0), 44)
    s += caixa((xb - ESP, xb), (ys - 20, ys + 20), (z_gb - ESP, zs))
    s += caixa((xb - ESP, 0), (ys - 20, ys + 20), (z_gb - ESP, z_gb))
    s += disco((0, ys, z_gb - ESP), (0, 0, 1), d_chapa)
    s -= furo((0, ys, z_gb), (0, 0, 1), a.d_flange + 2)
    # janela na chapa de trás, por onde sai o plugue do atuador de giro
    z_plugue = z_gb + comp - 6.5
    s -= caixa((xb - ESP - 1, xb + 1), (ys - 11, ys + 11), (z_plugue - 6, z_plugue + 6))
    p.append(Peca("Braço", s, "estrutura", g, chave_massa="braco", impressa=True, elo=2))

    # garfo do cotovelo: do giro do braço para o cotovelo
    zg = z_gb - ESP - FOLGA
    s = pino(a, (0, ys, z_gb), (0, 0, -1), z_gb - zg)
    s += disco((0, ys, zg - ESP), (0, 0, 1), 44)
    s += caixa((-20, 20), (ys, y_cot + ESP), (zg - ESP, zg))
    s += caixa((-20, 20), (y_cot, y_cot + ESP), (zc, zg))
    s += disco((0, y_cot, zc), (0, 1, 0), d_chapa)
    s -= furo((0, y_cot, zc), (0, 1, 0), a.d_flange + 2)
    p.append(Peca("Garfo do cotovelo", s, "estrutura", g, chave_massa="braco",
                  impressa=True, elo=3))

    # antebraço
    yab = y_cot + ESP + FOLGA
    z_servo = zp + 14.0
    s = pino(a, (0, y_cot, zc), (0, 1, 0), yab - y_cot)
    s += disco((0, yab, zc), (0, 1, 0), 44)
    s += caixa((-20, 20), (yab, yab + ESP), (zc - 115, zc))
    s += caixa((-20, 20), (ys + 17, yab + ESP), (zc - 115, zc - 55))
    # o corpo do antebraço para 60 mm abaixo do eixo: mais alto, o canto da
    # frente dele bate no disco de baixo do braço com o cotovelo perto de 115°
    s += caixa((-28, 28), (ys - 17, ys + 17), (z_servo, zc - 60), raio=6)
    p.append(Peca("Antebraço", s, "estrutura", g, chave_massa="antebraco",
                  impressa=True, elo=4))
    p += servo("Servo do punho", (0, ys, z_servo), (0, 0, -1), g, elo=4)

    # mão: palma virada para a coxa, quatro dedos que fecham juntos (um servo
    # só, com o eixo na linha dos nós dos dedos) e um polegar fixo na frente.
    # É uma garra com forma de mão: os dedos não se mexem um a um.
    z_palma = z_servo - STS3215.h_disco
    z_dedos = z_palma - 46
    s = caixa((-26, 26), (ys - 15, ys + 15), (z_dedos, z_palma), raio=7, so_vertical=False)
    p.append(Peca("Palma", s, "casca", g, chave_massa="garra", impressa=True, elo=4))
    largura, vao, dobra = 11.0, 1.4, 22.0
    dedos = None
    for i, ponta in enumerate((29.0, 33.0, 31.0, 24.0)):       # do indicador ao mínimo
        x1 = 24.4 - i * (largura + vao)
        x0 = x1 - largura
        z_no = z_dedos - 32
        s = caixa((x0, x1), (ys - 3, ys + 9), (z_no - 1, z_dedos + 4), raio=3.5,
                  so_vertical=False)
        f = caixa((x0, x1), (ys - 3, ys + 9), (z_no - ponta, z_no + 1), raio=3.5,
                  so_vertical=False)
        s += f.rotate(Axis((0, ys + 3, z_no), (1, 0, 0)), -dobra)   # ponta para a palma
        dedos = s if dedos is None else dedos + s
    p.append(Peca("Dedos", dedos, "estrutura", g, chave_massa="garra", impressa=True, elo=4))
    s = caixa((-6.5, 6.5), (-6.5, 6.5), (-40, 0), raio=4, so_vertical=False)
    s = s.rotate(Axis.Y, -22).rotate(Axis.X, -18)               # para a frente e para a palma
    p.append(Peca("Polegar", Pos(27, ys - 6, z_palma - 14) * s, "estrutura", g,
                  chave_massa="garra", impressa=True, elo=4))
    p += servo("Servo da garra", (17.5, ys, z_dedos + 12), (1, 0, 0), g, ref=(0, 0, -1), elo=4)
    return p


# ----------------------------------------------------------------------- tronco
def pelve():
    """Volume da pelve: caixa em cima e um lobo redondo em volta de cada
    atuador lateral do quadril. O lado de baixo é redondo para a perna poder
    abrir e fechar sem bater."""
    lp = P.PELVE_LARGURA / 2
    x0, x1 = P.PELVE_X
    z_lado = P.Z_QUADRIL_LADO
    s = caixa((x0, x1), (-lp, lp), (z_lado, P.TRONCO_Z[0]), raio=20)
    meio = min(26.0, P.Y_QUADRIL - 34.0)     # entre os dois elos do quadril, com 4 mm de folga
    s += caixa((x0, x1), (-meio, meio), (z_lado - 38, z_lado))
    x_fim = P.X_QUADRIL_LADO + RS06.l_corpo + RS06.l_tampa + 5
    for lado in (1, -1):
        s += colocar(Cylinder(P.RAIO_LOBO_PELVE, x_fim - x0, align=BAIXO),
                     (x0, lado * P.Y_QUADRIL, z_lado), (1, 0, 0))
        s -= furo((P.X_QUADRIL_LADO, lado * P.Y_QUADRIL, z_lado), (1, 0, 0),
                  RS06.d_ressalto + 0.4, 2 * ESP + 2)
    return s


def tronco():
    g = "tronco"
    p = []
    lt = P.TRONCO_LARGURA / 2

    p.append(Peca("Pelve", pelve(), "casca", g, chave_massa="pelve"))

    s = caixa(P.TRONCO_X, (-lt, lt), P.TRONCO_Z, raio=22, so_vertical=False)
    for lado in (1, -1):
        s -= furo((0, lado * lt, P.Z_OMBRO), (0, 1, 0), RS00.d_flange + 3, 20)
    s -= Pos(*P.GOLA_CENTRO) * Sphere(P.GOLA_RAIO)
    p.append(Peca("Tronco", s, "casca", g,
                  massa=P.dim.MASSA["tronco"] + P.dim.MASSA["cabos_parafusos"]))

    bx, by, bz = P.BATERIA
    z0 = P.TRONCO_Z[0] + 4
    s = caixa((P.TRONCO_X[1] - 7 - bx, P.TRONCO_X[1] - 7), (-by / 2, by / 2), (z0, z0 + bz))
    p.append(Peca("Bateria 10S", s, "bateria", g, massa=P.dim.MASSA["bateria"], envelope=s))
    cx, cy, cz = P.MINI_PC
    s = caixa((P.TRONCO_X[0] + 4, P.TRONCO_X[0] + 4 + cx), (-cy / 2, cy / 2), (z0, z0 + cz))
    p.append(Peca("Mini PC", s, "eletronica", g, massa=P.dim.MASSA["eletronica"], envelope=s))

    # pescoço e cabeça
    # O servo de giro fica dentro do peito, entre os atuadores da frente dos
    # ombros; o de inclinação fica dentro da cabeça, logo acima do queixo.
    z0 = P.Z_PESCOCO
    z_inc = P.CABECA_Z0 + 18          # eixo de inclinação da cabeça
    p.append(Peca("Pescoço", Pos(0, 0, z0) * Cylinder(19, z_inc + 2 - z0, align=BAIXO),
                  "estrutura", g, chave_massa="cabeca"))
    p += servo("Servo do pescoço, giro", (0, 0, z0 + 5), (0, 0, 1), g)
    p += servo("Servo do pescoço, inclinação", (0, 17, z_inc), (0, 1, 0), g, ref=(0, 0, -1))
    cabeca = Pos(*centro_da_cabeca()) * ovo()
    faixa = Pos(P.CABECA_X + P.CABECA_RX / 2 + 22, 0, centro_da_cabeca()[2] - 6) * Box(
        P.CABECA_RX, 3 * P.CABECA_RY, 62)
    p.append(Peca("Cabeça", cabeca - faixa, "casca", g, chave_massa="cabeca"))
    p.append(Peca("Visor", cabeca & faixa, "visor", g))
    return p


def centro_da_cabeca():
    """Ponto mais largo da cabeça."""
    return (P.CABECA_X, 0.0, P.ALTURA - P.CABECA_RZ_CIMA)


def ovo():
    """Cabeça em forma de ovo, com a origem no ponto mais largo: meio elipsoide
    baixo em cima e meio elipsoide comprido embaixo, que afina para o queixo."""
    rx, ry = P.CABECA_RX, P.CABECA_RY
    cima, baixo = P.CABECA_RZ_CIMA, P.ALTURA - P.CABECA_RZ_CIMA - P.CABECA_Z0
    s = scale(Sphere(cima), by=(rx / cima, ry / cima, 1.0)) & (Pos(0, 0, 250) * Box(500, 500, 500))
    s += scale(Sphere(baixo), by=(rx / baixo, ry / baixo, 1.0)) & (Pos(0, 0, -250) * Box(500, 500, 500))
    return s


# --------------------------------------------------------------------- montagem
def espelhar(pecas):
    saida = []
    for q in pecas:
        saida.append(replace(
            q,
            nome=q.nome + " (dir.)",
            forma=mirror(q.forma, about=Plane.XZ),
            envelope=mirror(q.envelope, about=Plane.XZ) if q.envelope is not None else None,
            grupo=q.grupo[:-1] + "d",
        ))
    return saida


def distribuir_massas(pecas):
    """Reparte cada estimativa de dim.MASSA entre as peças do grupo, por volume."""
    lotes = {}
    for q in pecas:
        if q.chave_massa:
            lotes.setdefault((q.grupo, q.chave_massa), []).append(q)
    for (_, chave), lote in lotes.items():
        volume = sum(q.forma.volume for q in lote)
        for q in lote:
            q.massa = P.dim.MASSA[chave] * q.forma.volume / volume


def montar():
    """Robô com todas as juntas em zero. Nessa pose os braços, pendurados retos,
    entram na pelve: para o robô em pé de verdade, use posar(montar())."""
    pe, br = perna(), braco()
    pecas = tronco() + pe + espelhar(pe) + br + espelhar(br)
    for q in pecas:
        if q.grupo.endswith("_e") and not q.nome.endswith(")"):
            q.nome += " (esq.)"
    distribuir_massas(pecas)
    return pecas


# ------------------------------------------------------------------ conferência
def caixa_total(pecas):
    cx = [q.forma.bounding_box() for q in pecas]
    mn = Vector(min(b.min.X for b in cx), min(b.min.Y for b in cx), min(b.min.Z for b in cx))
    mx = Vector(max(b.max.X for b in cx), max(b.max.Y for b in cx), max(b.max.Z for b in cx))
    return mn, mx


def centro_de_massa(pecas):
    total = sum(q.massa for q in pecas)
    soma = Vector(0, 0, 0)
    for q in pecas:
        if q.massa:
            soma += q.forma.center(CenterOf.MASS) * q.massa
    return soma / total, total


def _separadas(b1, b2):
    return (b1.max.X < b2.min.X or b2.max.X < b1.min.X
            or b1.max.Y < b2.min.Y or b2.max.Y < b1.min.Y
            or b1.max.Z < b2.min.Z or b2.max.Z < b1.min.Z)


def _volume_comum(f1, f2):
    comum = f1 & f2
    return comum.volume if comum is not None else 0.0


def interferencias_chapas(pecas, minimo_mm3=1.0):
    """Chapas de estrutura que entram no corpo real de algum atuador."""
    corpos = [(q.nome, q.forma, q.forma.bounding_box()) for q in pecas
              if q.cor == "atuador" and q.envelope is not None]
    achados = []
    for q in pecas:
        if q.cor != "estrutura" and not q.impressa:
            continue
        caixa_q = q.forma.bounding_box()
        for nome, corpo, caixa_c in corpos:
            if _separadas(caixa_q, caixa_c):
                continue
            volume = _volume_comum(q.forma, corpo)
            if volume > minimo_mm3:
                achados.append((q.nome, nome, volume / 1000.0))
    return achados


def interferencias_plugues(pecas, minimo_mm3=1.0):
    """Espaço do plugue de cada RobStride 00 contra todas as outras peças, na
    pose dada. Ficam de fora o corpo do próprio atuador e, para os atuadores
    da frente dos ombros, o volume do tronco, dentro do qual eles ficam."""
    achados = []
    for q in pecas:
        if "(plugue)" not in q.nome:
            continue
        dono = q.nome.split(" (")[0]
        caixa_q = q.forma.bounding_box()
        for o in pecas:
            if o is q or o.cor in ("flange", "visor"):
                continue
            if o.grupo == q.grupo and o.nome.split(" (")[0] == dono:
                continue
            if q.elo == 0 and o.nome == "Tronco":
                continue
            if _separadas(caixa_q, o.forma.bounding_box()):
                continue
            volume = _volume_comum(q.forma, o.forma)
            if volume > minimo_mm3:
                achados.append((q.nome, o.nome, volume / 1000.0))
    return achados


def interferencias(pecas, minimo_mm3=1.0):
    """Pares de atuadores, bateria e computador que ocupam o mesmo espaço."""
    itens = [(q.nome, q.envelope, q.envelope.bounding_box()) for q in pecas
             if q.envelope is not None]
    achados = []
    for i, (n1, e1, b1) in enumerate(itens):
        for n2, e2, b2 in itens[i + 1:]:
            if _separadas(b1, b2):
                continue
            volume = _volume_comum(e1, e2)
            if volume > minimo_mm3:
                achados.append((n1, n2, volume / 1000.0))
    return achados


# ------------------------------------------------------ pernas com juntas dobradas
# Poses de teste: (nome, perna esquerda, perna direita). Ângulos em graus, na
# ordem de JUNTAS_PERNA, com os limites de movimento da especificação. O mesmo
# ângulo dá o mesmo movimento nas duas pernas. None = perna parada, em pé.
POSES = [
    ("Coxa 100° para a frente", (0, -100, 0, 0, 0, 0), None),
    ("Sentado: coxas 100° para a frente, joelhos a 120°",
     (0, -100, 0, 120, 0, 0), (0, -100, 0, 120, 0, 0)),
    ("Coxa 30° para trás", (0, 30, 0, 0, 0, 0), None),
    ("Perna aberta 30°", (30, 0, 0, 0, 0, 0), None),
    ("Peso numa perna só: uma fecha 20°, a outra abre 20°",
     (-20, 0, 0, 0, 0, 0), (20, 0, 0, 0, 0, 0)),
    ("Giro de 30° para fora", (0, 0, 30, 0, 0, 0), None),
    # com os pés lado a lado a ponta do pé encosta no outro antes dos 30°: ver
    # giro_para_dentro_maximo()
    ("Giro de 30° para dentro, com a perna aberta 10°", (10, 0, -30, 0, 0, 0), None),
    ("Joelho a 120°", (0, 0, 0, 120, 0, 0), None),
    ("Pé 45° para cima, borda de fora 20° para cima", (0, 0, 0, 0, -45, 20), None),
    ("Pé 45° para cima, borda de dentro 20° para cima", (0, 0, 0, 0, -45, -20), None),
    ("Pé 35° para baixo, borda de fora 20° para cima", (0, 0, 0, 0, 35, 20), None),
    ("Pé 35° para baixo, borda de dentro 20° para cima", (0, 0, 0, 0, 35, -20), None),
    ("Agachado: coxas 75° à frente, joelhos a 120°, pés 45° para cima",
     (0, -75, 0, 120, -45, 0), (0, -75, 0, 120, -45, 0)),
    ("Passo largo: uma perna 40° à frente com joelho a 30°, a outra 30° para trás",
     (0, -40, 0, 30, 0, 0), (0, 30, 0, 0, -30, 0)),
    ("Passo para o lado virando: abre 20°, coxa 60° à frente, giro 20° para fora, "
     "joelho a 90°", (20, -60, 20, 90, 0, 0), None),
    ("Perna aberta 30°, 30° para trás, giro 30° para fora", (30, 30, 30, 0, 0, 0), None),
    ("Perna aberta 30°, coxa 100° à frente, giro 30° para dentro, joelho a 60°",
     (30, -100, -30, 60, 0, 0), None),
]
PARADA = (0, 0, 0, 0, 0, 0)


def _eixos(juntas, lado):
    """Eixos das juntas de um membro (lado = 1 esquerdo, -1 direito). No direito
    os eixos X e Z são invertidos, para o mesmo ângulo dar o mesmo movimento."""
    return [Axis(Vector(x, lado * y, z), Vector(lado * dx, dy, lado * dz))
            for _, (x, y, z), (dx, dy, dz) in juntas]


def posar(pecas, esq=None, dir=None, braco_e=None, braco_d=None):
    """Cópia das peças com as juntas dobradas. esq e dir são as pernas (ordem de
    JUNTAS_PERNA; None = em pé); braco_e e braco_d são os braços (ordem de
    JUNTAS_BRACO; None = em repouso). As peças de entrada têm de estar com as
    juntas em zero, como saem de montar()."""
    angulos = {
        "perna_e": (esq or PARADA, _eixos(JUNTAS_PERNA, 1)),
        "perna_d": (dir or PARADA, _eixos(JUNTAS_PERNA, -1)),
        "braco_e": (braco_e or REPOUSO_BRACO, _eixos(JUNTAS_BRACO, 1)),
        "braco_d": (braco_d or REPOUSO_BRACO, _eixos(JUNTAS_BRACO, -1)),
    }
    saida = []
    for q in pecas:
        if q.posada:
            raise ValueError("posar() recebeu peças que já estavam posadas")
        forma, env = q.forma, q.envelope
        if q.grupo in angulos:
            ang, eixos = angulos[q.grupo]
            for j in range(q.elo, 0, -1):          # da junta mais distante para o tronco
                if ang[j - 1]:
                    forma = forma.rotate(eixos[j - 1], ang[j - 1])
                    if env is not None:
                        env = env.rotate(eixos[j - 1], ang[j - 1])
        saida.append(replace(q, forma=forma, envelope=env, posada=True))
    return saida


def colisoes_na_pose(pecas, esq, dir=None, minimo_mm3=5.0):
    """Colisões das pernas dobradas com elas mesmas, uma com a outra, a pelve e
    o tronco. Os braços ficam de fora: em repouso, eles estão no caminho da
    perna aberta e saem dali com o próprio movimento."""
    solidas = ("atuador", "estrutura", "casca", "borracha")
    itens = [(q, q.forma.bounding_box()) for q in posar(pecas, esq, dir)
             if q.cor in solidas and not q.grupo.startswith("braco")]

    def movel(q):
        return q.grupo.startswith("perna") and q.elo > 0

    achados = []
    for i, (q1, b1) in enumerate(itens):
        for q2, b2 in itens[i + 1:]:
            if not (movel(q1) or movel(q2)):
                continue                # peças fixas na pelve: teste da pose neutra
            if q1.grupo == q2.grupo and q1.elo == q2.elo:
                continue                # mesma peça rígida
            if _separadas(b1, b2):
                continue
            volume = _volume_comum(q1.forma, q2.forma)
            if volume > minimo_mm3:
                achados.append((q1.nome, q2.nome, volume / 1000.0))
    return achados


def conferir_poses(pecas):
    """Lista de (nome da pose, colisões)."""
    return [(nome, colisoes_na_pose(pecas, esq, dir)) for nome, esq, dir in POSES]


def fechamento_maximo(pecas, limite=20):
    """Quantos graus uma perna fecha, com a outra parada em pé, antes de encostar."""
    for graus in range(1, limite + 1):
        if colisoes_na_pose(pecas, (-graus, 0, 0, 0, 0, 0)):
            return graus - 1
    return limite


def giro_para_dentro_maximo(pecas, limite=30):
    """Quantos graus uma perna gira para dentro, com os dois pés no chão lado a
    lado, antes de a ponta do pé encostar no outro pé."""
    for graus in range(1, limite + 1):
        if colisoes_na_pose(pecas, (0, 0, -graus, 0, 0, 0)):
            return graus - 1
    return limite


# ------------------------------------------------------------------------ braços
def colisoes_bracos(pecas, braco=None, minimo_mm3=5.0):
    """Colisões dos dois braços (do ombro lateral para baixo) com o tronco, a
    pelve e as pernas em pé. braco = ângulos de JUNTAS_BRACO; None = repouso."""
    solidas = ("atuador", "estrutura", "casca", "borracha")
    itens = [(q, q.forma.bounding_box()) for q in posar(pecas, braco_e=braco, braco_d=braco)
             if q.cor in solidas]
    bracos = [(q, b) for q, b in itens if q.grupo.startswith("braco") and q.elo >= 2]
    resto = [(q, b) for q, b in itens if not q.grupo.startswith("braco")]
    achados = []
    for q1, b1 in bracos:
        for q2, b2 in resto:
            if _separadas(b1, b2):
                continue
            volume = _volume_comum(q1.forma, q2.forma)
            if volume > minimo_mm3:
                achados.append((q1.nome, q2.nome, volume / 1000.0))
    return achados


def abertura_minima_braco(pecas, limite=20):
    """Menor ângulo do ombro lateral, em graus, com que o braço esticado para
    baixo não encosta em nada."""
    for graus in range(0, limite + 1):
        if not colisoes_bracos(pecas, (0, graus, 0, 0)):
            return graus
    return None
