"""Caminho dos cabos da perna esquerda, do tronco ao tornozelo, com as juntas
em zero. A direita sai por espelhamento.

Os atuadores não são vazados: o cabo não passa pelo eixo de nenhuma junta.
Cada um tem um conector só, e o cabo da perna passa de atuador em atuador:
ao lado de cada plugue ele tem uma derivação. Cada junta é cruzada de um
jeito, conforme o espaço que existe em volta dela:

- lado do quadril (50°), frente do quadril (130°) e joelho (120°): espiral de
  fita, como uma mola de relógio, em volta do cubo da peça movida e dentro do
  furo central da chapa em que o atuador é preso. É o mesmo arranjo do colar
  do ombro;
- giro da coxa (60°): os fios descem soltos por trás do atuador de giro,
  dentro da casca da coxa, a 36 mm do eixo. O comprimento quase não muda;
- lado do tornozelo (40°): os fios passam deitados por baixo do pino,
  paralelos ao eixo, e torcem em vez de dobrar;
- a frente do tornozelo não é cruzada: o atuador dela é o último.

Entre as juntas o cabo é preso na peça. As medidas dos fios são estimativas,
a conferir com os fios comprados.
"""
import math

from build123d import Align, Cylinder, Plane, Polygon, Pos, Sphere, Vector, extrude

from . import parametros as P
from .atuadores import RS00, RS06
from .cabos import chato, comprimento
from .esqueleto import FOLGA, LIMITES_PERNA
from .perfil import perfil_canela

# fios soltos de silicone: 2 de 18 AWG (energia) e 2 de 26 AWG (CAN).
# Diâmetro de cada um, com a capa
FIO_ENERGIA, FIO_CAN = 2.3, 1.3
LARGURA_FITA = 2 * FIO_ENERGIA + 2 * FIO_CAN        # os quatro lado a lado
ESP_FITA = FIO_ENERGIA
PASSO_ESPIRAL = FIO_ENERGIA + 0.3                   # de uma volta da espiral para a seguinte
D_FEIXE = 5.0                                       # os quatro juntos, redondos, com malha
CHATO = (2 * FIO_ENERGIA, FIO_ENERGIA + FIO_CAN)    # em duas camadas: os finos por cima dos grossos

YQ, ZQ, ZJ, ZT = P.Y_QUADRIL, P.Z_QUADRIL, P.Z_JOELHO, P.Z_TORNOZELO
YF = YQ + 24.0                       # face de fixação dos atuadores de eixo lateral
YJ, YH = YF - P.RECUO_JOELHO, YF - P.RECUO_QUADRIL
E_DISCO = P.DISCO_ATUADOR
Y_CJ, Y_CQ = YJ + E_DISCO + FOLGA, YH + E_DISCO + FOLGA
Z_LADO, X_LADO = P.Z_QUADRIL_LADO, P.X_QUADRIL_LADO
X0 = P.PELVE_X[0]                    # face de trás da pelve
XH = X0 - FOLGA                      # face da frente da chapa de trás do elo do quadril
Z_GIRO = P.Z_GIRO_COXA
ZA, ZP = P.Z_ATUADOR_TORNOZELO, P.Z_TORNOZELO_LADO
R_CUBO = 18.0
R06, R00 = RS06.d_corpo / 2, RS00.d_corpo / 2
ANG = P.ANG_RASGO_ESPIRAL
F_CAN = P.CANALETA_FIOS[1]

# ---- giro da coxa: onde o trecho solto é preso, em cima (suporte do giro) e
# embaixo (coxa), a 36 mm do eixo, por trás do atuador
PRESO_GIRO_CIMA = (-36.0, YQ + 2.0, Z_GIRO + 35.0)
PRESO_GIRO_BAIXO = (-36.0, YQ, Z_GIRO - 22.0)
# ---- lado do tornozelo: fim do trecho preso na haste da canela, e os dois
# pontos presos no atuador da frente do tornozelo, que inclina com o pé
PRESO_HASTE = (P.FURO_PISO_CANELA[0], 35.2, ZP - 4.0)
Y_SOB_PINO, Z_SOB_PINO = 34.5, ZP - 10.0
PRESO_TORNOZELO_A = (13.0, Y_SOB_PINO, Z_SOB_PINO - 1.0)
PRESO_TORNOZELO_B = (22.0, Y_SOB_PINO - 1.0, ZT + 24.0)
# reserva do plugue em que cada derivação entra
PLUGUE = {
    "Derivação do atuador lateral do quadril (pelo duto)": "Quadril, lado (plugue)",
    "Derivação do atuador da frente do quadril": "Quadril, frente (plugue)",
    "Derivação do atuador de giro": "Giro do quadril (plugue)",
    "Derivação do atuador do joelho": "Joelho (plugue)",
    "Derivação do atuador lateral do tornozelo": "Tornozelo, lado (plugue)",
    "Derivação do atuador da frente do tornozelo": "Tornozelo, frente (plugue)",
}


def tubo(pontos, d):
    """Cabo redondo de diâmetro d, reto de ponto a ponto."""
    s = None
    for a, b in zip(pontos, pontos[1:]):
        a, b = Vector(a), Vector(b)
        v = b - a
        if v.length < 1e-6:
            continue
        c = Plane(origin=a, z_dir=v.normalized()) * Cylinder(d / 2, v.length,
                                                             align=(Align.CENTER, Align.CENTER, Align.MIN))
        s = c if s is None else s + c
    for q in pontos[1:-1]:
        s += Pos(*q) * Sphere(d / 2)
    return s


_CANELA = []


def no_relevo(x, z):
    """Fundura do rebaixo da parede da canela nesse ponto do lado de dentro."""
    x0, x1, z0, z1, fundura = P.RELEVO_CANELA
    return fundura if x0 <= x <= x1 and z0 <= z <= z1 else 0.0


def parede_canela(x, z):
    """Onde começa o oco da canela, do lado de dentro da perna: o y da face
    de dentro da parede, nesse x e nessa altura, já com o rebaixo dos fios."""
    return _parede_canela(x, z) - no_relevo(x, z)


def _parede_canela(x, z):
    if not _CANELA:
        _CANELA.append(perfil_canela())
    a, b = 0.0, YQ
    for _ in range(24):
        m = (a + b) / 2
        if _CANELA[0].contem(x, m, z, folga=P.PAREDE_CANELA):
            b = m
        else:
            a = m
    return b


def em_y(centro_z, r, graus, y):
    """Ponto em volta de um eixo de lado (paralelo a Y, em x = 0): graus a
    partir da frente, subindo."""
    a = math.radians(graus)
    return (r * math.cos(a), y, centro_z + r * math.sin(a))


def em_x(r, graus, x):
    """Ponto em volta do eixo lateral do quadril (paralelo a X): graus a
    partir da esquerda, subindo."""
    a = math.radians(graus)
    return (x, YQ + r * math.cos(a), Z_LADO + r * math.sin(a))


def radial(p):
    """Direção a partir do eixo do quadril ou do joelho, o que estiver mais perto."""
    zc = ZQ if abs(p.Z - ZQ) < abs(p.Z - ZJ) else ZJ
    return (p.X, 0.0, p.Z - zc)


# -------------------------------------------------------------------- espirais
# Cada espiral: raio do cubo e da parede, ângulo em que a fita sai do cubo e
# da parede com a junta em zero, para que lado o cubo gira em relação à parede
# quando o ângulo da junta cresce (+1: no sentido em que os graus crescem), e
# quantas voltas inteiras a mais ela dá.
ESPIRAIS = {
    # cubo: elo do quadril, que gira; parede: chapa de trás da pelve
    "Quadril, lado": dict(junta=0, r_parede=RS06.d_ressalto / 2 + 0.2, cubo=-90.0,
                          parede=P.ANG_RASGO_PELVE, sentido=1, voltas=-2,
                          fundura=P.CHAPA_PELVE - RS06.h_ressalto),
    # cubo: suporte do giro, que gira; parede: disco do elo do quadril
    "Quadril, frente": dict(junta=1, r_parede=P.R_ESPIRAL_PERNA, cubo=180.0, parede=ANG,
                            sentido=-1, voltas=-1, fundura=E_DISCO - RS06.h_ressalto),
    # cubo: coxa; parede: disco da canela, que gira
    "Joelho": dict(junta=3, r_parede=P.R_ESPIRAL_PERNA, cubo=90.0, parede=ANG,
                   sentido=1, voltas=-1, fundura=E_DISCO - RS06.h_ressalto),
}


def enrolamento(nome, graus):
    """Quanto a fita dá a volta do cubo até a parede, em graus com sinal,
    com a junta em `graus`."""
    e = ESPIRAIS[nome]
    return e["parede"] - e["cubo"] - e["sentido"] * graus + 360.0 * e["voltas"]


def espiral(nome):
    """Comprimento da fita que deixa a mesma sobra nas duas pontas do curso,
    e as voltas e os raios com ela toda no cubo e toda na parede."""
    e = ESPIRAIS[nome]
    q0, q1 = LIMITES_PERNA[e["junta"]]
    w = sorted(abs(enrolamento(nome, q)) for q in (q0, q1))
    rc, rp, p = R_CUBO, e["r_parede"], PASSO_ESPIRAL
    melhor = None
    L = 40.0
    while True:
        # a fita enrolada ocupa uma coroa: comprimento x passo = área da coroa
        n1 = (-rc + math.sqrt(rc * rc + p * L / math.pi)) / p
        resto = rp * rp - p * L / math.pi
        if resto <= 0 or rc + n1 * p > rp - 0.2:
            break
        n2 = (rp - math.sqrt(resto)) / p
        sobra = min(n1 * 360.0 - w[1], w[0] - n2 * 360.0)
        if melhor is None or sobra > melhor["sobra"]:
            melhor = dict(comprimento=L, voltas_cubo=n1, voltas_parede=n2, sobra=sobra)
        L += 1.0
    melhor.update(curso=q1 - q0, r_cubo=rc, r_parede=rp, fora_no_cubo=rc + melhor["voltas_cubo"] * p,
                  dentro_na_parede=rp - melhor["voltas_parede"] * p, fundura=e["fundura"],
                  largura=LARGURA_FITA, enrolamento=(enrolamento(nome, q0), enrolamento(nome, q1)))
    return melhor


def desenho_espiral(nome, graus=0.0):
    """Contorno da fita, do cubo à parede, no plano da junta: (u, v) com o
    ângulo medido de u para v."""
    e = ESPIRAIS[nome]
    w = math.radians(enrolamento(nome, graus))
    a0 = math.radians(e["cubo"] + (e["sentido"] * graus if e["junta"] != 3 else 0.0))
    r0, r1 = R_CUBO + PASSO_ESPIRAL / 2, e["r_parede"] - PASSO_ESPIRAL / 2
    passos = max(24, int(abs(w) / math.radians(7.5)))
    dentro, fora = [], []
    for i in range(passos + 1):
        f = i / passos
        ang, r = a0 + w * f, r0 + (r1 - r0) * f
        dentro.append(((r - ESP_FITA / 2) * math.cos(ang), (r - ESP_FITA / 2) * math.sin(ang)))
        fora.append(((r + ESP_FITA / 2) * math.cos(ang), (r + ESP_FITA / 2) * math.sin(ang)))
    return Polygon(*(dentro + fora[::-1]), align=None)


# onde fica a fita de cada espiral, ao longo do eixo: encostada na face de
# fora da chapa, que é para onde o rasgo de saída é aberto
Y_FITA_QUADRIL = YH + E_DISCO - 0.4 - LARGURA_FITA
Y_FITA_JOELHO = YJ + E_DISCO - 0.4 - LARGURA_FITA
X_FITA_LADO = X0 + 0.4


def forma_espiral(nome):
    """A espiral com a junta em zero."""
    fita = desenho_espiral(nome)
    if nome == "Quadril, lado":
        plano = Plane(origin=(X_FITA_LADO, YQ, Z_LADO), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        return extrude(plano * fita, amount=LARGURA_FITA, dir=(1, 0, 0))
    y, z = (Y_FITA_QUADRIL, ZQ) if nome == "Quadril, frente" else (Y_FITA_JOELHO, ZJ)
    # plano XZ com a normal para -Y: x do desenho = X, y do desenho = Z
    plano = Plane(origin=(0, y, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plano * fita, amount=LARGURA_FITA, dir=(0, 1, 0))


# ------------------------------------------------------------- giro da coxa
def gira_z(p, graus):
    """Ponto girado em volta do eixo do giro da coxa."""
    a = math.radians(graus)
    x, y = p[0], p[1] - YQ
    return (x * math.cos(a) - y * math.sin(a), YQ + x * math.sin(a) + y * math.cos(a), p[2])


def vao_giro(gira):
    """Fios soltos por trás do atuador de giro, esticados, com a perna girada
    `gira` graus: do ponto preso no suporte do giro, que não gira, ao ponto
    preso na coxa, que gira."""
    a, b = PRESO_GIRO_CIMA, gira_z(PRESO_GIRO_BAIXO, gira)
    n = 8
    return [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)) for i in range(n + 1)]


def solido_giro(gira):
    return tubo(vao_giro(gira), D_FEIXE)


# ---------------------------------------------------------- lado do tornozelo
def gira_x(p, graus):
    """Ponto girado em volta do pino do tornozelo (eixo de frente para trás)."""
    a = math.radians(graus)
    y, z = p[1] - YQ, p[2] - ZP
    return (p[0], YQ + y * math.cos(a) - z * math.sin(a), ZP + y * math.sin(a) + z * math.cos(a))


def vao_tornozelo(inclina):
    """Fios soltos por baixo do pino do tornozelo, com o pé inclinado
    `inclina` graus: saem da haste da canela, seguem para a frente paralelos
    ao pino e são presos no atuador da frente do tornozelo, que inclina."""
    # do lado da canela o cabo passa alto: com o pé inclinado 20° para dentro,
    # o atuador da frente do tornozelo sobe 4,4 mm deste lado
    return [PRESO_HASTE, (-6.5, 34.9, Z_SOB_PINO + 5.0), (-3.0, Y_SOB_PINO, Z_SOB_PINO + 3.5),
            gira_x((5.0, Y_SOB_PINO, Z_SOB_PINO + 1.5), inclina / 2),
            gira_x(PRESO_TORNOZELO_A, inclina), gira_x(PRESO_TORNOZELO_B, inclina)]


def solido_tornozelo(inclina):
    return tubo(vao_tornozelo(inclina), D_FEIXE)


VAOS = {"Quadril, giro": (2, vao_giro, solido_giro, 3.0),
        "Tornozelo, lado": (4, vao_tornozelo, solido_tornozelo, 2.0)}
REPOUSO = [0.0] * 6


def cursos():
    """Para cada junta cruzada por um trecho solto, o comprimento dele
    esticado em cada ponta do curso e em zero, o comprimento a cortar e a sobra."""
    r = {}
    for nome, (junta, vao, _, extra) in VAOS.items():
        a0, a1 = LIMITES_PERNA[junta]
        angulos = [a0 + (a1 - a0) * i / 12 for i in range(13)]
        esticado = {a: comprimento(vao(a)) for a in angulos}
        cortar = max(esticado.values()) + extra
        repouso = comprimento(vao(REPOUSO[junta]))
        r[nome] = dict(junta=junta, esticado=esticado, cortar=cortar, repouso=repouso,
                       sobra_repouso=cortar - repouso,
                       sobra_maxima=cortar - min(esticado.values()))
    return r


# ------------------------------------------------------- trechos presos, em zero
def para_x(p):
    return (1.0, 0.0, 0.0)


def para_y(p):
    return (0.0, 1.0, 0.0)


def fita(pontos, normal):
    """Os quatro fios lado a lado."""
    return chato(pontos, normal, largura=LARGURA_FITA, espessura=ESP_FITA)


def trechos():
    """Trechos do cabo com as juntas em zero: (nome, elo, sólido, comprimento).
    Os soltos entram na posição de zero, esticados. O elo é o da peça em que
    o trecho é preso: 0 pelve, 1 elo do quadril, 2 suporte do giro, 3 coxa,
    4 canela, 5 berço do tornozelo."""
    lista = []

    def mais(nome, elo, forma, pts, comp=None):
        lista.append((nome, elo, forma, comprimento(pts) if comp is None else comp))

    ap = P.ANG_RASGO_PELVE
    tang_p = (0.0, -math.sin(math.radians(ap)), math.cos(math.radians(ap)))
    r_boca = (YQ - P.DUTO_CABOS[0] / 2) / abs(math.cos(math.radians(ap)))
    z_duto = P.TRONCO_Z[0] - P.DUTO_CABOS[1] / 2
    a = math.radians(ANG)
    tang = (-math.sin(a), 0.0, math.cos(a))
    r_corpo = R06 + 0.3 + ESP_FITA / 2                    # fita deitada no corpo do atuador
    r_orelha = RS06.d_orelhas / 2 + 0.3 + ESP_FITA / 2    # e por cima das orelhas dele
    r_tampa = RS06.d_tampa / 2 + 0.5 + D_FEIXE / 2        # cabo redondo em volta da tampa

    # ---- tronco e pelve (elo 0)
    # canal da tampa de trás da cintura, da boca do duto para cima. A emenda
    # da derivação do atuador lateral fica neste canal
    x_canal = X0 - P.CANAL_CABOS / 2 - 0.2
    pts = [(X0 + 3.0, 4.0, z_duto), (X0 - 1.0, 4.0, z_duto + 0.2), (x_canal, 4.0, z_duto + 2.5),
           (x_canal, 4.0, z_duto + 8.0)]
    mais("Cintura: boca do duto", 0, tubo(pts, D_FEIXE), pts)
    pts = [(x_canal, 4.0, z_duto + 7.0), (x_canal, 4.0, P.MINI_PC_Z - 4.0)]
    mais("Cintura: canal da tampa de trás, até a janela", 0,
         chato(pts, para_x, largura=CHATO[0], espessura=CHATO[1]), pts)
    # derivação do atuador lateral: pelo duto até a frente do bloco e de
    # volta pelo rasgo do conector
    r_rasgo = R06 + 2.25
    y_r, z_r = YQ + r_rasgo * math.cos(math.radians(ap)), Z_LADO + r_rasgo * math.sin(math.radians(ap))
    x1 = X_LADO + RS06.l_corpo + RS06.l_tampa + 5
    x_plugue = X_LADO + RS06.l_corpo + 5.0
    pts = [(X0 + 3.0, 4.0, z_duto), (x1 - 6.0, 4.0, z_duto), (x1 + 2.5, 5.5, z_duto - 1.0),
           (x1 + 4.0, (4.0 + y_r) / 2 + 1.0, (z_duto + z_r) / 2 - 1.0), (x1 + 2.0, y_r - 1.0, z_r + 0.5),
           (x1 - 6.0, y_r, z_r), (x_plugue + 5.0, y_r, z_r)]
    mais("Derivação do atuador lateral do quadril (pelo duto)", 0, tubo(pts, D_FEIXE), pts)
    # da espiral até a boca do duto: de pé no rasgo, deitada na canaleta
    pts = [em_x(r, ap, X_FITA_LADO + LARGURA_FITA / 2) for r in (26.5, 34.0)]
    mais("Pelve: rasgo de saída da espiral", 0,
         chato(pts, lambda p: tang_p, largura=LARGURA_FITA, espessura=ESP_FITA), pts)
    pts = [em_x(r, ap, X0 + F_CAN - ESP_FITA / 2 - 0.2) for r in (33.0, 45.0, r_boca - 2.0)]
    mais("Pelve: canaleta da chapa de trás, até o duto", 0, fita(pts, para_x), pts)
    mais("Espiral do lado do quadril (fita)", 1, forma_espiral("Quadril, lado"), None,
         espiral("Quadril, lado")["comprimento"])

    # ---- elo do quadril (elo 1)
    x_can = XH - F_CAN + ESP_FITA / 2 + 0.2
    z_fim = Z_LADO - P.BAIXO_CANALETA_ELO
    pts = [(x_can, YQ, Z_LADO - R_CUBO - 1.0), (x_can, YQ, z_fim + 3.0)]
    mais("Elo do quadril: canaleta da chapa de trás", 1, fita(pts, para_x), pts)
    # sai da canaleta para a frente, por baixo da pelve, e desce entre a chapa
    # de trás e o atuador da frente do quadril
    volta = [em_y(ZQ, r_orelha, g, 37.5) for g in range(150, 223, 4)]
    pts = [(XH + 0.4 + D_FEIXE / 2, YQ, z_fim + 3.5), (XH + 0.4 + D_FEIXE / 2, YQ - 4.0, z_fim - 6.0),
           (-43.0, YQ - 9.0, ZQ + 27.5), em_y(ZQ, r_orelha + 2.3, 150.0, 37.5)]
    mais("Elo do quadril: da canaleta ao atuador da frente", 1, tubo(pts, D_FEIXE), pts)
    # passa deitado entre o corpo do atuador e a chapa de trás, por cima das orelhas
    mais("Elo do quadril: por trás do corpo do atuador da frente (fita)", 1, fita(volta, radial), volta)
    y_degrau = YH - RS06.l_corpo
    pts = [em_y(ZQ, r_orelha, 180.0, y_degrau + 2.5), em_y(ZQ, r_orelha - 1.2, 180.0, y_degrau - 4.5)]
    mais("Derivação do atuador da frente do quadril", 1, fita(pts, radial), pts)
    pts = [em_y(ZQ, r_orelha, 222.0, 37.5), em_y(ZQ, r_corpo, ANG, 46.0), em_y(ZQ, r_corpo, ANG, YH - 6.0),
           em_y(ZQ, r_corpo, ANG, YH + E_DISCO - 1.5)]
    mais("Elo do quadril: deitado no corpo do atuador, até o rasgo do disco", 1, fita(pts, radial), pts)
    pts = [em_y(ZQ, r, ANG, Y_FITA_QUADRIL + LARGURA_FITA / 2) for r in (r_corpo, P.R_ESPIRAL_PERNA - 0.5)]
    mais("Elo do quadril: rasgo do disco", 1,
         chato(pts, lambda p: tang, largura=LARGURA_FITA, espessura=ESP_FITA), pts)
    mais("Espiral da frente do quadril (fita)", 2, forma_espiral("Quadril, frente"), None,
         espiral("Quadril, frente")["comprimento"])

    # ---- suporte do giro (elo 2)
    y_can = Y_CQ + F_CAN - ESP_FITA / 2 - 0.2
    pts = [(-R_CUBO - 1.0, y_can, ZQ), (-30.5, y_can, ZQ)]
    mais("Suporte do giro: canaleta, do cubo para trás", 2, fita(pts, para_y), pts)
    z_topo = Z_GIRO + RS00.l_corpo + RS00.l_tampa        # alto do atuador de giro
    junto = (-36.6, YQ + 12.5, z_topo - 5.5)             # ao lado da reserva do plugue
    pts = [(-32.8, y_can + 0.5, ZQ - 2.0), (-33.5, y_can + 1.2, ZQ - 10.0), (-33.3, y_can + 1.5, ZQ - 28.0),
           (-33.5, y_can, z_topo + 5.0), (-34.5, YQ + 24.0, z_topo - 2.0), junto]
    mais("Suporte do giro: por trás da chapa, até o atuador de giro", 2, tubo(pts, D_FEIXE), pts)
    pts = [junto, (-33.5, YQ + 5.0, z_topo - 6.5)]
    mais("Derivação do atuador de giro", 2, tubo(pts, D_FEIXE), pts)
    pts = [junto, (-36.8, YQ + 11.0, z_topo - 12.0), (-36.4, YQ + 6.0, z_topo - 15.0), PRESO_GIRO_CIMA]
    mais("Suporte do giro: do atuador de giro ao trecho solto", 2, tubo(pts, D_FEIXE), pts)
    pts = vao_giro(0.0)
    mais("Solto, giro da coxa", 3, solido_giro(0.0), pts)

    # ---- coxa (elo 3)
    y_can = Y_CJ + F_CAN - ESP_FITA / 2 - 0.2
    z_alto = ZJ + P.ALTO_CANALETA_COXA
    pts = [PRESO_GIRO_BAIXO, (-35.0, YQ + 2.0, Z_GIRO - 33.0), (-28.0, YQ + 16.0, z_alto + 6.0),
           (-14.0, YQ + 27.0, z_alto + 4.5), (-4.5, Y_CJ - 3.2, z_alto + 4.5)]
    mais("Coxa: do giro à canaleta do joelho", 3, tubo(pts, D_FEIXE), pts)
    pts = [(0.0, y_can, z_alto - 1.5), (0.0, y_can, ZJ + R_CUBO + 1.0)]
    mais("Coxa: canaleta, até o cubo do joelho", 3, fita(pts, para_y), pts)
    mais("Espiral do joelho (fita)", 4, forma_espiral("Joelho"), None, espiral("Joelho")["comprimento"])

    # ---- canela (elo 4)
    pts = [em_y(ZJ, r, ANG, Y_FITA_JOELHO + LARGURA_FITA / 2) for r in (P.R_ESPIRAL_PERNA - 0.5, r_corpo)]
    mais("Canela: rasgo do disco", 4,
         chato(pts, lambda p: tang, largura=LARGURA_FITA, espessura=ESP_FITA), pts)
    y_degrau = YJ - RS06.l_corpo
    z_haste = ZA - R00 - 1.0                 # alto do piso da canela
    pts = [em_y(ZJ, r_corpo, ANG, y) for y in (YJ + E_DISCO - 1.5, YJ - 6.0, y_degrau + 3.0)]
    mais("Canela: deitado no corpo do atuador do joelho", 4, fita(pts, radial), pts)
    # em volta da tampa do atuador do joelho e para baixo, para dentro da
    # canela, logo atrás da reserva do plugue
    junto = (-8.0, y_degrau - 4.0, ZJ - 52.5)
    pts = [em_y(ZJ, r_corpo + 1.4, ANG, y_degrau + 3.5), em_y(ZJ, r_corpo + 1.75, -133.0, y_degrau - 1.0),
           em_y(ZJ, r_tampa + 3.0, -130.0, y_degrau - 4.5), em_y(ZJ, r_tampa, -122.0, y_degrau - 4.5),
           em_y(ZJ, r_tampa + 0.5, -113.0, y_degrau - 5.0), em_y(ZJ, 44.0, -110.0, y_degrau - 5.0),
           em_y(ZJ, 52.0, -107.0, y_degrau - 4.5), junto]
    mais("Canela: em volta da tampa do atuador do joelho, até embaixo do plugue", 4, tubo(pts, D_FEIXE), pts)
    pts = [junto, (-3.0, y_degrau - 5.0, ZJ - 49.5), (0.0, y_degrau - 5.0, ZJ - 45.0)]
    mais("Derivação do atuador do joelho", 4, tubo(pts, D_FEIXE), pts)
    # o atuador lateral do tornozelo fica logo abaixo, com o plugue para cima
    pts = [junto, (4.0, YQ - 17.0, ZJ - 52.0), (12.0, YQ - 12.5, ZJ - 50.5), (19.0, YQ - 7.5, ZJ - 50.0),
           (20.5, YQ - 3.0, ZJ - 51.5)]
    mais("Derivação do atuador lateral do tornozelo", 4, tubo(pts, D_FEIXE), pts)
    # o atuador lateral enche a canela: entre ele e a parede sobram 2,5 mm do
    # lado de dentro da perna, e menos que isso pela frente. Os fios descem
    # lado a lado, deitados na parede de dentro, que tem ali um rebaixo raso;
    # embaixo do atuador eles atravessam o piso por um furo, ao lado da haste
    xr = (P.RELEVO_CANELA[0] + P.RELEVO_CANELA[1]) / 2

    def rente(z):
        # a parede não é reta: vale o ponto mais saliente dela na largura da fita
        parede = max(parede_canela(xr + dx, z + dz) for dx in (-3.6, 0.0, 3.6) for dz in (-2.0, 0.0, 2.0))
        return (xr, parede + 0.5 + ESP_FITA / 2, z)

    z_cima, z_baixo = ZA + 20.0, ZA - 20.0
    alto = rente(z_cima)
    pts = [junto, (xr - 1.5, alto[1] + 4.0, z_cima + 9.0), (xr, alto[1] + 1.6, z_cima + 2.5)]
    mais("Canela: do joelho à parede de dentro", 4, tubo(pts, D_FEIXE), pts)
    pts = [rente(z_cima - 4.0 * i) for i in range(int((z_cima - z_baixo) / 4.0) + 1)]
    mais("Canela: deitado na parede, ao lado do atuador lateral do tornozelo (fita)", 4,
         fita(pts, para_y), pts)
    xf, yf = P.FURO_PISO_CANELA[:2]
    pts = [(xr, pts[-1][1] + 1.6, z_baixo - 1.0), (xr - 2.0, yf - 4.0, z_haste + 4.5), (xf, yf, z_haste + 1.7),
           (xf, yf + 0.8, z_haste - 5.5)]
    mais("Canela: pelo canto de baixo, até o furo do piso", 4, tubo(pts, D_FEIXE), pts)
    pts = [(xf, yf + 1.2, z_haste - 7.0), (xf, PRESO_HASTE[1], z_haste - 16.0), PRESO_HASTE]
    mais("Canela: ao lado da haste do tornozelo", 4,
         chato(pts, para_y, largura=CHATO[0], espessura=CHATO[1]), pts)
    pts = vao_tornozelo(0.0)
    mais("Solto, lado do tornozelo", 5, solido_tornozelo(0.0), pts)

    # ---- berço do tornozelo (elo 5): o sapato sobe e desce em volta do atuador
    # da frente do tornozelo e só deixa livres 3,5 mm em volta dele. Os fios
    # descem lado a lado, deitados no corpo do atuador, da frente até o plugue
    r_fita = R00 + 0.3 + ESP_FITA / 2
    y_pl = YF - RS00.l_corpo - RS00.l_tampa + 6.5          # meio do plugue
    y_alto = PRESO_TORNOZELO_B[1] - 0.5

    def em_volta(p):
        return (p.X, 0.0, p.Z - ZT)

    angulos = list(range(46, -67, -4)) + [-67]
    pts = [em_y(ZT, r_fita, g, y_pl + (y_alto - y_pl) * max(0.0, (g + 20.0) / 66.0)) for g in angulos]
    mais("Berço: deitado no atuador da frente do tornozelo, até o plugue (fita)", 5, fita(pts, em_volta), pts)
    pts = [em_y(ZT, r_fita, g, y_pl) for g in (-67, -72, -76, -80, -84)]
    mais("Derivação do atuador da frente do tornozelo", 5, fita(pts, em_volta), pts)
    return lista
