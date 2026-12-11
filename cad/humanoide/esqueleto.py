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
import math
from dataclasses import dataclass, replace

from build123d import (Axis, Box, CenterOf, Circle, Cone, Cylinder, Plane, Polygon, Pos,
                       Rectangle, Rot, Sphere, Vector, extrude, fillet, loft, make_hull, mirror,
                       scale)

from . import parametros as P
from .atuadores import (BAIXO, RS00, RS06, STS3215, envelope, furos_carcaca, furos_flange,
                        furos_pinos, modelo, modelo_servo, zona_plugue, zona_plugue_servo)
from .perfil import (R_PEITO, Z_ALTO_PEITO, Z_PEITO, faixa_cintura, perfil_antebraco,
                     perfil_bacia, perfil_braco, perfil_canela, perfil_coxa, perfil_gola_braco,
                     perfil_peito, secao, z_giro_braco)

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
    # Peça de mecanismo, que se mexe dentro do elo dela: (junta, ponto do eixo,
    # direção do eixo, pino). Com pino None ela gira em volta desse eixo o
    # ângulo da junta; com um ponto, ela anda junto com esse ponto, sem girar
    # (a biela de um paralelogramo). Medidas do lado esquerdo.
    movida: tuple = None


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


def circulos_pe():
    """Contorno do pé visto de cima: três círculos (calcanhar, planta e bico),
    com o centro na linha do pé, e as retas que encostam neles. O bico é mais
    estreito que a planta. Devolve (x do centro, raio) de cada um."""
    tras, frente = -P.PE_CALCANHAR, P.PE_COMPRIMENTO - P.PE_CALCANHAR
    return ((tras + 37.0, 37.0), (45.0, P.PE_LARGURA / 2), (frente - 36.0, 36.0))


def contorno_pe(folga=0.0):
    """Desenho do contorno do pé esquerdo no chão, aumentado de `folga`."""
    yp = P.Y_QUADRIL + P.PE_PARA_FORA
    arestas = [e for x, r in circulos_pe() for e in (Pos(x, yp) * Circle(r + folga)).edges()]
    return make_hull(arestas)


def meia_largura_pe(x, folga=0.0):
    """Meia largura do contorno do pé na posição x (0 fora dele)."""
    cs = [(c, r + folga) for c, r in circulos_pe()]
    maior = 0.0
    for c, r in cs:
        if abs(x - c) < r:
            maior = max(maior, math.sqrt(r * r - (x - c) ** 2))
    for (c1, r1), (c2, r2) in zip(cs, cs[1:]):
        seno = (r1 - r2) / (c2 - c1)
        cosseno = math.sqrt(1 - seno * seno)
        x1, x2 = c1 + r1 * seno, c2 + r2 * seno
        if x1 <= x <= x2:
            u = (x - x1) / (x2 - x1)
            maior = max(maior, (r1 + (r2 - r1) * u) * cosseno)
    return maior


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
    if a.conector_no_lado or a.conector_na_tampa:
        p.append(Peca(nome + " (plugue)", colocar(zona_plugue(a), origem, eixo, ref),
                      "atuador", grupo, elo=elo_corpo))
    return p


def servo(nome, origem, eixo, grupo, ref=None, elo=0, tras=False, plugues=()):
    """tras: com o disco de trás. Ele só fica nos servos em que a peça movida
    é presa dos dois lados (dedos e cabeça); nos outros é tirado.
    plugues: os conectores em que entra um plugue (1: o do lado +Y do servo;
    -1: o outro). O espaço deles vira uma peça à parte, como nos atuadores,
    para entrar nos testes de colisão."""
    corpo, disco_saida, disco_tras = modelo_servo()
    p = [
        Peca(nome, colocar(corpo, origem, eixo, ref), "atuador", grupo,
             massa=P.dim.MASSA["servo"], elo=elo),
        Peca(nome + " (disco)", colocar(disco_saida, origem, eixo, ref), "flange", grupo,
             elo=elo),
    ]
    if tras:
        p.append(Peca(nome + " (disco de trás)", colocar(disco_tras, origem, eixo, ref),
                      "flange", grupo, elo=elo))
    if plugues:
        p.append(Peca(nome + " (plugue)", colocar(zona_plugue_servo(plugues), origem, eixo, ref),
                      "atuador", grupo, elo=elo))
    return p


FUROS = True      # desligado, as peças saem sem os furos dos parafusos (para conferência)


def furos_junta(a, origem, eixo, ref, assento, chapa=ESP, sob=None, rebaixo=None, quais=None,
                rebaixo_carcaca=None):
    """Furos dos parafusos de uma junta, já no lugar do atuador. Devolve duas
    listas de sólidos a tirar: da chapa em que o corpo do atuador é preso e
    da peça presa no flange.
    Chapa: um furo passante por parafuso da carcaça e, do lado de fora, o
    rebaixo da cabeça com a arruela.
    Peça do flange: o furo de cada parafuso, do flange até o assento da
    cabeça, o rebaixo dali para fora, e os furos dos pinos.
    chapa é a espessura da chapa da carcaça e sob, o plástico que fica sob a
    cabeça; rebaixo e rebaixo_carcaca, o diâmetro dos rebaixos do flange e da
    carcaça, se não for o da arruela comum; quais, os parafusos da carcaça
    que existem, se não forem todos."""
    if not FUROS:
        return [], []
    loc = plano(origem, eixo, ref).location
    d, dr = P.D_FURO_M3, rebaixo_carcaca or P.D_REBAIXO_ARRUELA_M3
    if sob is None:
        sob = P.SOB_CABECA_CARCACA
    passantes = furos_carcaca(a, d, chapa + 1.0, z=-0.5)
    rebaixos = furos_carcaca(a, dr, chapa - sob + 0.5, z=sob)
    if quais is not None:
        passantes = [passantes[i] for i in quais]
        rebaixos = [rebaixos[i] for i in quais]
    carcaca = passantes + rebaixos
    # flange: M3 no RobStride 00, M4 no 06
    if a.rosca_flange > 3.5:
        d, dr = P.D_FURO_M4, P.D_REBAIXO_ARRUELA_M4
    if rebaixo is not None:
        dr = rebaixo
    flange = (furos_flange(a, d, assento, z=0.5) + furos_flange(a, dr, 25.0, z=assento)
              + furos_pinos(a, a.d_pino + 0.1, a.h_flange + a.prof_pino, z=0.5))
    return [loc * f for f in carcaca], [loc * f for f in flange]


# Parafusos dos servos, em coordenadas do servo: origem sobre o eixo, na face
# mais alta da tampa de cima; +Z é a saída e o corpo vai para -X. Quem chama
# leva os sólidos para o lugar com no_servo().
def no_servo(origem, eixo, ref, formas):
    loc = plano(origem, eixo, ref).location
    return [loc * f for f in formas]


def _cil(x, y, za, zb, d):
    z0, z1 = min(za, zb), max(za, zb)
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=BAIXO)


def furos_do_disco(z_disco, z_cabeca, z_fora, giro=45.0, quais=(0, 1, 2, 3), z_centro=None):
    """O que tirar da peça presa num disco do servo: o furo de cada M3, da
    face do disco (z_disco) até o assento da cabeça (z_cabeca), o rebaixo dali
    até z_fora, e o furo do centro, onde fica a cabeça do parafuso que prende
    o disco no eixo (até z_centro; sem ele, até z_fora). Serve para o disco de
    saída e para o de trás: o sentido é o de z_disco para z_fora. O furo do
    centro fica mesmo com FUROS desligado: a ponta do pino de trás do servo
    entra nele."""
    r = STS3215.d_circ_disco / 2
    meio = 0.5 if z_fora > z_disco else -0.5
    f = []
    for k in (quais if FUROS else ()):
        a = math.radians(giro + 90 * k)
        x, y = r * math.cos(a), r * math.sin(a)
        f.append(_cil(x, y, z_disco - meio, z_cabeca + meio, P.D_FURO_M3))
        f.append(_cil(x, y, z_cabeca, z_fora, P.D_CABECA_M3))
    f.append(_cil(0, 0, z_disco - meio, z_fora if z_centro is None else z_centro,
                  P.D_CENTRO_DISCO))
    return f


def _furos_carcaca_servo(embaixo, quais):
    us = STS3215.furos_baixo if embaixo else STS3215.furos_cima
    pontos = [(-u, lado * STS3215.meio_furos) for u in us for lado in (1, -1)]
    return pontos if quais is None else [pontos[i] for i in quais]


def furos_da_carcaca(z_apoio, z_fora, embaixo=False, quais=None):
    """O que tirar da peça em que o corpo do servo é preso: o furo de cada
    parafuso de 2 mm, do apoio na carcaça (z_apoio) para fora, e o rebaixo da
    cabeça, que deixa SOB_CABECA_PA2 de plástico sob ela. quais: os furos que
    existem, se não forem os quatro (contados do eixo para trás, dois a dois)."""
    if not FUROS:
        return []
    s = 1.0 if z_fora > z_apoio else -1.0
    f = []
    for x, y in _furos_carcaca_servo(embaixo, quais):
        f.append(_cil(x, y, z_apoio - 0.5 * s, z_fora, P.D_FURO_PA2))
        f.append(_cil(x, y, z_apoio + s * P.SOB_CABECA_PA2, z_fora, P.D_CABECA_PA2))
    return f


def pilares_do_servo(z_apoio, z_parede, embaixo=False, quais=None):
    """Pilares que vão da parede (z_parede) até a carcaça do servo, em volta
    de cada furo: a carcaça é mais baixa ali do que nos ressaltos."""
    return [_cil(x, y, z_apoio, z_parede, P.D_PILAR_SERVO)
            for x, y in _furos_carcaca_servo(embaixo, quais)]


def furos_punho(ys, z_palma, z_prato):
    """Furos dos quatro parafusos que prendem a mão e o prato do punho no
    disco do servo, de baixo para cima. Devolve (o que tirar da palma, o que
    tirar do prato)."""
    if not FUROS:
        return [], []
    z_disco = z_prato + P.PRATO_PUNHO[1]               # face do disco, em cima do prato
    z_teto = z_palma - P.TETO_PALMA                    # fundo do teto, dentro da palma
    r = STS3215.d_circ_disco / 2
    palma, prato = [], []
    for dx, dy in ((r, 0), (0, r), (-r, 0), (0, -r)):
        palma.append(Pos(dx, ys + dy, 0) * _cil(0, 0, z_teto - 0.5, z_prato + 0.5, P.D_FURO_M3))
        palma.append(Pos(dx, ys + dy, 0) * _cil(0, 0, z_teto - 0.5,
                                                 z_disco - P.SOB_CABECA_PUNHO, P.D_CABECA_M3))
        prato.append(Pos(dx, ys + dy, 0) * _cil(0, 0, z_prato - 0.5, z_disco + 0.5, P.D_FURO_M3))
    prato.append(Pos(0, ys, 0) * _cil(0, 0, z_prato - 0.5, z_disco + 0.5, P.D_CENTRO_DISCO))
    return palma, prato


def rasgo_cabo_punho(ys, z0, z1, r1, boca=0.0):
    """Rasgo do cabo do servo dos dedos no punho esquerdo, de z0 a z1: radial,
    do raio do fundo até r1. Com boca, ele abre esse tanto para cada lado nos
    últimos 2,5 mm, para o cabo não dobrar na quina quando enrola no prato."""
    graus, largura, r0 = P.RASGO_CABO_PUNHO
    m = largura / 2
    pts = [(r0, -m), (r1, -m), (r1, m), (r0, m)]
    if boca:
        pts = [(r0, -m), (r1 - 2.5, -m), (r1, -m - boca), (r1, m + boca), (r1 - 2.5, m), (r0, m)]
    desenho = Pos(0, ys) * Rot(0, 0, graus) * Polygon(*pts, align=None)
    return extrude(Plane.XY.offset(z0) * desenho, amount=z1 - z0, dir=(0, 0, 1))


def radial_y(centro, graus, r0, r1, largura, y0, y1):
    """Rasgo reto que sai de um eixo de lado (paralelo a Y) numa direção: de
    r0 a r1 do eixo, com a largura dada, de y0 a y1. graus a partir da frente
    (+X), subindo."""
    return (Pos(centro[0], (y0 + y1) / 2, centro[2]) * Rot(0, -graus, 0)
            * Pos((r0 + r1) / 2, 0, 0) * Box(r1 - r0, y1 - y0, largura))


def radial_x(centro, graus, r0, r1, largura, x0, x1):
    """O mesmo para um eixo de frente para trás (paralelo a X). graus a
    partir da esquerda (+Y), subindo."""
    return (Pos((x0 + x1) / 2, centro[1], centro[2]) * Rot(graus, 0, 0)
            * Pos(0, (r0 + r1) / 2, 0) * Box(x1 - x0, r1 - r0, largura))


def pino(a, face, eixo, ate):
    """Cubo da peça movida: do flange do atuador até a chapa dela."""
    face = Vector(*face)
    eixo = Vector(*eixo).normalized()
    inicio = face + eixo * a.h_flange
    return colocar(Cylinder(18.0, ate - a.h_flange, align=BAIXO), inicio, eixo)


# ------------------------------------------------------------------------ perna
# Para onde aponta o conector do atuador lateral do quadril esquerdo, visto de
# trás: 45° para cima e para o meio do robô.
REF_CONECTOR_LADO = (0, -1, 1)
# e os dos atuadores da frente do quadril e do joelho
REF_PLUGUE_QUADRIL = (-1, 0, 0)
REF_PLUGUE_JOELHO = (0, 0, -1)

# Juntas da perna esquerda, da pelve para o pé: (nome, ponto do eixo, direção).
# O elo N de uma peça é o número de juntas entre ela e a pelve.
# Ângulo positivo: lado = abre a perna; frente e joelho = leva para trás;
# giro = ponta do pé para fora; tornozelo lado = borda de fora do pé para cima;
# tornozelo frente = ponta do pé para baixo. No tornozelo a junta lateral vem
# antes: é um pino logo acima do atuador da frente. O atuador dela fica na
# panturrilha e inclina o pé por uma manivela e uma biela, que formam um
# paralelogramo com o pino: o pé inclina o mesmo ângulo que o atuador gira.
JUNTAS_PERNA = [
    ("Quadril, lado", (0, P.Y_QUADRIL, P.Z_QUADRIL_LADO), (1, 0, 0)),
    ("Quadril, frente", (0, P.Y_QUADRIL, P.Z_QUADRIL), (0, 1, 0)),
    ("Quadril, giro", (0, P.Y_GIRO_COXA, 0), (0, 0, 1)),
    ("Joelho", (0, P.Y_QUADRIL, P.Z_JOELHO), (0, 1, 0)),
    ("Tornozelo, lado", (0, P.Y_QUADRIL, P.Z_TORNOZELO_LADO), (1, 0, 0)),
    ("Tornozelo, frente", (0, P.Y_QUADRIL, P.Z_TORNOZELO), (0, 1, 0)),
]
# Limites de movimento da especificação, em graus, na mesma ordem e sinal.
LIMITES_PERNA = [(-20, 30), (-100, 30), (-30, 30), (0, 120), (-20, 20), (-45, 35)]


def perna():
    """Perna esquerda (Y positivo). A direita sai por espelhamento."""
    g = "perna_e"
    yq = P.Y_QUADRIL
    yf = yq + 24.0            # face de fixação dos atuadores de eixo lateral
    zq, zj, zt = P.Z_QUADRIL, P.Z_JOELHO, P.Z_TORNOZELO
    z_lado, x_lado = P.Z_QUADRIL_LADO, P.X_QUADRIL_LADO
    y_giro, z_giro = P.Y_GIRO_COXA, P.Z_GIRO_COXA
    x_tl = -24.0              # face do atuador lateral do tornozelo (saída para trás)
    za = P.Z_ATUADOR_TORNOZELO  # eixo dele, na panturrilha
    zp = P.Z_TORNOZELO_LADO   # pino em que o pé inclina para o lado
    rb = P.BRACO_BIELA        # a biela fica a esta distância dos dois eixos, do lado de fora
    x_or = 21.0               # orelhas do berço: começam a 21 mm do meio, na frente e atrás
    esp_tras = P.ORELHA_DE_TRAS   # a de trás é mais grossa: leva a biela
    d_pino = P.PINO_TORNOZELO
    y_fora = yf + P.ESP_BERCO + FOLGA  # suporte do pé, por fora da chapa do berço
    # os atuadores da frente do quadril e do joelho ficam mais para dentro, e
    # as chapas presas neles engrossam para dentro (ver parametros.py)
    yj = yf - P.RECUO_JOELHO
    yh = yf - P.RECUO_QUADRIL
    e_disco = P.DISCO_ATUADOR
    y_cj = yj + e_disco + FOLGA    # face de dentro da chapa da coxa, no joelho
    y_cq = yh + e_disco + FOLGA    # e a do suporte do giro, no quadril
    e_giro = P.ESP_GIRO

    p = []
    # o conector do atuador lateral aponta para cima e para o meio do robô, onde
    # a estrutura da pelve tem material para abrir o rasgo dele
    p += atuador("Quadril, lado", RS06, (x_lado, yq, z_lado), (-1, 0, 0), g,
                 ref=REF_CONECTOR_LADO, elo_corpo=0, elo_flange=1)
    # o conector do RobStride 06 fica na tampa e o plugue entra de lado: no da
    # frente do quadril ele aponta para trás, para o vão entre a tampa e a chapa
    # de trás do elo; no do joelho, para baixo, para dentro da canela
    p += atuador("Quadril, frente", RS06, (0, yh, zq), (0, 1, 0), g,
                 ref=REF_PLUGUE_QUADRIL, elo_corpo=1, elo_flange=2)
    p += atuador("Giro do quadril", RS00, (0, y_giro, z_giro), (0, 0, -1), g,
                 ref=(-1, 0, 0), elo_corpo=2, elo_flange=3)
    p += atuador("Joelho", RS06, (0, yj, zj), (0, 1, 0), g, ref=REF_PLUGUE_JOELHO,
                 elo_corpo=4, elo_flange=3)
    # tornozelo: o atuador lateral fica deitado na panturrilha, de frente para
    # trás, com o plugue para cima. O flange dele gira a manivela. O da frente
    # fica no lugar do osso do tornozelo, preso ao berço, e gira o pé; o
    # plugue dele aponta para baixo, para dentro do sapato.
    eixo_manivela = (4, (0, yq, za), (1, 0, 0), None)
    # furos dos parafusos das seis juntas (ver parametros.py). Do atuador
    # lateral do quadril só os do flange: os da carcaça ficam na pelve
    sob, assento = P.SOB_CABECA_PERNA, P.ASSENTO_FLANGE_PERNA
    _, fl_ql = furos_junta(RS06, (x_lado, yq, z_lado), (-1, 0, 0), REF_CONECTOR_LADO, assento[0])
    ca_qf, fl_qf = furos_junta(RS06, (0, yh, zq), (0, 1, 0), REF_PLUGUE_QUADRIL, assento[1],
                               chapa=e_disco, sob=sob[1])
    # no flange do giro a arruela é a larga, de 9 mm: é o parafuso mais puxado
    ca_giro, fl_giro = furos_junta(RS00, (0, y_giro, z_giro), (0, 0, -1), (-1, 0, 0), assento[2],
                                   chapa=e_giro, sob=sob[2], rebaixo=P.D_REBAIXO_ARRUELA_M4)
    ca_joelho, fl_joelho = furos_junta(RS06, (0, yj, zj), (0, 1, 0), REF_PLUGUE_JOELHO, assento[3],
                                       chapa=e_disco, sob=sob[3])
    # dos 6 da carcaça do lateral do tornozelo, só os 4 que caem na antepara
    ca_tl, fl_tl = furos_junta(RS00, (x_tl, yq, za), (-1, 0, 0), (0, 0, 1), assento[4],
                               chapa=ESP, sob=sob[4], quais=(0, 3, 4, 5),
                               rebaixo=P.D_CABECA_M3, rebaixo_carcaca=P.D_CABECA_M3)
    ca_tf, fl_tf = furos_junta(RS00, (0, yf, zt), (0, 1, 0), (0, 0, -1), assento[5],
                               chapa=P.ESP_BERCO, sob=sob[5])
    lateral = atuador("Tornozelo, lado", RS00, (x_tl, yq, za), (-1, 0, 0), g,
                      ref=(0, 0, 1), elo_corpo=4, elo_flange=4)
    lateral[1].movida = eixo_manivela
    p += lateral
    p += atuador("Tornozelo, frente", RS00, (0, yf, zt), (0, 1, 0), g,
                 ref=(0, 0, -1), elo_corpo=5, elo_flange=6)

    # elo do quadril: desce por trás, do atuador lateral (na pelve) ao da frente.
    # Abaixo do eixo do quadril ele não passa de 10 mm, para a coxa poder ir
    # para trás sem bater. A chapa de trás leva, dobrando, o peso que desce
    # 5 cm à frente dela: por isso é grossa, para trás, por baixo da almofada
    # branca do quadril. A chapa de lado torce com o momento de lado da perna.
    xh = P.PELVE_X[0] - FOLGA
    e_tras = P.ELO_TRAS
    s = pino(RS06, (x_lado, yq, z_lado), (-1, 0, 0), x_lado - xh)
    s += disco((xh - e_tras, yq, z_lado), (1, 0, 0), 60, e_tras)
    s += caixa((xh - e_tras, xh), (yq - 28, yh + e_disco), (zq - 10, z_lado))
    s += caixa((xh - e_tras, 0), (yh, yh + e_disco), (zq - 10, zq + 47))
    s += disco((0, yh, zq), (0, 1, 0), 94, e_disco)
    # furo central: nele cabe a espiral dos fios que cruzam a junta da frente
    # do quadril, em volta do cubo do suporte do giro. A fita sai por um
    # rasgo estreito, para trás e para baixo, e na borda do disco vira para
    # dentro, rente ao corpo do atuador
    r_esp, (l_rasgo, f_rasgo), ang = P.R_ESPIRAL_PERNA, P.RASGO_ESPIRAL, P.ANG_RASGO_ESPIRAL
    l_can, f_can = P.CANALETA_FIOS
    s -= furo((0, yh, zq), (0, 1, 0), 2 * r_esp)
    s -= radial_y((0, 0, zq), ang, r_esp - 1, 48, l_rasgo, yh + e_disco - f_rasgo, yh + e_disco + 1)
    s -= radial_y((0, 0, zq), ang, RS06.d_corpo / 2, 48, l_can, yh - 1, yh + e_disco + 1)
    # canaleta na face da frente da chapa de trás, do cubo para baixo: por ela
    # descem os fios que cruzam a junta lateral, em espiral, dentro da chapa
    # de trás da pelve
    s -= caixa((xh - f_can, xh + 1), (yq - l_can / 2, yq + l_can / 2),
               (z_lado - P.BAIXO_CANALETA_ELO, z_lado - 17.5))
    s -= fl_ql + ca_qf
    p.append(Peca("Elo do quadril", s, "estrutura", g, chave_massa="coxa",
                  impressa=True, elo=1))

    # As chapas de fora da coxa enchem a casca, de dentro até 1 mm da
    # superfície: por fora a peça tem a forma da casca. É o que dá espessura
    # para o momento de lado sem a coxa alargar.
    z_sh = z_giro - e_giro                 # face de baixo da prateleira do suporte do giro
    z_cx = z_sh - FOLGA                    # face de cima da prateleira da coxa
    y_face = yq + 47.0 - P.PELE_COXA / 2   # face dos discos pretos do quadril e do joelho

    def de_fora(y0, z0, z1, z_disco):
        """Chapa de fora de y0 até a casca, entre duas alturas, mais o disco
        reto de 60 mm em volta do eixo de uma junta."""
        cheio = perfil_coxa().miolo(P.PELE_COXA, z0, z1, passo=8.0)
        return ((cheio & caixa((-28, 28), (y0, 200), (z0, z1)))
                + disco((0, y0, z_disco), (0, 1, 0), 60, y_face - y0))

    # suporte do giro: do atuador da frente ao de giro, que fica dentro da coxa
    s = pino(RS06, (0, yh, zq), (0, 1, 0), y_cq - yh)
    s += de_fora(y_cq, z_sh, zq, zq)
    s += caixa((-28, 28), (y_giro, y_cq + 4), (z_sh, z_giro))
    s += disco((0, y_giro, z_sh), (0, 0, 1), RS00.d_corpo + 4, e_giro)
    s -= furo((0, y_giro, z_giro), (0, 0, 1), RS00.d_flange + 4)
    # canaleta na face de dentro, do cubo para trás: a ponta de dentro da
    # espiral do quadril sai por ela e desce por trás da chapa
    s -= caixa((-31, -17.5), (y_cq - 1, y_cq + f_can), (zq - l_can / 2, zq + l_can / 2))
    s -= fl_qf + ca_giro
    p.append(Peca("Suporte do giro da coxa", s, "estrutura", g, chave_massa="coxa",
                  impressa=True, elo=2))

    # coxa: do atuador de giro ao joelho
    s = pino(RS00, (0, y_giro, z_giro), (0, 0, -1), z_giro - z_cx)
    s += disco((0, y_giro, z_cx - e_giro), (0, 0, 1), 56, e_giro)
    s += caixa((-28, 28), (y_giro, y_cj + 4), (z_cx - e_giro, z_cx))
    s += de_fora(y_cj, zj, z_cx, zj)
    s += pino(RS06, (0, yj, zj), (0, 1, 0), y_cj - yj)
    # canaleta na face de dentro, do cubo do joelho para cima: por ela chega
    # a ponta de dentro da espiral do joelho. O disco da canela a cobre
    s -= caixa((-l_can / 2, l_can / 2), (y_cj - 1, y_cj + f_can),
               (zj + 17.5, zj + P.ALTO_CANALETA_COXA))
    s -= fl_giro + fl_joelho
    p.append(Peca("Coxa", s, "estrutura", g, chave_massa="coxa", impressa=True, elo=3))

    # canela. Do joelho até logo acima do atuador lateral do tornozelo ela é
    # uma chapa do lado de fora. Dali para baixo quem leva a carga é a casca,
    # impressa junto, numa peça só (ver perfil.perfil_canela). Uma antepara
    # atravessada, com o contorno de dentro da casca, segura o atuador pela
    # face e fecha a seção; embaixo dele um piso liga as paredes à haste do
    # tornozelo, que termina no olhal do pino, entre as duas orelhas do berço.
    z_ch = za + RS00.d_corpo / 2 + 1.5
    # atrás, a chapa de fora para em x = -30: mais que isso, ela encosta na
    # casca da coxa com o joelho a 120°
    perfil = Polygon((-30, z_ch), (8, z_ch), (25, z_ch + 30), (25, zj), (-30, zj), align=None)
    # por fora a chapa acaba na face do disco do joelho: dali para fora passam
    # a chapa e a casca da coxa quando o joelho dobra
    y_pl = yj + e_disco
    s = extrude(Plane.XZ.offset(-yf) * perfil, amount=-(y_pl - yf))
    # reforço do pescoço: entre os dois atuadores a chapa de fora tem o dobro
    # da espessura, para dentro, até 1 mm das orelhas do atuador do joelho
    s += (caixa((-30, 25), (yf - ESP, yf), (z_ch, zj - 20))
          - furo((0, yf - ESP / 2, zj), (0, 1, 0), RS06.d_orelhas + 2, ESP + 2))
    # disco preso à carcaça do atuador do joelho. O atuador fica recuado para
    # dentro, e o disco é mais grosso que a chapa nesse tanto: é nele, na
    # linha dos parafusos de baixo, que passa o momento de lado da perna
    s += disco((0, yj, zj), (0, 1, 0), 96, e_disco)
    # furo central com a espiral dos fios do joelho, rasgo de saída da fita e
    # entalhe na borda, como no elo do quadril
    s -= furo((0, yf, zj), (0, 1, 0), 2 * r_esp)
    s -= radial_y((0, 0, zj), ang, r_esp - 1, 49, l_rasgo, yj + e_disco - f_rasgo, yj + e_disco + 1)
    s -= radial_y((0, 0, zj), ang, RS06.d_corpo / 2, 49, l_can, yj - 1, yj + e_disco + 1)
    # a chapa da coxa passa rente à face de fora desse disco. Onde ela varre
    # quando o joelho dobra, a chapa da canela não passa dessa face
    varrido = Circle(49.0)
    for dobra in range(0, 121, 8):
        varrido += Rot(0, 0, dobra) * Pos(0, 200) * Rectangle(59, 400)
    s -= extrude(Plane.XZ.offset(-(yj + e_disco)) * (Pos(0, zj) * varrido), amount=-20)
    z_haste = za - RS00.d_corpo / 2 - 1.0     # 1 mm abaixo do atuador
    z_ant = z_ch + 12                         # alto da antepara: acima disso a casca é cortada
    dentro = perfil_canela().miolo(P.PAREDE_CANELA, z_haste - 6, z_ant)
    # antepara: peça separada, que entra por trás com o atuador já preso nela
    # e é aparafusada em volta
    ant = dentro & caixa((x_tl - ESP, x_tl), (yq - 60, yq + 60), (z_haste, z_ch))
    # acima do atuador ela para na chapa de fora: mais para fora passa a faixa
    # da casca da coxa quando o joelho dobra 120°
    ant += dentro & caixa((x_tl - ESP, x_tl), (yq - 60, y_pl), (z_ch, z_ant))
    # ponte da antepara à chapa de fora
    ant += caixa((x_tl - ESP, x_tl), (yq - 22, y_pl), (z_ch, z_ch + 18))
    # a manivela fica no mesmo plano da antepara, presa direto no flange: a
    # antepara é aberta no meio e do lado de fora, onde ela balança. Dos 6
    # parafusos da carcaça ficam os 4 que não caem nessa abertura
    cantos = [(Pos(yq + rb * math.cos(math.radians(a)), za + rb * math.sin(math.radians(a)))
               * Circle(12.0)).edges() for a in (-22, 0, 22)]
    abertura = make_hull((Pos(yq, za) * Circle(19)).edges() + [e for c in cantos for e in c])
    ant -= extrude(Plane.YZ.offset(x_tl - ESP - 1) * abertura, amount=ESP + 2)
    ant -= s                  # onde encontra a chapa de fora, quem fica é a chapa
    if ca_tl:
        ant -= ca_tl
    p.append(Peca("Antepara da panturrilha", ant, "estrutura", g, chave_massa="canela",
                  impressa=True, elo=4))
    # piso, embaixo do atuador, da antepara para a frente
    s += dentro & caixa((x_tl - ESP, 60), (yq - 60, yq + 60), (z_haste - 6, z_haste))
    # furo do cabo do atuador da frente do tornozelo, do lado de dentro da haste
    xf, yf_, cf, lf = P.FURO_PISO_CANELA
    s -= caixa((xf - cf / 2, xf + cf / 2), (yf_ - lf / 2, yf_ + lf / 2), (z_haste - 7, z_haste + 1))
    # haste do tornozelo: maciça, de 32 x 24 mm, passa entre as orelhas do
    # berço; 18 mm acima do pino, onde as orelhas não chegam mais, ela abre
    # para trás até a antepara
    haste = Polygon((-16, zp), (16, zp), (16, zp + 24), (10, z_haste), (x_tl - ESP, z_haste),
                    (-16, zp + 18), align=None)
    s += extrude(Plane.XZ.offset(-(yq - 12)) * haste, amount=-24)
    # olhal: entre ele e cada orelha ficam 2 mm, que é a aba da bucha de bronze
    s += colocar(Cylinder(11.0, 2 * (x_or - 2.0)), (0, yq, zp), (1, 0, 0))
    s -= furo((0, yq, zp), (1, 0, 0), d_pino + 0.6)
    s -= ca_joelho
    p.append(Peca("Canela", s, "estrutura", g, chave_massa="canela", impressa=True, elo=4))

    # manivela: presa no flange do atuador lateral, com o furo da biela a rb
    # do eixo, para o lado de fora
    desenho = make_hull((Pos(yq, za) * Circle(18)).edges()
                        + (Pos(yq + rb, za) * Circle(11.0)).edges())
    s = extrude(Plane.YZ.offset(x_tl - ESP) * desenho, amount=ESP - RS00.h_flange)
    s -= fl_tl
    p.append(Peca("Manivela do tornozelo", s, "estrutura", g, chave_massa="canela",
                  impressa=True, elo=4, movida=eixo_manivela))

    # biela: haste com um terminal rotular em cada ponta, atrás da manivela e
    # da orelha de trás do berço. Fica de pé, por fora e por trás da canela
    x_b = x_tl - ESP - 4.0    # meio das rótulas (8 mm de largura), encostadas nas duas peças
    s = Pos(x_b, yq + rb, (za + zp) / 2) * Cylinder(3.0, za - zp)
    for z in (za, zp):
        s += colocar(Cylinder(9.0, 6.0), (x_b, yq + rb, z), (1, 0, 0))     # cabeça do terminal
        s += colocar(Cylinder(4.0, 7.6), (x_b, yq + rb, z), (1, 0, 0))     # rótula
    p.append(Peca("Biela do tornozelo", s, "estrutura", g, massa=P.dim.MASSA["biela"], elo=4,
                  movida=(4, (0, yq, za), (1, 0, 0), (x_b, yq + rb, za))))

    # berço do tornozelo: segura o atuador da frente pela face, do lado de
    # fora, e tem duas orelhas, uma na frente e outra atrás desse atuador, que
    # sobem até o pino. A de trás leva a ponta de baixo da biela, encostada
    # nela, e por isso é mais grossa
    x_tras = -x_or - esp_tras
    chapa = make_hull((Pos(0, zt) * Circle(RS00.d_corpo / 2 + 2)).edges()
                      + (Pos((x_tras + x_or + ESP) / 2, zp - 14)
                         * Rectangle(x_or + ESP - x_tras, 16)).edges())
    s = extrude(Plane.XZ.offset(-yf) * chapa, amount=-P.ESP_BERCO)
    s -= furo((0, yf, zt), (0, 1, 0), RS00.d_flange + 2)
    orelha = make_hull((Pos(yq, zp) * Circle(15)).edges()
                       + (Pos(yq + rb, zp) * Circle(8.5)).edges()
                       + (Pos(yf + (P.ESP_BERCO - ESP) / 2, zp - 14)
                          * Rectangle(ESP + P.ESP_BERCO, 16)).edges())
    s += extrude(Plane.YZ.offset(x_or) * orelha, amount=ESP)
    s += extrude(Plane.YZ.offset(x_tras) * orelha, amount=esp_tras)
    s -= furo((0, yq, zp), (1, 0, 0), d_pino + 0.4, 90)
    s -= furo((x_tras + esp_tras / 2, yq + rb, zp), (1, 0, 0), 5.2, esp_tras + 2)
    s -= ca_tf
    p.append(Peca("Berço do tornozelo", s, "estrutura", g, chave_massa="canela",
                  impressa=True, elo=5))

    # pino: parafuso M8 x 75 de haste lisa, com a cabeça na frente, arruelas e
    # porca autotravante atrás. Gira em duas buchas de bronze com aba,
    # prensadas no olhal da canela (não desenhadas; a massa delas está aqui)
    x_cab = x_or + ESP + 1.6
    s = colocar(Cylinder(d_pino / 2, 75.0, align=BAIXO), (x_cab, yq, zp), (-1, 0, 0))
    s += colocar(Cylinder(7.0, 5.3, align=BAIXO), (x_cab, yq, zp), (1, 0, 0))
    s += colocar(Cylinder(8.0, 1.6, align=BAIXO), (x_or + ESP, yq, zp), (1, 0, 0))
    s += colocar(Cylinder(8.0, 1.6, align=BAIXO), (x_tras, yq, zp), (-1, 0, 0))
    s += colocar(Cylinder(7.0, 8.0, align=BAIXO), (x_tras - 1.6, yq, zp), (-1, 0, 0))
    p.append(Peca("Pino do tornozelo", s, "estrutura", g,
                  massa=P.dim.MASSA["pino_tornozelo"], elo=5))

    # pé: a chapa de baixo e o suporte, uma peça em L aparafusada nela. O
    # suporte tem uma aba deitada sobre a chapa do pé, embaixo do atuador da
    # frente, e uma chapa em pé, por fora do berço, presa ao flange desse
    # atuador. São duas peças para cada uma ser impressa com as camadas no
    # sentido do esforço
    p.append(Peca("Sola", extrude(contorno_pe(), 3), "borracha", g,
                  chave_massa="pe", elo=6))
    p.append(Peca("Pé", Pos(0, 0, 3) * extrude(contorno_pe(), 6), "casca", g,
                  chave_massa="pe", impressa=True, elo=6))
    esp_sup = 10.0
    em_pe = make_hull((Pos(0, zt) * Circle(26)).edges()
                      + (Pos(0, 14) * Rectangle(56, 10)).edges())
    s = extrude(Plane.XZ.offset(-y_fora) * em_pe, amount=-esp_sup)
    s += caixa((-28, 28), (yq - 5, y_fora + esp_sup), (9, 15))
    s += pino(RS00, (0, yf, zt), (0, 1, 0), y_fora - yf)
    s -= fl_tf
    p.append(Peca("Suporte do pé", s, "estrutura", g, chave_massa="pe", impressa=True, elo=6))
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
# Pendurado reto (zero das juntas), o cotovelo entra na casca da pelve; o braço
# fica livre a partir de 2° de abertura. Ele descansa um pouco aberto e com o
# cotovelo dobrado, como na imagem de referência; ali a menor folga para a
# pelve é de 13 mm.
REPOUSO_BRACO = (0, 6, 0, 12)
# limites das juntas, na mesma ordem (graus)
LIMITES_BRACO = [(-180, 60), (2, 110), (-90, 90), (0, 120)]
DESVIO_COTOVELO = P.DESVIO_COTOVELO


def _setor(raio, ang0, ang1, passos=24):
    """Fatia de círculo no plano do desenho, de ang0 a ang1 graus."""
    pts = [(0, 0)]
    for i in range(passos + 1):
        ang = math.radians(ang0 + (ang1 - ang0) * i / passos)
        pts.append((raio * math.cos(ang), raio * math.sin(ang)))
    return Polygon(*pts, align=None)


def _oco_antebraco(casca, parede, z0, z1, extra, passo=8.0):
    """Oco da calha do antebraço entre duas alturas: a casca encolhida de
    `parede` em toda a volta e, do lado de fora, mais um tanto que cresce de
    zero, embaixo, até `extra`, em cima."""
    partes = max(1, round((z1 - z0) / passo))
    faces = []
    for i in range(partes + 1):
        f = i / partes
        cx, cy, ax, ay, n = casca.em(z0 + (z1 - z0) * f)
        faces.append(secao(z0 + (z1 - z0) * f, cx, cy - extra * f / 2, ax - parede,
                           ay - parede - extra * f / 2, n))
    return loft(faces)


def eixo_dos_dedos(z_palma):
    """Altura do eixo em que os dedos giram: o servo da mão fica de pé, com a
    ponta de cima encostada no teto da palma."""
    return z_palma - P.TETO_PALMA - 0.1 - (STS3215.comprimento / 2 + STS3215.eixo_do_centro)


def mao(ys, z_palma, z_prato, g):
    """Mão esquerda, com a palma virada para a coxa. É uma garra com forma de
    mão: os quatro dedos são uma peça só e fecham juntos, girando em volta do
    eixo do servo, contra um polegar fixo. Sai desenhada com os dedos para
    baixo, no meio do curso."""
    sv = STS3215
    z_eixo = eixo_dos_dedos(z_palma)
    x_face = sv.altura / 2                         # face de saída do servo, na frente
    x_palma = x_face + sv.assento                  # meia largura da palma na altura dos nós
    x_braco = x_palma + 0.3                        # face de dentro de cada braço do pente
    x_fora = x_braco + P.BRACO_PENTE
    r_braco, r_palma = P.DISCO_PENTE / 2, P.RAIO_PALMA
    r0 = r_palma + 0.8                             # a barra do pente passa por baixo da palma
    r1 = r0 + P.BARRA_PENTE[0]
    z_alto = z_eixo + r_braco + 1.0                # daqui para cima a palma tem a largura toda
    centro = Pos(ys, z_eixo)
    p = []

    # palma: em cima, um bloco da largura da mão; na altura dos nós ela é
    # mais estreita, para os braços do pente passarem por fora, e redonda
    # embaixo, em volta do eixo
    mx, my = P.MEIA_PALMA
    s = caixa((-mx, mx), (ys - my, ys + my), (z_alto, z_palma), raio=7, so_vertical=False)
    nos = (Pos(0, (z_alto + 8 - z_eixo) / 2) * Rectangle(2 * my, z_alto + 8 - z_eixo)
           + (Circle(r_palma) & Rectangle(2 * my, 4 * r_palma)))
    s += _perfil_yz(-x_palma, x_palma, centro * nos)
    z_bolso = (z_eixo - sv.comprimento / 2 + sv.eixo_do_centro - 0.3, z_palma - P.TETO_PALMA)
    bolso = caixa((-x_face - 0.3, x_face + 0.3),
                  (ys - sv.largura / 2 - 0.3, ys + sv.largura / 2 + 0.3), z_bolso)
    # o servo entra pelas costas da mão, e uma tampa fecha
    costas = caixa((-x_face - 0.3, x_face + 0.3), (ys + sv.largura / 2 + 0.3, ys + 30), z_bolso)
    # cabo do servo dos dedos. O servo entra já com o plugue ligado, no
    # conector do lado da coxa. Um rebaixo na parede de trás, aberto para as
    # costas, dá lugar ao plugue e à curva dos fios; a tampa fecha a ponta
    # dele. Dali os fios sobem ao lado do ressalto de baixo do servo, num
    # canal raso, e atravessam o teto por uma passagem do tamanho do plugue,
    # encostada na parede do lado da coxa
    x_parede, y_parede = -x_face - 0.3, ys - sv.largura / 2 - 0.3
    fundo, abaixo, acima = P.REBAIXO_PLUGUE_MAO
    z_rebaixo = (z_eixo + sv.conectores[0] - abaixo, z_eixo + sv.conectores[1] + acima)
    rebaixo = caixa((x_parede - fundo, x_parede + 0.1), (y_parede, ys + 30), z_rebaixo)
    costas += rebaixo & caixa((-100, 100), (ys + sv.largura / 2 + 0.3, ys + 30), (0, 900))
    fundo_canal, largura_canal = P.CANAL_CABO_MAO
    canal = caixa((x_parede - fundo_canal, x_parede + 0.1), (y_parede, y_parede + largura_canal),
                  (z_rebaixo[1] - 0.1, z_bolso[1] + 0.1))
    comprimento_passagem, largura_passagem = P.PASSAGEM_TETO_MAO
    passagem = caixa((x_parede - fundo_canal, x_parede - fundo_canal + comprimento_passagem),
                     (y_parede, y_parede + largura_passagem), (z_bolso[1] - 0.1, z_palma + 1))
    tampa = s & costas
    s = s - bolso - costas - rebaixo - canal
    # janelas dos dois discos do servo, o de saída e o de trás: é por elas
    # que os braços do pente chegam aos discos
    for lado in (1, -1):
        s -= furo((lado * x_face, ys, z_eixo), (1, 0, 0), sv.d_disco + 1.0, 2 * sv.assento + 2)
    # rasgos por onde o eixo de saída e o pino de trás passam quando o servo
    # entra pelas costas
    s -= caixa((x_face - 0.3, x_palma + 1), (ys, ys + my + 1), (z_eixo - 5, z_eixo + 5))
    s -= caixa((-x_face - 1.3, -x_face + 0.3), (ys, ys + my + 1), (z_eixo - 4, z_eixo + 4))
    # o corpo do servo é preso na parede da frente por quatro parafusos de
    # 2 mm, que entram pelo lado de fora: os dois de baixo ficam sob o braço
    # do pente e têm a cabeça embutida. Em volta de cada furo, um pilar
    # atravessa a folga do bolso e encosta na carcaça
    eixo_servo = ((x_face, ys, z_eixo), (1, 0, 0), (0, 0, -1))
    for f in no_servo(*eixo_servo, pilares_do_servo(-sv.apoio_cima, 0.3)):
        s += f & bolso
    furos_corpo = no_servo(*eixo_servo, furos_da_carcaca(-sv.apoio_cima, 30.0))
    s -= furos_corpo
    # batente, quase do diâmetro do prato do punho: é o que apoia no piso do
    # antebraço por baixo. Pescoço: passa pelo furo do piso e é preso no prato
    s += disco((0, ys, z_palma - P.TETO_PALMA), (0, 0, 1), P.BATENTE_MAO, P.TETO_PALMA)
    s += disco((0, ys, z_palma - 1), (0, 0, 1), P.D_PESCOCO_MAO, z_prato - z_palma + 1)
    # os quatro parafusos do punho sobem de dentro do bolso, pelo teto e pelo
    # pescoço, até o disco do servo do punho
    s -= furos_punho(ys, z_palma, z_prato)[0]
    # passagem do cabo no teto e rasgo no pescoço, por onde ele sobe até o
    # prato do punho; o rasgo começa dentro do teto, onde encontra a passagem
    s -= passagem
    s -= rasgo_cabo_punho(ys, z_palma - P.TETO_PALMA + 2.0, z_prato + 1.0,
                          P.D_PESCOCO_MAO / 2 + 3.0)
    p.append(Peca("Palma", s, "casca", g, chave_massa="garra", impressa=True, elo=4))
    p.append(Peca("Tampa da palma", tampa, "casca", g, chave_massa="garra", impressa=True, elo=4))
    p += servo("Servo da garra", *eixo_servo[:2], g, ref=eixo_servo[2], elo=4, tras=True,
               plugues=(-1,))

    # pente: dois braços, a barra e os quatro dedos
    # nem os braços nem a barra passam da face dos dedos do lado do polegar:
    # quem encosta nele são os dedos
    meio = P.DEDO[1] / 2
    frente = math.degrees(math.asin(meio / r0))
    tras = meio + 4.0
    braco_ = Circle(r_braco) + ((Pos((tras - meio) / 2, -r1 / 2) * Rectangle(meio + tras, r1))
                                & Circle(r1))
    barra = _setor(r1, 270 - frente, 270 + P.BARRA_PENTE[1]) - Circle(r0)
    s = (_perfil_yz(x_braco, x_fora, centro * braco_) + _perfil_yz(-x_fora, -x_braco, centro * braco_)
         + _perfil_yz(-x_fora, x_fora, centro * barra))
    # cada braço chega ao disco dele por um ressalto, que passa pela janela
    # da palma: o da frente, no disco de saída; o de trás, no disco de trás,
    # que gira solto no mesmo eixo. Cada um leva quatro M3 e o furo do centro
    x_disco = x_face + sv.h_disco                              # face do disco de saída
    x_tras = -x_face - sv.passa_disco_tras                     # face do disco de trás
    s += disco((x_disco, ys, z_eixo), (1, 0, 0), sv.d_disco, x_braco - x_disco)
    s += disco((-x_braco, ys, z_eixo), (1, 0, 0), sv.d_disco, x_braco + x_tras)
    s -= no_servo(*eixo_servo, furos_do_disco(sv.h_disco, sv.h_disco + P.SOB_CABECA_DISCO, 40.0))
    z_tras = -sv.altura - sv.passa_disco_tras
    s -= no_servo(*eixo_servo, furos_do_disco(z_tras, z_tras - P.SOB_CABECA_DISCO_TRAS, -80.0))
    largura, vao, dobra = P.DEDO[0], P.VAO_DEDOS, P.DOBRA_DEDOS
    z_no = z_eixo - P.NO_DEDO                                   # nó do meio de cada dedo
    for i, ponta in enumerate(P.PONTAS_DEDOS):                  # do indicador ao mínimo
        x1 = 24.4 - i * (largura + vao)
        x0 = x1 - largura
        s += caixa((x0, x1), (ys - meio, ys + meio), (z_no - 1, z_eixo - r0 - 2), raio=3.5,
                   so_vertical=False)
        f = caixa((x0, x1), (ys - meio, ys + meio), (z_no - ponta, z_no + 1), raio=3.5,
                  so_vertical=False)
        s += f.rotate(Axis((0, ys, z_no), (1, 0, 0)), -dobra)   # ponta para o lado do polegar
    p.append(Peca("Dedos", s, "estrutura", g, chave_massa="garra", impressa=True, elo=4))

    # polegar: nasce num reforço da palma do lado da coxa e desce quase
    # paralelo aos dedos, na frente do indicador e do médio. É a garra fixa
    # da pinça: os dedos fecham até encostar nele
    m = P.LADO_POLEGAR / 2
    s = caixa((-m, m), (-m, m), (-P.POLEGAR[0], 0), raio=4, so_vertical=False)
    s = (Pos(x_palma - m, ys - P.RAIZ_POLEGAR[0], z_eixo + P.RAIZ_POLEGAR[1])
         * s.rotate(Axis.X, -P.POLEGAR[1]))
    s += caixa((2, x_palma), (ys - my - P.BASE_POLEGAR[0], ys - my + 2),
               (z_eixo - P.BASE_POLEGAR[1], z_palma - 3), raio=2, so_vertical=False)
    s -= bolso
    s -= furos_corpo
    # a raiz dele chega à janela do disco de saída: fica com a mesma folga
    s -= furo((x_face, ys, z_eixo), (1, 0, 0), sv.d_disco + 1.0, 2 * sv.assento + 2)
    p.append(Peca("Polegar", s, "estrutura", g, chave_massa="garra", impressa=True, elo=4))
    return p


def braco():
    """Braço esquerdo (Y positivo), pendurado reto, que é o zero das juntas.
    O direito sai por espelhamento."""
    g = "braco_e"
    a = RS00
    ys = P.Y_OMBRO
    zs, zc, zp = P.Z_OMBRO, P.Z_COTOVELO, P.Z_PUNHO
    comp = a.l_corpo + a.l_tampa          # da face de fixação ao fundo da tampa
    raio = a.d_corpo / 2
    d_chapa = a.d_corpo + 4               # disco de chapa em volta de cada atuador
    y_op = P.TRONCO_LARGURA / 2 - ESP     # face do atuador da frente do ombro
    x_ol = -comp / 2                      # face do atuador lateral do ombro (saída para trás)
    # face do atuador de giro do braço (saída para baixo); os 16 mm acima dele
    # são para o plugue do atuador lateral do ombro, que aponta para baixo
    z_gb = z_giro_braco()
    pele = P.PELE_COXA
    # face do atuador do cotovelo. O conjunto do cotovelo (atuador, chapa do
    # garfo e chapa do antebraço) fica centrado embaixo do braço, e não só o
    # atuador: assim ele não sobra para fora
    y_cot = ys + comp / 2 - DESVIO_COTOVELO

    p = []
    # parafusos de cada junta: os da carcaça saem da peça em que o corpo do
    # atuador é preso, e os do flange, da peça que ele move
    assento = P.ASSENTO_FLANGE_BRACO
    _, fl_frente = furos_junta(a, (0, y_op, zs), (0, 1, 0), (-1, 0, 0), assento[0])
    ca_lado, fl_lado = furos_junta(a, (x_ol, ys, zs), (-1, 0, 0), (0, 0, -1), assento[1])
    ca_giro, fl_giro = furos_junta(a, (0, ys, z_gb), (0, 0, -1), (-1, 0, 0), assento[2])
    ang_plugue = math.radians(P.PLUGUE_COTOVELO)
    ref_cot = (-math.sin(ang_plugue), 0, math.cos(ang_plugue))
    ca_cot, fl_cot = furos_junta(a, (0, y_cot, zc), (0, 1, 0), ref_cot, assento[3])
    # plugues: o da frente do ombro para trás (para cima ele ficaria no lugar da
    # gola do pescoço), o do ombro lateral para baixo, o do giro para trás e o
    # do cotovelo para cima e para trás, dentro da cotoveleira: reto para cima
    # é por onde o cabo passa do braço para o garfo
    p += atuador("Ombro, frente", a, (0, y_op, zs), (0, 1, 0), g, ref=(-1, 0, 0),
                 elo_corpo=0, elo_flange=1)
    p += atuador("Ombro, lado", a, (x_ol, ys, zs), (-1, 0, 0), g, ref=(0, 0, -1),
                 elo_corpo=1, elo_flange=2)
    p += atuador("Giro do braço", a, (0, ys, z_gb), (0, 0, -1), g, ref=(-1, 0, 0),
                 elo_corpo=2, elo_flange=3)
    p += atuador("Cotovelo", a, (0, y_cot, zc), (0, 1, 0), g, ref=ref_cot,
                 elo_corpo=3, elo_flange=4)

    # suporte do ombro: do atuador da frente para o lateral. Atrás, o disco em
    # que o atuador lateral é preso pela face. Do lado do tronco, uma sela: ela
    # enche o espaço entre o tronco e o corpo do atuador, que é redondo, e fica
    # mais grossa acima e abaixo do eixo. É ela que leva o torque de abrir o
    # braço do disco de trás até o cubo do atuador da frente
    # entre o peito e a sela fica o colar, que é a caixa da espiral do cabo.
    # O cubo atravessa o colar; a aba fecha a caixa do lado do braço
    ya = P.TRONCO_LARGURA / 2 + FOLGA + P.COLAR_OMBRO
    s = pino(a, (0, y_op, zs), (0, 1, 0), ya - y_op)
    s += disco((0, ya - P.ABA_COLAR, zs), (0, 1, 0), 2 * P.R_COLAR_OMBRO - 1.0, P.ABA_COLAR)
    r_aba, ang_aba, e_aba, l_aba = P.RASGO_ABA
    rasgo_aba = (Pos(0, ya - P.ABA_COLAR / 2, zs) * Rot(0, -ang_aba, 0) * Pos(r_aba, 0, 0)
                 * Box(e_aba, P.ABA_COLAR + 2.0, l_aba))
    fatia = ((Pos(ys, zs) * _setor(90.0, *P.SELA_OMBRO))
             & (Pos((ya + ys) / 2, zs) * Rectangle(ys - ya, 200)))
    tras = Plane.YZ.offset(x_ol - ESP)
    s += extrude(tras * (fatia + Pos(ys, zs) * Circle(P.RAIO_LUVA)), amount=ESP)
    s += extrude(tras * (fatia - Pos(ys, zs) * Circle(raio + P.FOLGA_SELA)),
                 amount=P.X_SELA - (x_ol - ESP))
    # luva em volta do corpo do atuador lateral. Preso só pela face, o atuador
    # dobraria o disco de trás quando o braço é forçado de lado; com a luva,
    # o corpo dele apoia na ponta dela, que trabalha como uma cinta. A luva
    # para antes do plugue do atuador, que entra pela frente
    anel = Circle(P.RAIO_LUVA) - Circle(raio + P.FOLGA_SELA)
    s += extrude(Plane.YZ.offset(x_ol) * (Pos(ys, zs) * anel), amount=P.X_LUVA - x_ol)
    # saída da fita de cabos: o rasgo na aba, encostado no cubo, e o canto de
    # baixo da ponta da frente da sela, onde os fios se juntam e descem para
    # baixo do atuador
    s -= rasgo_aba
    s -= caixa((P.X_LUVA + 0.5, P.X_SELA + 1), (ya, ys), (zs - 40, zs + 1.0))
    # lingueta: a luva continua para a frente numa faixa estreita, ao lado do
    # plugue, onde o cabo é preso por uma abraçadeira antes de passar para o braço
    l0, l1, l_ling = P.LINGUETA_LUVA
    s += extrude(Plane.YZ.offset(P.X_LUVA) * (Pos(ys, zs) * (anel & _setor(60.0, l0, l1))),
                 amount=l_ling)
    s -= furo((x_ol, ys, zs), (1, 0, 0), a.d_flange + 2)
    s -= fl_frente + ca_lado
    p.append(Peca("Suporte do ombro", s, "estrutura", g, chave_massa="braco",
                  impressa=True, elo=1))

    # braço: do atuador lateral do ombro para o de giro. Uma coluna atrás, que
    # enche a casca do disco do suporte do ombro para trás; um piso embaixo,
    # com o contorno de dentro da casca, onde o atuador de giro é preso pela
    # face; e um encosto, que é a coluna avançando até o corpo desse atuador
    xb = x_ol - ESP - FOLGA - 2
    z_chao, z_alto = z_gb - ESP, zs + P.ALTO_BRACO
    dentro = perfil_braco().miolo(pele, z_chao, z_alto, passo=8.0)
    s = pino(a, (x_ol, ys, zs), (-1, 0, 0), x_ol - xb)
    s += dentro & caixa((-200, xb), (ys - 100, ys + 100), (z_chao - 1, z_alto + 1))
    s += dentro & caixa((-200, 200), (ys - 100, ys + 100), (z_chao - 1, z_gb))
    # encosto: atrás do atuador de giro a coluna avança até o corpo dele
    z_encosto = z_gb + comp + 1.0
    encosto = dentro & caixa((-200, -P.ENCOSTO_BRACO), (ys - 100, ys + 100), (z_gb - 1, z_encosto))
    s += encosto - disco((0, ys, z_gb), (0, 0, 1), 2 * (raio + P.FOLGA_SELA), comp + 4)
    s -= furo((0, ys, z_gb), (0, 0, 1), a.d_flange + 2)
    # bolso na coluna para o plugue do atuador de giro, e canal no encosto por
    # onde o plugue passa quando o atuador entra. O canal é aberto para cima:
    # o cabo sobe por ele e segue por cima do atuador de giro
    z_plugue = z_gb + comp - 6.5
    s -= caixa((xb - P.BOLSO_PLUGUE, xb + 1), (ys - 11, ys + 11), (z_plugue - 6, z_encosto))
    s -= caixa((xb, 1 - P.ENCOSTO_BRACO), (ys - 11, ys + 11), (z_plugue - 6, z_encosto + 1))
    # rasgo no piso, do lado do tronco, entre dois parafusos da carcaça: os
    # fios descem por fora do atuador de giro, entram no rasgo por baixo da
    # borda dele e saem para o garfo do cotovelo
    meia_rasgo, r_rasgo = P.RASGO_PISO
    s -= caixa((-meia_rasgo, meia_rasgo), (ys - 40, ys - r_rasgo), (z_chao - 1, z_gb + 1))
    s -= fl_lado + ca_giro
    p.append(Peca("Braço", s, "estrutura", g, chave_massa="braco", impressa=True, elo=2))

    # garfo do cotovelo: do giro do braço para o cotovelo
    zg = z_gb - ESP - FOLGA
    # o teto tem o contorno de dentro da gola do braço, do cubo para fora. A
    # chapa de lado vai dele até o eixo do cotovelo, e para trás até a casca,
    # por dentro da cotoveleira; na frente ela para onde o antebraço passa
    # quando dobra
    gola = perfil_gola_braco()
    s = pino(a, (0, ys, z_gb), (0, 0, -1), z_gb - zg)
    cx, cy, ax, ay, n = gola.em(zg - ESP)
    teto = extrude(secao(zg - ESP, cx, cy, ax - pele, ay - pele, n), amount=ESP, dir=(0, 0, 1))
    # o teto só existe do eixo para o lado de fora, que é onde fica a chapa
    # de lado, e num disco em volta do cubo. A metade do lado do tronco é a
    # faixa que o cabo varre quando o braço gira 90° para cada lado
    y_teto, r_teto = P.CORTE_TETO_GARFO
    s += teto & (caixa((-200, 200), (ys + y_teto, ys + 100), (zg - ESP - 1, zg + 1))
                 + disco((0, ys, zg - ESP), (0, 0, 1), 2 * r_teto, ESP))
    s += (gola.miolo(pele, zc, zg - ESP, passo=8.0)
          & caixa((-200, P.FRENTE_GARFO), (y_cot, y_cot + ESP), (zc, zg)))
    s += disco((0, y_cot, zc), (0, 1, 0), d_chapa)
    s -= furo((0, y_cot, zc), (0, 1, 0), a.d_flange + 2)
    # cunha no canto de dentro, entre o teto e a chapa, por cima do atuador
    fundo, frente = P.CUNHA_GARFO
    cunha = (gola.miolo(pele, zc + 16, zg - ESP, passo=8.0)
             & caixa((-200, frente), (y_cot - fundo, y_cot), (zc + 16, zg - ESP)))
    # canaleta do cabo: vem de trás, paralela à chapa, faz a curva e acaba
    # virada para o lado do tronco, na borda da cunha. Dali o cabo fica
    # solto, por baixo do cubo, e gira em volta do eixo
    larg, r_curva, y_reta, alto_can = P.CANALETA_CUNHA
    z_can = (zc + 15, zg - ESP + 1)
    canaleta = caixa((-200, -r_curva), (ys + y_reta - larg / 2, ys + y_reta + larg / 2), z_can)
    curva = (Circle(r_curva + larg / 2) - Circle(r_curva - larg / 2)) & _setor(40.0, 0, 90)
    canaleta += extrude(Plane.XY.offset(z_can[0]) * Pos(-r_curva, ys + y_reta - r_curva) * curva,
                        amount=z_can[1] - z_can[0])
    canaleta += caixa((-larg / 2, larg / 2), (ys + y_cot - ys - fundo - 1, ys + y_reta - r_curva),
                      z_can)
    # boca alargada, para os fios não dobrarem na quina quando o braço gira
    canaleta += caixa((-larg / 2 - P.BOCA_CANALETA, larg / 2 + P.BOCA_CANALETA),
                      (y_cot - fundo - 1, y_cot - fundo + 2.0), z_can)
    # abertura de lado, na direção do plugue, por onde o cabo do atuador do
    # cotovelo sai da canaleta e segue rente ao corpo dele até o plugue
    x_deriva = -(raio + 0.5 + alto_can / 2) * math.sin(math.radians(P.PLUGUE_COTOVELO))
    canaleta += caixa((x_deriva - P.DERIVA_CUNHA / 2, x_deriva + P.DERIVA_CUNHA / 2),
                      (y_cot - fundo - 1, ys + y_reta), z_can)
    # só até a altura do túnel, medida do corpo do atuador do cotovelo
    cunha -= canaleta & furo((0, ys, zc), (0, 1, 0), 2 * (raio + 0.5 + alto_can), 200.0)
    s += cunha - furo((0, ys, zc), (0, 1, 0), 2 * raio + 1.0, 200.0)
    s -= fl_giro + ca_cot
    p.append(Peca("Garfo do cotovelo", s, "estrutura", g, chave_massa="braco",
                  impressa=True, elo=3))

    # antebraço: disco e chapa de fora no cotovelo, e o corpo, que é uma calha
    # oca com o servo do punho dentro
    yab = y_cot + ESP + FOLGA
    # alturas do punho, de baixo para cima: palma, piso da calha, prato, disco
    # do servo e servo
    z_palma = zp + P.Z_PALMA
    z_piso = z_palma + 0.3
    z_prato = z_piso + P.PISO_PUNHO + P.FOLGA_PUNHO
    z_servo = z_prato + P.PRATO_PUNHO[1] + STS3215.h_disco
    z_teto = zc - P.ALTO_ANTEBRACO
    s = pino(a, (0, y_cot, zc), (0, 1, 0), yab - y_cot)
    s += disco((0, yab, zc), (0, 1, 0), P.D_DISCO_ANTEBRACO)
    # a chapa de fora só desce 40 mm do eixo; dali uma ombreira volta para o
    # centro, e o resto do antebraço fica na linha do braço e pode ser fino
    meia = P.MEIA_CHAPA_ANTEBRACO
    # o canto de baixo da frente é chanfrado: com o cotovelo dobrado 120° ele
    # passaria do fundo do braço, que fica 36,5 mm acima do eixo
    dobra_graus = LIMITES_BRACO[3][1]
    dobra = math.radians(dobra_graus)
    z_chanfro = (meia * math.sin(dobra) - P.FUNDO_DO_BRACO) / -math.cos(dobra)
    x_chanfro = (P.FUNDO_DO_BRACO + 40 * math.cos(dobra)) / math.sin(dobra)
    chapa = Polygon((-meia, zc - 40), (x_chanfro, zc - 40), (meia, zc + z_chanfro), (meia, zc),
                    (-meia, zc), align=None)
    s += _perfil_xz(yab, yab + ESP, chapa)
    # ombreira: da chapa de fora para o teto da calha
    s += caixa((-20, 12), (ys + 17, yab + ESP), (z_teto - P.TETO_ANTEBRACO, zc - 36))
    # o corpo para 60 mm abaixo do eixo do cotovelo: mais alto, o canto da
    # frente dele bate no fundo do braço com o cotovelo perto de 115°. Onde o
    # fundo do braço passa com o cotovelo a 120°, ele é cortado
    fundo_do_braco = _perfil_xz(ys - 100, ys + 100, Pos(0, zc) * Rot(0, 0, -dobra_graus) * (
        Pos((38 - 300) / 2, (P.FUNDO_DO_BRACO + 400) / 2)
        * Rectangle(338, 400 - P.FUNDO_DO_BRACO)))
    casca = perfil_antebraco()
    t = P.PAREDE_ANTEBRACO
    sv = STS3215
    z_oco = (z_piso + P.PISO_PUNHO, z_teto - P.TETO_ANTEBRACO)
    z_travessa = z_servo + sv.altura + 0.3
    z_colar = z_travessa - P.COLAR_PUNHO
    fora = casca.miolo(pele, z_piso, z_teto, passo=8.0)
    # do colar de cima do servo até o teto a parede de fora engrossa, da
    # espessura da calha até a da chapa de fora: é a chapa continuando para
    # dentro da calha. A força de lado na mão passa da chapa para a calha
    # por ela, apoiada no teto e no colar
    # (os dois ocos se encontram dentro do colar, longe das faces dele)
    oco = (casca.miolo(pele + t, z_oco[0], z_colar + 3, passo=8.0)
           + _oco_antebraco(casca, pele + t, z_colar + 2, z_oco[1], ESP - t))
    tubo = fora - oco
    # a calha abre para o lado do tronco do alto do prato do punho para cima;
    # abaixo disso a parede dá a volta inteira, como uma aba em volta do piso
    y_tampa = ys - P.CORTE_TAMPA_ANTEBRACO
    z_abre = z_prato + P.PRATO_PUNHO[1] - 0.2
    lado_tronco = caixa((-200, 200), (ys - 100, y_tampa), (z_abre, z_oco[1]))
    calha = tubo - lado_tronco
    # a chapa de fora desce até a calha, por dentro da casca
    calha += (caixa((-meia, meia), (yab, yab + ESP), (z_teto - 2, zc - 39.5))
              & casca.miolo(pele, z_teto - 3, zc - 39, passo=8.0))
    # o servo fica entre uma prateleira, embaixo da metade de trás dele, e uma
    # travessa, em cima; dois colares, um em cada ponta, seguram os lados dele
    r_prato = P.PRATO_PUNHO[0] / 2
    meio = caixa((-200, 200), (y_tampa, ys + 100), (z_piso, z_teto))
    # (ela começa 2,5 mm atrás do prato: é por ali que o cabo do servo dos
    # dedos passa quando enrola na borda dele)
    calha += fora & meio & caixa((-200, -(r_prato + 2.5)), (ys - 100, ys + 100),
                                 (z_servo - P.PRATELEIRA_PUNHO, z_servo))
    calha += fora & meio & caixa((-200, 200), (ys - 100, ys + 100),
                                 (z_servo, z_servo + P.COLAR_PUNHO))
    calha += fora & meio & caixa((-200, 200), (ys - 100, ys + 100),
                                 (z_colar, z_travessa + P.TRAVESSA_PUNHO))
    calha -= fundo_do_braco
    # bolso do servo, aberto para o lado do tronco, por onde ele entra
    calha -= caixa((-sv.eixo_do_centro - sv.comprimento / 2 - 0.3,
                    -sv.eixo_do_centro + sv.comprimento / 2 + 0.3),
                   (ys - 100, ys + sv.largura / 2 + 0.3), (z_servo, z_travessa))
    # furo do pescoço da mão no piso, e passagens dos cabos: nos colares e na
    # travessa, à frente do servo, e no teto
    calha -= furo((0, ys, z_piso), (0, 0, 1), P.D_PESCOCO_MAO + 2 * P.FOLGA_PUNHO, 4 * P.PISO_PUNHO)
    calha -= caixa((14, 26), (ys - 8, ys + 8), (z_servo - 1, z_travessa + P.TRAVESSA_PUNHO + 1))
    calha -= furo((-12, ys, z_teto), (0, 0, 1), 12.0, 4 * P.TETO_ANTEBRACO)
    # o servo é preso na prateleira por dois parafusos de 2 mm, nos furos de
    # trás da tampa de cima dele, que fica virada para baixo. A cabeça fica
    # por baixo da prateleira, e a chave entra por dois furos no piso. Em
    # volta de cada furo, um pilar sobe da prateleira até a carcaça
    eixo_punho = ((0, ys, z_servo), (0, 0, -1), None)
    calha += no_servo(*eixo_punho, pilares_do_servo(-sv.apoio_cima, 0.0, quais=(2, 3)))
    calha -= no_servo(*eixo_punho, furos_da_carcaca(-sv.apoio_cima, P.PRATELEIRA_PUNHO + 1.0,
                                                    quais=(2, 3)))
    if FUROS:
        for lado in (1, -1):
            calha -= furo((-sv.furos_cima[1], ys + lado * sv.meio_furos, z_piso + P.PISO_PUNHO / 2),
                          (0, 0, 1), P.ACESSO_PUNHO, P.PISO_PUNHO + 2)
    # rebaixo na travessa para a ponta do pino de trás do servo, e a janela
    # por onde os plugues chegam aos conectores, que ficam virados para cima
    calha -= disco((0, ys, z_travessa - 0.5), (0, 0, 1), P.D_PINO_TRAS_SERVO, 1.5)
    u0, u1, meia_j = P.JANELA_PLUGUE_SERVO
    calha -= caixa((-u1, -u0), (ys - meia_j, ys + meia_j),
                   (z_travessa - 0.5, z_travessa + P.TRAVESSA_PUNHO + 0.5))
    s += calha
    s -= fl_cot
    p.append(Peca("Antebraço", s, "estrutura", g, chave_massa="antebraco",
                  impressa=True, elo=4))
    # tampa do lado do tronco: fecha a abertura da calha
    s = (tubo & caixa((-200, 200), (ys - 100, y_tampa - 0.2), (z_abre + 0.2, z_oco[1] - 0.2))
         ) - fundo_do_braco
    p.append(Peca("Tampa do antebraço", s, "estrutura", g, chave_massa="antebraco",
                  impressa=True, elo=4))
    p += servo("Servo do punho", (0, ys, z_servo), (0, 0, -1), g, elo=4, plugues=(1, -1))
    # prato do punho: preso no disco do servo, por dentro da calha. O rasgo é
    # a continuação do rasgo do pescoço da mão: o cabo do servo dos dedos sai
    # por ele, de lado, na altura do prato
    s = disco((0, ys, z_prato), (0, 0, 1), *P.PRATO_PUNHO)
    s -= furos_punho(ys, z_palma, z_prato)[1]
    s -= rasgo_cabo_punho(ys, z_prato - 1.0, z_prato + P.PRATO_PUNHO[1] + 1.0, r_prato + 0.5,
                          boca=2.0)
    p.append(Peca("Prato do punho", s, "estrutura", g, chave_massa="garra", impressa=True, elo=4))

    p += mao(ys, z_palma, z_prato, g)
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
    s += caixa((x0, x1), (-meio, meio), (z_lado - P.QUILHA_PELVE - 2, z_lado))
    x_fim = P.X_QUADRIL_LADO + RS06.l_corpo + RS06.l_tampa + 5
    for lado in (1, -1):
        s += colocar(Cylinder(P.RAIO_LOBO_PELVE, x_fim - x0, align=BAIXO),
                     (x0, lado * P.Y_QUADRIL, z_lado), (1, 0, 0))
        s -= furo((P.X_QUADRIL_LADO, lado * P.Y_QUADRIL, z_lado), (1, 0, 0),
                  RS06.d_ressalto + 0.4, 2 * P.CHAPA_PELVE + 2)
    return s


def caixa_bateria():
    """Medidas da caixa da bateria: o oco em que ela entra (x0, x1, meia
    largura y, z_chao, z_teto), o alto do teto (z_alto) e até onde vão, para
    baixo e para cima, as tampas e os batentes delas (z_saia, z_verga)."""
    f = P.FOLGA_BATERIA
    z_chao = P.TRONCO_Z[0] + P.PISO_BATERIA
    z_teto = z_chao + P.BATERIA[2] + f
    z_alto = z_teto + P.TETO_BATERIA
    return dict(x0=P.BATERIA_X[0] - f, x1=P.BATERIA_X[1] + f, y=P.BATERIA[1] / 2 + f,
                z_chao=z_chao, z_teto=z_teto, z_alto=z_alto,
                z_saia=P.TRONCO_Z[0] - P.BATENTE_TAMPA, z_verga=z_alto + P.BATENTE_TAMPA)


def _perfil_yz(x0, x1, desenho):
    """Sólido de perfil constante ao longo de X, desenhado no plano YZ."""
    return extrude(Plane.YZ.offset(x0) * desenho, amount=x1 - x0)


def _perfil_xz(y0, y1, desenho):
    """Sólido de perfil constante ao longo de Y, desenhado no plano XZ."""
    return extrude(Plane.XZ.offset(-y0) * desenho, amount=-(y1 - y0))


def estrutura_pelve():
    """Peça que segura os dois atuadores laterais do quadril, leva o peso do
    tronco até eles e guarda a bateria. É uma peça só:
    - chapa de trás, onde os dois atuadores são aparafusados pela face (a
      saída deles passa por ela, para trás, até o elo do quadril);
    - bloco à frente da chapa, com um furo redondo para cada atuador, que
      entra pela frente. Entre os dois furos sobra a espinha do meio, com
      10 mm no ponto mais estreito;
    - quilha: a espinha continua abaixo do eixo, entre os dois furos;
    - caixa da bateria, em cima: piso, duas paredes de lado e teto. É um tubo
      aberto na frente e atrás, e a bateria entra pela frente, como uma
      gaveta. Por fora as paredes são a faixa preta da cintura. Na frente o
      piso e o teto têm um batente (soleira e verga) para os parafusos da
      tampa;
    - duto dos cabos, por cima da espinha e por baixo do piso, da frente do
      bloco até as costas, onde continua pelo canal da tampa de trás.
    Do eixo para cima o bloco enche a bacia branca até 1 mm da superfície,
    como as chapas de fora da coxa. Por baixo de cada atuador fica só o anel
    da chapa de trás, redondo em volta do eixo, para a perna abrir e fechar."""
    z_lado, yq = P.Z_QUADRIL_LADO, P.Y_QUADRIL
    x0, x_face = P.PELVE_X[0], P.X_QUADRIL_LADO
    x1 = x_face + RS06.l_corpo + RS06.l_tampa + 5      # 5 mm além do fundo dos atuadores
    z_piso = P.TRONCO_Z[0]
    z_alto = z_piso + P.PISO_BATERIA
    r_furo = RS06.d_orelhas / 2 + P.FOLGA_FURO_PELVE
    r_anel = P.RAIO_LOBO_PELVE - 1.5                   # o mesmo raio do lobo preto da casca
    cb = caixa_bateria()
    assert abs(cb["x0"] - x0) < 1e-6      # as costas da caixa são a face de trás da pelve
    xp, b = cb["x1"], P.BATENTE_TAMPA
    dentro = perfil_bacia().miolo(P.PELE_COXA, z_lado, z_alto, passo=8.0)
    s = dentro & caixa((x0, x1), (-200, 200), (z_lado, z_alto))
    s += caixa((x0, x1), (-yq, yq), (z_lado - P.QUILHA_PELVE, z_lado))
    for lado in (1, -1):
        s += disco((x0, lado * yq, z_lado), (1, 0, 0), 2 * r_anel, x_face - x0)
    # duto dos cabos: o piso da bateria, que entra depois, fecha o duto por cima
    largura, altura = P.DUTO_CABOS
    s -= caixa((x0 - 1, x1 + 1), (-largura / 2, largura / 2), (z_piso - altura, z_piso))
    # rasgo do conector: o ressalto dele passa 4 mm do corpo, e o atuador entra
    # pela frente. O rasgo vai da frente do bloco até 1 mm antes do ressalto e
    # serve também de canal para o cabo
    fundo = RS06.l_corpo - 8 - 7 - 1.0
    rasgo = Pos(RS06.d_corpo / 2 + 2.25, 0, -fundo - 100.0) * Box(8.5, 24.0, 200.0)
    for lado in (1, -1):
        centro = (x_face, lado * yq, z_lado)
        s -= colocar(Cylinder(r_furo, 200.0, align=BAIXO), centro, (1, 0, 0))
        s -= furo(centro, (1, 0, 0), RS06.d_ressalto + 0.4, 2 * P.CHAPA_PELVE + 2)
        ref = (REF_CONECTOR_LADO[0], lado * REF_CONECTOR_LADO[1], REF_CONECTOR_LADO[2])
        s -= colocar(rasgo, centro, (-1, 0, 0), ref)
        # cabos da perna: a espiral da junta lateral fica no furo da chapa de
        # trás, em volta do cubo do elo. A fita sai por um rasgo estreito e
        # segue deitada numa canaleta da face de trás, até a boca do duto
        ang = P.ANG_RASGO_PELVE if lado > 0 else 180.0 - P.ANG_RASGO_PELVE
        r_boca = (yq - largura / 2) / abs(math.cos(math.radians(ang)))
        s -= radial_x(centro, ang, RS06.d_ressalto / 2 - 1, 36.0, P.RASGO_ESPIRAL[0],
                      x0 - 1, x0 + P.RASGO_ESPIRAL[1])
        s -= radial_x(centro, ang, 30.0, r_boca + 2.0, P.CANALETA_FIOS[0],
                      x0 - 1, x0 + P.CANALETA_FIOS[1])
    # caixa da bateria: o trecho da faixa da cintura entre as duas tampas,
    # menos o oco, que atravessa da frente às costas. Entra depois dos furos
    # dos atuadores, para não ser cortada por eles: à frente do bloco o piso
    # fica 1 mm mais fino dos lados, por onde as orelhas dos atuadores passam
    # na montagem
    faixa = faixa_cintura(cb["z_saia"], cb["z_verga"])
    tubo = faixa & caixa((x0, xp), (-200, 200), (z_piso, cb["z_alto"]))
    tubo -= caixa((x0 - 50, xp + 50), (-cb["y"], cb["y"]), (z_alto, cb["z_teto"]))
    for lado in (1, -1):
        tubo -= caixa((x0 - 1, xp + 1), tuple(sorted((lado * 40.0, lado * 60.0))),
                      (z_piso - 1, z_piso + 1))
    s += tubo
    # batentes da tampa da frente, com a face de trás a 45° para imprimir sem
    # suporte. A soleira é estreita: dos lados dela passam os dois atuadores e
    # os conectores deles, que entram pela frente
    soleira = _perfil_xz(-17, 17, Polygon((xp - 2 * b, z_piso), (xp, z_piso), (xp, z_piso - b),
                                         (xp - b, z_piso - b), align=None))
    verga = _perfil_xz(-30, 30, Polygon((xp - 2 * b, cb["z_alto"]), (xp, cb["z_alto"]),
                                       (xp, cb["z_verga"]), (xp - b, cb["z_verga"]), align=None))
    s += (soleira + verga) & faixa
    # parafusos da carcaça dos dois atuadores laterais do quadril, na chapa de trás
    carcaca, _ = furos_junta(RS06, (P.X_QUADRIL_LADO, P.Y_QUADRIL, P.Z_QUADRIL_LADO), (-1, 0, 0),
                             REF_CONECTOR_LADO, 0.0, chapa=10.0, sob=P.SOB_CABECA_PERNA[0])
    for f in carcaca:
        s -= f
        s -= mirror(f, about=Plane.XZ)
    return s


def tampa_bateria():
    """Tampa da frente da caixa da bateria: é a frente da faixa preta da
    cintura, do batente de baixo ao de cima. Sai com quatro parafusos, e a
    bateria sai pela frente."""
    cb = caixa_bateria()
    return faixa_cintura(cb["z_saia"], cb["z_verga"]) & caixa(
        (cb["x1"], 200), (-200, 200), (cb["z_saia"] - 1, cb["z_verga"] + 1))


def tampa_tras_cintura():
    """Costas da faixa preta da cintura, da pelve até 2 mm abaixo do mini PC.
    Por dentro tem o canal por onde os cabos sobem do duto da pelve para o
    peito; a bateria fecha o canal pelo outro lado."""
    cb = caixa_bateria()
    z1 = P.MINI_PC_Z - 2.0
    s = faixa_cintura(cb["z_saia"], z1) & caixa(
        (-200, cb["x0"]), (-200, 200), (cb["z_saia"] - 1, z1 + 1))
    largura = P.DUTO_CABOS[0]
    s -= caixa((cb["x0"] - P.CANAL_CABOS, cb["x0"] + 1), (-largura / 2, largura / 2),
               (cb["z_saia"] - 1, z1 + 1))
    # janela no alto: os cabos das pernas saem do canal para trás, por baixo
    # do mini PC, e os da bateria saem ao lado deles
    meia, alto = P.JANELA_TAMPA_TRAS
    s -= caixa((-200, cb["x0"] + 1), (-meia, meia), (z1 - alto, z1 + 1))
    return s


def _dentro_do_peito(pele, z1):
    """O que fica por dentro da casca do peito, a `pele` mm da superfície:
    acima do arco da borda de baixo e por fora da gola do pescoço."""
    s = perfil_peito().miolo(pele, Z_PEITO - R_PEITO + 4, z1, passo=6.0)
    embaixo = Pos(0, 0, Z_PEITO - 150) * Box(400, 400, 300)
    embaixo -= Pos(0, 0, Z_PEITO) * Cylinder(R_PEITO - pele, 400).rotate(Axis.Y, 90)
    return s - embaixo - Pos(*P.GOLA_CENTRO) * Sphere(P.GOLA_RAIO + pele)


def estrutura_peito():
    """Peça que segura os dois atuadores da frente dos ombros, o servo de giro
    do pescoço e o mini PC, e leva tudo até as paredes da caixa da bateria. É
    uma peça só, como uma banheira aberta na frente:
    - chapa das costas, onde o mini PC encosta;
    - de cada lado, uma tampa que fecha a banheira, com o disco onde o atuador
      da frente do ombro é aparafusado pela face (a saída dele passa pelo
      furo do disco, para o braço);
    - um berço por baixo de cada atuador, entre o arco de baixo do peito e o
      corpo do atuador. Ele desce por fora da parede da caixa da bateria, e
      é ali que o peito é aparafusado na cintura;
    - parede que acompanha a casca do peito por dentro, do disco à chapa das
      costas e de um ombro ao outro, por cima;
    - prateleira e duas nervuras para o servo de giro do pescoço.
    Fica a 1 mm da superfície da casca, como as chapas de fora da coxa; só os
    discos dos ombros passam dela, por baixo do arco e no alto do ombro. O
    atuador do ombro entra pela frente, reto: por isso, à frente do eixo, o
    berço não sobe além do fundo do atuador. É também o que deixa a peça ser
    impressa sem suporte, com a chapa das costas na mesa."""
    lt = P.TRONCO_LARGURA / 2
    zs = P.Z_OMBRO
    y_op = lt - ESP                                   # face do atuador da frente do ombro
    cb = caixa_bateria()
    x0, x1 = P.MINI_PC_X, P.X_EMENDA_PEITO
    comp = RS00.l_corpo + RS00.l_tampa
    r_livre = RS00.d_corpo / 2 + P.FOLGA_OMBRO
    pele = P.PELE_COXA
    z_alto = Z_ALTO_PEITO - 2.0                       # a cúpula da casca fecha logo acima
    fora = _dentro_do_peito(pele, z_alto)
    dentro = _dentro_do_peito(pele + P.PAREDE_PEITO, z_alto - P.PAREDE_PEITO)
    banheira = caixa((x0, x1), (-200, 200), (600, 800))
    s = (fora - dentro) & banheira
    # chapa das costas, do teto da caixa da bateria para cima
    s += fora & caixa((x0, x0 + P.CHAPA_COSTAS), (-200, 200), (cb["z_alto"], 800))
    # berços: o miolo do peito em volta de cada atuador, até certa altura
    m = P.MEIO_BERCO
    bercos = fora & (caixa((-m, 0), (-y_op, y_op), (600, zs + P.BERCO_OMBRO))
                     + caixa((0, m), (-y_op, y_op), (600, zs - r_livre)))
    # prateleira e nervuras do servo de giro do pescoço, presas na chapa das costas
    e = P.PRATELEIRA_PESCOCO
    z_servo = P.Z_PESCOCO + 5 - STS3215.altura        # fundo do servo
    meia = STS3215.largura / 2 + 0.5
    x_servo = STS3215.comprimento / 2 - STS3215.eixo_do_centro + 2.0   # 2 mm além da frente do servo
    s += caixa((x0, x_servo), (-meia - e, meia + e), (z_servo - e, z_servo))
    for lado in (1, -1):
        s += fora & caixa((x0, x_servo), tuple(sorted((lado * meia, lado * (meia + e)))),
                          (z_servo - e, 800))
    # a peça fica por fora da caixa da bateria e das duas tampas dela; os
    # berços ficam só dos lados da caixa, em toda a altura
    s -= faixa_cintura(600, cb["z_alto"])
    # abaixo do teto da caixa só ficam os berços
    s -= caixa((x0 - 1, x1 + 1), (-200, 200), (600, cb["z_alto"]))
    s += bercos - faixa_cintura(600, 800)
    # lugar dos atuadores, com folga, e o caminho por onde eles entram, pela
    # frente. Do lado de dentro sobram 3 mm: o atuador entra recuado, para a
    # saída dele passar por trás do disco, e depois encosta
    for lado in (1, -1):
        y_dentro = lado * (y_op - comp - 3)
        s -= colocar(Cylinder(r_livre, comp + 3, align=BAIXO), (0, y_dentro, zs), (0, lado, 0))
        s -= caixa((0, 200), tuple(sorted((y_dentro, lado * y_op))), (zs - r_livre, zs + r_livre))
    # lugar do servo do pescoço e do pescoço, que gira
    s -= caixa((x_servo - 2.0 - STS3215.comprimento - 1.0, x_servo - 1.0), (-meia, meia),
               (z_servo, 800))
    # o servo é preso na prateleira por quatro parafusos de 2 mm, de baixo
    # para cima, nos furos da tampa de baixo dele; em volta de cada furo um
    # pilar sobe até a carcaça. A prateleira tem um rebaixo para a ponta do
    # pino de trás e uma janela por onde os plugues entram nos conectores
    eixo_giro = ((0, 0, P.Z_PESCOCO + 5), (0, 0, 1), None)
    z_apoio = -STS3215.altura + STS3215.apoio_baixo
    s += no_servo(*eixo_giro, pilares_do_servo(z_apoio, -STS3215.altura, embaixo=True))
    s -= no_servo(*eixo_giro, furos_da_carcaca(z_apoio, -STS3215.altura - e - 1.0, embaixo=True))
    s -= disco((0, 0, z_servo - 1.0), (0, 0, 1), P.D_PINO_TRAS_SERVO, 1.5)
    u0, u1, meia_j = P.JANELA_PLUGUE_SERVO
    s -= caixa((-u1, -u0), (-meia_j, meia_j), (z_servo - e - 1.0, z_servo + 0.5))
    s -= Pos(0, 0, P.Z_PESCOCO - 6) * Cylinder(20.0, 60, align=BAIXO)
    # de cada lado a banheira é fechada por uma tampa inteira, da face do
    # atuador para fora; o disco do ombro fica nela
    for lado in (1, -1):
        s += fora & caixa((x0, x1), tuple(sorted((lado * y_op, lado * 200.0))), (600, 800))
        s += disco((0, lado * y_op, zs), (0, lado, 0), P.D_DISCO_OMBRO, ESP)
        # anel do colar: a parede de fora da caixa da espiral do cabo. Acaba
        # meio milímetro antes da aba do suporte do ombro, que gira
        alto = P.COLAR_OMBRO + FOLGA - P.ABA_COLAR - 0.5
        anel = (Cylinder(P.R_COLAR_OMBRO, alto, align=BAIXO)
                - Cylinder(P.R_COLAR_OMBRO - P.PAREDE_COLAR, alto, align=BAIXO))
        s += colocar(anel, (0, lado * lt, zs), (0, lado, 0))
        s -= furo((0, lado * lt, zs), (0, 1, 0), RS00.d_flange + 3, 2 * ESP + 4)
        # rasgo por onde a fita de cabos passa de dentro do peito para o colar,
        # entre dois parafusos da carcaça. Por dentro ele sai à frente do
        # atuador, no caminho por onde o atuador entra, que é aberto
        r_c, ang_c, e_c, l_c = P.RASGO_COLAR
        s -= (Pos(0, lado * (y_op + ESP / 2), zs) * Rot(0, -ang_c, 0) * Pos(r_c, 0, 0)
              * Box(e_c, ESP + 2.0, l_c))
    # rasgo dos cabos da cabeça na parede de cima, atrás do bolso do servo do
    # pescoço: por ele os cabos passam do bolso para as costas
    xa, xb, meia_r = P.RASGO_NUCA
    s -= caixa((xa, xb), (-meia_r, meia_r), (P.Z_PESCOCO + 3, 800))
    # janela dos cabos na chapa das costas, de cada lado, ao lado do mini PC
    ya, yb, za, zb = P.JANELA_COSTAS
    for lado in (1, -1):
        janela = caixa((x0 - 1, x0 + P.CHAPA_COSTAS + 1), tuple(sorted((lado * ya, lado * yb))),
                       (za, zb))
        s -= fillet(janela.edges().filter_by(Axis.X), 3.0)
    # parafusos da carcaça dos dois atuadores da frente dos ombros
    carcaca, _ = furos_junta(RS00, (0, y_op, zs), (0, 1, 0), (-1, 0, 0), 0.0)
    for f in carcaca:
        s -= f
        s -= mirror(f, about=Plane.XZ)
    return s


def tronco():
    g = "tronco"
    p = []
    lt = P.TRONCO_LARGURA / 2

    p.append(Peca("Pelve", pelve(), "casca", g, chave_massa="pelve"))
    p.append(Peca("Estrutura da pelve", estrutura_pelve(), "estrutura", g, chave_massa="pelve",
                  impressa=True))
    p.append(Peca("Tampa da bateria", tampa_bateria(), "estrutura", g, chave_massa="pelve",
                  impressa=True))
    p.append(Peca("Tampa de trás da cintura", tampa_tras_cintura(), "estrutura", g,
                  chave_massa="pelve", impressa=True))

    # volume do peito: em cima, a largura dos ombros; logo acima da caixa da
    # bateria, só a largura dela; atrás, a caixa do mini PC. A cintura já não
    # é volume: é a caixa da bateria, com as duas tampas
    lc = P.CINTURA_LARGURA / 2
    cx, cy, cz = P.MINI_PC
    s = caixa(P.TRONCO_X, (-lt, lt), (P.Z_ALARGA, P.TRONCO_Z[1]), raio=22, so_vertical=False)
    s += caixa(P.CINTURA_X, (-lc, lc), (caixa_bateria()["z_alto"], P.Z_ALARGA + 22), raio=14)
    s += caixa((P.MINI_PC_X - cx - 4, P.TRONCO_X[0] + 10), (-cy / 2 - 4, cy / 2 + 4),
               (P.MINI_PC_Z - 4, P.MINI_PC_Z + cz + 4), raio=8)
    for lado in (1, -1):
        s -= furo((0, lado * lt, P.Z_OMBRO), (0, 1, 0), RS00.d_flange + 3, 20)
    s -= Pos(*P.GOLA_CENTRO) * Sphere(P.GOLA_RAIO)
    # a estrutura do peito sai da estimativa do tronco, com a massa de maciça
    peito = estrutura_peito()
    m_peito = peito.volume / 1e6 * P.DENSIDADE["PA-CF"]
    p.append(Peca("Estrutura do peito", peito, "estrutura", g, massa=m_peito, impressa=True))
    p.append(Peca("Tronco", s, "casca", g,
                  massa=P.dim.MASSA["tronco"] + P.dim.MASSA["cabos_parafusos"] - m_peito))

    bx, by, bz = P.BATERIA
    z0 = P.TRONCO_Z[0] + P.PISO_BATERIA
    s = caixa(P.BATERIA_X, (-by / 2, by / 2), (z0, z0 + bz))
    p.append(Peca("Bateria 10S", s, "bateria", g, massa=P.dim.MASSA["bateria"], envelope=s))
    s = caixa((P.MINI_PC_X - cx, P.MINI_PC_X), (-cy / 2, cy / 2), (P.MINI_PC_Z, P.MINI_PC_Z + cz))
    p.append(Peca("Mini PC", s, "eletronica", g, massa=P.dim.MASSA["eletronica"], envelope=s))

    # pescoço e cabeça
    # O servo de giro fica dentro do peito, entre os atuadores da frente dos
    # ombros. O de inclinação fica preso no alto do pescoço, dentro da cabeça.
    # elo 1: o que gira com o pescoço; elo 2: o que também inclina com a cabeça
    zc = P.Z_INCLINA
    pesc = pescoco()
    m_pesc = pesc.volume / 1e6 * P.DENSIDADE["PA-CF"]
    p.append(Peca("Pescoço", pesc, "estrutura", g, massa=m_pesc, impressa=True, elo=1))
    # plugues: os dois do servo de giro, que é o primeiro da linha, e um do
    # servo de inclinação, no conector de trás, do lado do canal dos cabos
    corpo, saida, plugue = servo("Servo do pescoço, giro", (0, 0, P.Z_PESCOCO + 5), (0, 0, 1), g,
                                 plugues=(1, -1))
    p += [corpo, replace(saida, elo=1), plugue]
    corpo, saida, tras, plugue = servo("Servo do pescoço, inclinação", (0, P.Y_INCLINA, zc),
                                       (0, 1, 0), g, ref=(0, 0, -1), tras=True, plugues=(1,))
    p += [replace(corpo, elo=1), replace(saida, elo=2), replace(tras, elo=2),
          replace(plugue, elo=1)]
    est = estrutura_cabeca()
    m_est = est.volume / 1e6 * P.DENSIDADE["PA-CF"]
    p.append(Peca("Estrutura da cabeça", est, "estrutura", g, massa=m_est, impressa=True, elo=2))
    z_prato = prato_cabeca()[1] + 1.0
    cx, cy, cz = P.CAMERA
    s = caixa((P.CAMERA_X, P.CAMERA_X + cx), (-cy / 2, cy / 2), (z_prato, z_prato + cz))
    p.append(Peca("Câmera", s, "eletronica", g, massa=P.MASSA_CAMERA, envelope=s, elo=2))
    cx, cy, cz = P.ALTO_FALANTE
    s = caixa((P.ALTO_FALANTE_X, P.ALTO_FALANTE_X + cx), (-cy / 2, cy / 2), (z_prato, z_prato + cz))
    p.append(Peca("Alto-falante", s, "eletronica", g, massa=P.MASSA_ALTO_FALANTE, envelope=s,
                  elo=2))
    cabeca = Pos(*centro_da_cabeca()) * ovo() - soquete_cabeca()
    faixa = Pos(P.CABECA_X + P.CABECA_RX / 2 + 22, 0, centro_da_cabeca()[2] - 6) * Box(
        P.CABECA_RX, 3 * P.CABECA_RY, 62)
    # o que sobra da estimativa da cabeça: casca, visor, microfone, cabos e parafusos
    resto = P.dim.MASSA["cabeca"] - m_pesc - m_est - P.MASSA_CAMERA - P.MASSA_ALTO_FALANTE
    p.append(Peca("Cabeça", cabeca - faixa, "casca", g, massa=resto, elo=2))
    p.append(Peca("Visor", cabeca & faixa, "visor", g, elo=2))
    return p


def centro_da_cabeca():
    """Ponto mais largo da cabeça."""
    return (P.CABECA_X, 0.0, P.ALTURA - P.CABECA_RZ_CIMA)


def ovo(folga=0.0):
    """Cabeça em forma de ovo, com a origem no ponto mais largo: meio elipsoide
    baixo em cima e meio elipsoide comprido embaixo, que afina para o queixo.
    Com folga, o mesmo ovo encolhido esse tanto para dentro."""
    rx, ry = P.CABECA_RX - folga, P.CABECA_RY - folga
    cima = P.CABECA_RZ_CIMA - folga
    baixo = P.ALTURA - P.CABECA_RZ_CIMA - P.CABECA_Z0 - folga
    s = scale(Sphere(cima), by=(rx / cima, ry / cima, 1.0)) & (Pos(0, 0, 250) * Box(500, 500, 500))
    s += scale(Sphere(baixo), by=(rx / baixo, ry / baixo, 1.0)) & (Pos(0, 0, -250) * Box(500, 500, 500))
    return s


def soquete_cabeca():
    """Espaço da bola do pescoço por baixo da cabeça, com a folga."""
    return Pos(0, 0, P.Z_INCLINA) * Sphere(P.BOLA_PESCOCO + P.FOLGA_BOLA)


def servo_inclinacao():
    """Corpo do servo de inclinação da cabeça, que fica de pé: (x, y, z)."""
    s = STS3215
    return ((-s.largura / 2, s.largura / 2), (P.Y_INCLINA - s.altura, P.Y_INCLINA),
            (P.Z_INCLINA - s.frente, P.Z_INCLINA + s.tras))


def prato_cabeca():
    """Alturas de baixo e de cima do prato da cabeça. Ele fica 2 mm acima do
    canto mais alto do servo de inclinação, com a cabeça inclinada."""
    (_, x1), _, (_, z1) = servo_inclinacao()
    z = P.Z_INCLINA + math.hypot(z1 - P.Z_INCLINA, x1) + 2.0
    return z, z + P.PRATO_CABECA


def pescoco():
    """Peça que gira com o servo de giro e segura o servo de inclinação. De
    baixo para cima: a coluna, aparafusada no disco do servo de giro e mais
    fina na frente, e a bola, centrada no eixo de inclinação. O servo de inclinação entra por
    cima num bolso da bola, com o disco de saída para a esquerda; desse lado
    a bola continua 3 mm além do servo e dela sobe um garfo, em que o servo é
    aparafusado. Do outro lado ela tem uma parede atrás do servo, com uma
    janela para o disco de trás dele. Atrás, um canal leva os cabos da cabeça
    para baixo.
    A bola é o que se vê por baixo da cabeça: como o centro dela é o eixo de
    inclinação, ela fica no lugar quando a cabeça inclina."""
    (x0, x1), (y0, y1), (z0, _) = servo_inclinacao()
    zc, r = P.Z_INCLINA, P.BOLA_PESCOCO
    z_base = P.Z_PESCOCO + 5 + FOLGA            # 1 mm acima do corpo do servo de giro
    z_coluna = zc - STS3215.d_disco / 2 - 4.0   # a coluna para 4 mm abaixo do disco de saída
    s = Pos(0, 0, z_base) * Cylinder(P.RAIO_PESCOCO, z_coluna - z_base, align=BAIXO)
    # garganta: a metade da frente da coluna afina para cima, em cone com a
    # ponta no eixo de inclinação. É por ali que passa a borda da frente da
    # cabeça quando ela olha para baixo. Dos lados o cone é mais aberto, e
    # encontra a metade de trás, que fica cheia, sem degrau
    alto = zc - z_base
    frente, lado = (math.tan(math.radians(a)) for a in P.GARGANTA)
    cone = scale(Cone(alto * frente, 0.01, alto, align=BAIXO), by=(1.0, lado / frente, 1.0))
    s &= caixa((-100, 0), (-100, 100), (700, 900)) + Pos(0, 0, z_base) * cone
    bola = Pos(0, 0, zc) * Sphere(r)
    s += bola & caixa((-100, 100), (y0 - P.PAREDE_BOLA, y1 - 0.5), (700, zc + 6))
    # o disco do servo de giro entra por baixo
    s -= Pos(0, 0, P.Z_PESCOCO + 5) * Cylinder(STS3215.d_disco / 2 + 0.5, STS3215.h_disco,
                                              align=BAIXO)
    # bolso do servo de inclinação, aberto em cima e do lado do disco
    s -= caixa((x0 - 0.5, x1 + 0.5), (y0 - 0.5, 100), (z0 - 0.5, 900))
    # canal dos cabos, atrás
    largura, fundura = P.CANAL_PESCOCO
    s -= caixa((-P.RAIO_PESCOCO - 1.0, max(fundura - P.RAIO_PESCOCO, x0)),
               (-largura / 2, largura / 2), (z_base + 6, 900))
    # garfo: do lado do disco de saída a bola continua para fora, e dela
    # sobem dois dentes, um de cada lado do eixo. O servo é preso neles por
    # quatro parafusos de 2 mm, nos furos da tampa de cima; em volta de cada
    # furo um pilar vai até a carcaça. Entre os dentes fica o rasgo por onde
    # o eixo passa quando o servo entra por cima, sem o disco. A tampa de
    # baixo, do outro lado, fica livre: é nela que estão os conectores
    sv = STS3215
    eixo_inclina = ((0, P.Y_INCLINA, zc), (0, 1, 0), (0, 0, -1))
    alto, esp, rasgo, meia = P.GARFO_PESCOCO
    ya, yb = y1 + 0.3, y1 + 0.3 + esp
    garfo = bola & caixa((-100, 100), (y1 - 0.6, yb), (700, zc + 6))
    dentes = caixa((-meia, meia), (ya, yb), (zc, zc + alto))
    garfo += fillet(dentes.edges().filter_by(Axis.Y), 3.0)
    garfo += no_servo(*eixo_inclina, pilares_do_servo(-sv.apoio_cima, 0.5))
    garfo -= caixa((-rasgo / 2, rasgo / 2), (y1 - 1.0, yb + 1.0), (zc, 900))
    garfo -= furo((0, (y1 + yb) / 2, zc), (0, 1, 0), sv.d_disco + 1.0, yb - y1 + 2.0)
    s += garfo
    s -= no_servo(*eixo_inclina, furos_da_carcaca(-sv.apoio_cima, 30.0))
    # janela do disco de trás do servo na parede da bola, por onde a chapa da
    # direita da cabeça chega a ele
    s -= furo((0, y0 - P.PAREDE_BOLA / 2, zc), (0, 1, 0), sv.d_disco + 1.0, P.PAREDE_BOLA + 2)
    # a coluna é presa no disco do servo de giro por três M3, apertados por
    # cima, pelo fundo do bolso do servo de inclinação, antes de ele entrar.
    # Falta o da frente: o furo dele abriria na garganta
    z_giro = P.Z_PESCOCO + 5
    s -= no_servo((0, 0, z_giro), (0, 0, 1), None,
                  furos_do_disco(sv.h_disco, sv.h_disco + P.SOB_CABECA_DISCO, z0 - z_giro,
                                 giro=90.0, quais=(0, 1, 2), z_centro=sv.h_disco + 3.5))
    return s


def estrutura_cabeca():
    """Peça que inclina com a cabeça. Duas chapas descem até o eixo de
    inclinação, uma de cada lado do pescoço: a da esquerda é aparafusada no
    disco de saída do servo, a da direita no disco de trás dele, que gira
    solto no mesmo eixo. Em
    cima elas são unidas pelo prato, que passa por cima do servo e vai até a
    casca: é nele que a casca da cabeça, a câmera e o alto-falante são presos."""
    (_, _), (y0, y1), _ = servo_inclinacao()
    zc, e = P.Z_INCLINA, P.CHAPA_CABECA
    z0, z1 = prato_cabeca()
    centro = Pos(*centro_da_cabeca())
    sv = STS3215
    y_disco = y1 + sv.assento                            # face de dentro da chapa da esquerda
    y_pino = y0 - P.PAREDE_BOLA - P.FOLGA_BOLA           # face de dentro da chapa da direita
    s = disco((0, y_disco, zc), (0, 1, 0), sv.d_disco + 2, e)
    s += caixa((-10, 10), (y_disco, y_disco + e), (zc, z1))
    s += disco((0, y_pino, zc), (0, -1, 0), sv.d_disco + 2, e)
    s += caixa((-6, 6), (y_pino - e, y_pino), (zc, z1))
    s += (centro * ovo(P.PAREDE_CABECA + 0.5)) & caixa((-200, 200), (-200, 200), (z0, z1))
    s &= centro * ovo(1.0)
    # guia dos cabos: lingueta curva que desce do prato por trás do servo, com
    # o centro no eixo de inclinação. O servo passa por dentro dela quando a
    # cabeça inclina; os cabos sobem pela face de dentro até a passagem
    r, esp, meia, fim = P.GUIA_CABECA
    a0 = math.degrees(math.acos(-math.sqrt(r * r - (z0 - zc) ** 2) / r)) - 3.0
    pts = [(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)))
           for rr, angs in ((r, range(0, 101, 4)), (r + esp, range(100, -1, -4)))
           for a in [a0 + (fim - a0) * k / 100 for k in angs]]
    guia = extrude(Plane.XZ * Polygon(*pts, align=None), amount=meia, both=True)
    s += Pos(0, 0, zc) * guia - caixa((-200, 200), (-200, 200), (z1, 900))
    # passagem dos cabos, entre o servo e o alto-falante: vai até a face de
    # dentro da guia
    s -= caixa((-math.sqrt(r * r - (z0 - zc) ** 2), -6), (-8, 8), (z0 - 1, z1 + 1))
    # cada chapa chega ao disco dela por um ressalto: a da esquerda, ao disco
    # de saída, por dentro do garfo do pescoço; a da direita, ao disco de
    # trás, pela janela da parede da bola. Três M3 em cada uma, o de cima e os dois do lado: o de baixo
    # ficaria com a cabeça para fora da casca da cabeça
    eixo_inclina = ((0, P.Y_INCLINA, zc), (0, 1, 0), (0, 0, -1))
    y_saida = y1 + sv.h_disco
    y_tras = y0 - sv.passa_disco_tras
    s += disco((0, y_saida, zc), (0, 1, 0), sv.d_disco, y_disco - y_saida)
    s += disco((0, y_pino, zc), (0, 1, 0), sv.d_disco, y_tras - y_pino)
    s -= no_servo(*eixo_inclina, furos_do_disco(sv.h_disco, sv.h_disco + P.SOB_CABECA_DISCO, 20.0,
                                                giro=90.0, quais=(0, 1, 2)))
    z_tras = -sv.altura - sv.passa_disco_tras
    s -= no_servo(*eixo_inclina, furos_do_disco(z_tras, z_tras - P.SOB_CABECA_DISCO_TRAS, -60.0,
                                                giro=90.0, quais=(0, 1, 2)))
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
    """Espaço do plugue de cada atuador contra todas as outras peças, na pose
    dada. Ficam de fora o corpo do próprio atuador e, para os atuadores da
    frente dos ombros e os laterais do quadril, o volume do tronco e o da
    pelve, dentro dos quais eles ficam."""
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
            if q.elo == 0 and o.nome in ("Tronco", "Pelve"):
                continue
            if q.grupo == "tronco" and q.elo > 0 and o.nome == "Cabeça":
                continue                # o servo de inclinação fica dentro do volume da cabeça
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
    ("Pé 45° para cima, borda de fora 20° para cima", (0, 0, 0, 0, 20, -45), None),
    # o pino em que o pé inclina fica 103 mm acima do chão: a borda de dentro só
    # sobe com a perna aberta, senão a sola vai para cima do outro pé. O
    # ângulo livre com a perna na vertical sai de cad/conferir_carenagem.py,
    # porque quem encosta primeiro é o sapato
    ("Perna aberta 20°, pé 45° para cima, borda de dentro 20° para cima",
     (20, 0, 0, 0, -20, -45), None),
    ("Pé 35° para baixo, borda de fora 20° para cima", (0, 0, 0, 0, 20, 35), None),
    ("Perna aberta 20°, pé 35° para baixo, borda de dentro 20° para cima",
     (20, 0, 0, 0, -20, 35), None),
    ("Balanço para o lado: as duas pernas inclinadas 20°, pés planos no chão",
     (20, 0, 0, 0, -20, 0), (-20, 0, 0, 0, 20, 0)),
    ("Agachado: coxas 75° à frente, joelhos a 120°, pés 45° para cima",
     (0, -75, 0, 120, 0, -45), (0, -75, 0, 120, 0, -45)),
    ("Passo largo: uma perna 40° à frente com joelho a 30°, a outra 30° para trás",
     (0, -40, 0, 30, 0, 0), (0, 30, 0, 0, 0, -30)),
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


def eixo_proprio(movida, grupo):
    """Eixo e pino de uma peça de mecanismo, já no lado do robô em que ela está."""
    _, (x, y, z), (dx, dy, dz), pino = movida
    lado = -1 if grupo.endswith("_d") else 1
    if pino is not None:
        pino = (pino[0], lado * pino[1], pino[2])
    return (x, lado * y, z), (lado * dx, dy, lado * dz), pino


def _mover(forma, movida, graus, grupo):
    ponto, direcao, pino = eixo_proprio(movida, grupo)
    eixo = Axis(Vector(*ponto), Vector(*direcao))
    if pino is None:
        return forma.rotate(eixo, graus)
    # Vector.rotate gira em torno da origem, só com a direção do eixo: o que
    # gira é o braço, do eixo até o pino
    braco = Vector(*pino) - Vector(*ponto)
    return forma.translate(braco.rotate(eixo, graus) - braco)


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
            if q.movida and ang[q.movida[0]]:
                forma = _mover(forma, q.movida, ang[q.movida[0]], q.grupo)
                if env is not None:
                    env = _mover(env, q.movida, ang[q.movida[0]], q.grupo)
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
            if q1.grupo == q2.grupo and q1.elo == q2.elo and not (q1.movida or q2.movida):
                continue                # mesma peça rígida
            if q1.grupo == q2.grupo and q1.nome.split(" (")[0] == q2.nome.split(" (")[0]:
                continue                # corpo, flange e plugue do mesmo atuador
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
