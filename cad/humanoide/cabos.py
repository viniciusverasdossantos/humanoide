"""Caminho dos cabos do braço esquerdo, do peito ao antebraço, com as juntas
em zero. O direito sai por espelhamento.

Os atuadores não são vazados: o cabo não passa pelo eixo de nenhuma junta.
Cada junta é cruzada de um jeito, conforme o espaço que existe em volta dela:

- frente do ombro (240°): espiral de fita dentro do colar, como uma mola de
  relógio. Uma ponta é presa no anel do peito, a outra no cubo do suporte;
- lado do ombro (108°): os fios passam deitados por baixo da luva do atuador
  lateral, paralelos ao eixo. Eles torcem e enrolam um pouco na luva, em vez
  de dobrar;
- giro do braço (180°): os fios descem do piso do braço, passam por baixo do
  cubo do garfo e são presos no garfo quase em cima do eixo. É ali que eles
  dobram; o comprimento quase não muda;
- cotovelo (120°): só o cabo dos servos, com um laço solto no vão entre o
  atuador do cotovelo e o teto do antebraço;
- punho (90° para cada lado): só o cabo do servo dos dedos. Ele sobe da mão
  por um rasgo no pescoço dela, sai de lado por um rasgo do prato do punho e
  vai solto até uma presilha no pé do vão ao lado do servo do punho. Quando
  a mão gira, ele enrola na borda do prato; com a mão no meio, sobra e faz
  um laço para cima, nesse vão.

Entre as juntas o cabo é preso na peça. As medidas dos fios são estimativas,
a conferir com os fios comprados.
"""
import math

from build123d import Box, Circle, Plane, Polygon, Pos, Rot, Spline, Vector, extrude, sweep

from . import parametros as P
from .atuadores import RS00, STS3215
from .esqueleto import ESP, FOLGA, LIMITES_BRACO, REPOUSO_BRACO
from .perfil import perfil_braco, perfil_gola_braco, z_giro_braco

# fios soltos de silicone, e não um cabo com capa: 4 de 20 AWG (energia e
# CAN) e 3 de 26 AWG (servos do punho e da mão). Diâmetro de cada um, com a capa
FIO_GROSSO, FIO_FINO = 1.8, 1.3
N_GROSSOS, N_FINOS = 4, 3
LARGURA_FITA = N_GROSSOS * FIO_GROSSO + N_FINOS * FIO_FINO      # os sete lado a lado
D_FEIXE = 6.5        # os sete juntos, redondos, com malha
D_ATUADOR = 4.5      # os quatro grossos, até o plugue de um atuador
D_SERVOS = 4.0       # os três finos
D_TRES = 3.0         # os três finos juntos, sem malha: do servo do punho ao dos dedos
# os sete em duas camadas: os grossos embaixo, os finos em cima
CHATO = (N_GROSSOS * FIO_GROSSO, FIO_GROSSO + FIO_FINO)
PASSO_ESPIRAL = FIO_GROSSO + 0.3    # de uma volta da espiral para a seguinte

YS, ZS, ZC = P.Y_OMBRO, P.Z_OMBRO, P.Z_COTOVELO
LT = P.TRONCO_LARGURA / 2
Y_OP = LT - ESP                              # face do atuador da frente do ombro
Y_SELA = LT + FOLGA + P.COLAR_OMBRO          # face da sela do suporte do ombro
Z_GB = z_giro_braco()                        # face do atuador de giro
COMP = RS00.l_corpo + RS00.l_tampa
RAIO = RS00.d_corpo / 2
Y_COT = YS + COMP / 2 - P.DESVIO_COTOVELO    # face do atuador do cotovelo

# ---- lado do ombro: (x, ângulo em volta do eixo, raio), ângulo a partir de +Y, subindo
R_LUVA = P.RAIO_LUVA + 0.2 + CHATO[1] / 2    # meio do feixe deitado na luva
PRESO_LUVA = (13.0, 241.0, R_LUVA)           # na lingueta da luva (suporte do ombro)
PRESO_BRACO = (-29.0, 224.0, R_LUVA)         # onde o feixe solto acaba, do lado do braço
PRESO_COLUNA = (-32.5, 224.0, 36.5)          # preso na face da coluna do braço
# ---- giro do braço: (raio a partir do eixo, altura) dos fios que descem do
# rasgo do piso, do lado do tronco, até entrar embaixo do cubo do garfo
RAMPA_GIRO = [(27.0, 612.5), (26.6, 609.0), (25.0, 606.0), (22.3, 602.3), (19.0, 599.95)]
Z_PIVO = 599.9                               # altura em que os fios passam embaixo do cubo
SAIDA_CUNHA = (0.0, 4.0)                     # onde a canaleta da cunha acaba: x e y a partir do eixo
R_CANALETA = RAIO + 4.0                      # o cabo na canaleta, a partir do eixo do cotovelo
# ---- cotovelo: canto de baixo e de trás da chapa de lado do garfo, e o furo do teto do antebraço
PRESO_GARFO = (-33.5, Y_COT - 3.0, ZC + 3.0)
FURO_ANTEBRACO = (-12.0, YS, ZC - P.ALTO_ANTEBRACO)
# ---- punho e mão: alturas, de baixo para cima
Z_PALMA = P.Z_PUNHO + P.Z_PALMA                              # alto da palma
Z_PRATO = Z_PALMA + 0.3 + P.PISO_PUNHO + P.FOLGA_PUNHO       # face de baixo do prato
Z_MEIO_PRATO = Z_PRATO + P.PRATO_PUNHO[1] / 2
Z_SERVO_PUNHO = Z_PRATO + P.PRATO_PUNHO[1] + STS3215.h_disco
Z_TRAVESSA = Z_SERVO_PUNHO + STS3215.altura + 0.3 + P.TRAVESSA_PUNHO     # face de cima
Z_EIXO_DEDOS = Z_PALMA - P.TETO_PALMA - 0.1 - STS3215.tras
ANG_RASGO = P.RASGO_CABO_PUNHO[0]                            # direção do rasgo do punho
R_RASGO = P.RASGO_CABO_PUNHO[2] + D_TRES / 2 + 0.2           # o cabo no fundo do rasgo
R_ENROLA_PUNHO = P.PRATO_PUNHO[0] / 2 + FIO_FINO / 2 + 0.15  # o cabo enrolado na borda do prato
# presilha do punho, no pé do vão entre o servo do punho e a tampa do
# antebraço: (x, y) a partir do eixo do punho. Fica na direção do rasgo
PRESO_PUNHO = (-14.7, -14.7)
LIMITES_PUNHO = (-90.0, 90.0)        # giro da mão; positivo: para a esquerda, visto de cima


def tubo(pontos, d):
    """Cabo redondo de diâmetro d passando pelos pontos."""
    caminho = Spline(*pontos)
    t = caminho % 0
    return sweep(Plane(origin=pontos[0], z_dir=(t.X, t.Y, t.Z)) * Circle(d / 2), path=caminho)


def chato(pontos, normal, largura=CHATO[0], espessura=CHATO[1]):
    """Feixe achatado passando pelos pontos: uma caixa por trecho. `normal`
    dá, para cada ponto, a direção da espessura."""
    s = None
    for a, b in zip(pontos, pontos[1:]):
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-6:
            continue
        x = d.normalized()
        n = Vector(normal((a + b) / 2))
        z = (n - x * n.dot(x)).normalized()
        caixa = Plane(origin=(a + b) / 2, x_dir=x, z_dir=z) * Box(d.length + espessura, largura, espessura)
        s = caixa if s is None else s + caixa
    return s


def comprimento(pontos):
    return sum(math.dist(a, b) for a, b in zip(pontos, pontos[1:]))


def em_volta_do_ombro(x, graus, raio):
    """Ponto em volta do eixo em que o braço abre (ombro, lado)."""
    a = math.radians(graus)
    return (x, YS + raio * math.cos(a), ZS + raio * math.sin(a))


def do_eixo_do_ombro(p):
    return (0.0, p.Y - YS, p.Z - ZS)


def para_cima(p):
    return (0.0, 0.0, 1.0)


# ------------------------------------------------------------ frente do ombro
def espiral_colar(curso=None, margem=0.15):
    """Espiral de fita dentro do colar. Enrolada no cubo ela dá mais voltas do
    que encostada na parede de fora; a diferença é o quanto a junta pode
    girar. Devolve o comprimento que dá o curso da junta mais a margem (em
    voltas), e as voltas e os raios nas duas pontas do curso."""
    if curso is None:
        curso = LIMITES_BRACO[0][1] - LIMITES_BRACO[0][0]
    r_cubo = 18.0
    r_parede = P.R_COLAR_OMBRO - P.PAREDE_COLAR
    p = PASSO_ESPIRAL

    # a fita enrolada ocupa uma coroa: comprimento x passo = área da coroa
    def voltas_no_cubo(L):         # L = 2 pi (n r + p n^2 / 2), r = raio do cubo
        return (-r_cubo + math.sqrt(r_cubo ** 2 + p * L / math.pi)) / p

    def voltas_na_parede(L):       # L = 2 pi (n r - p n^2 / 2), r = raio da parede
        return (r_parede - math.sqrt(max(0.0, r_parede ** 2 - p * L / math.pi))) / p

    L = 100.0
    while voltas_no_cubo(L) - voltas_na_parede(L) < curso / 360.0 + margem:
        L += 1.0
    n1, n2 = voltas_no_cubo(L), voltas_na_parede(L)
    return dict(comprimento=L, curso=curso, voltas_cubo=n1, voltas_parede=n2,
                r_cubo=r_cubo, r_parede=r_parede, fora_no_cubo=r_cubo + n1 * p,
                dentro_na_parede=r_parede - n2 * p, fundura=P.COLAR_OMBRO + FOLGA - P.ABA_COLAR,
                largura=LARGURA_FITA, folga_voltas=n1 - n2 - curso / 360.0)


def forma_espiral():
    """A espiral no meio do curso, para desenho: metade das voltas a mais."""
    e = espiral_colar()
    n = (e["voltas_cubo"] + e["voltas_parede"]) / 2
    r0, r1 = e["r_cubo"] + PASSO_ESPIRAL / 2, e["r_parede"] - PASSO_ESPIRAL / 2
    passos = int(n * 48)
    dentro, fora = [], []
    for i in range(passos + 1):
        f = i / passos
        ang = math.radians(-20.0) + 2 * math.pi * n * f       # sai do cubo no rasgo da aba
        r = r0 + (r1 - r0) * f
        dentro.append(((r - FIO_GROSSO / 2) * math.cos(ang), (r - FIO_GROSSO / 2) * math.sin(ang)))
        fora.append(((r + FIO_GROSSO / 2) * math.cos(ang), (r + FIO_GROSSO / 2) * math.sin(ang)))
    fita = Polygon(*(dentro + fora[::-1]), align=None)
    # plano XZ com a normal para +Y: x do desenho = X, y do desenho = Z
    plano = Plane(origin=(0, LT + 0.7, ZS), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(plano * fita, amount=LARGURA_FITA, dir=(0, 1, 0))


# -------------------------------------------------------------- lado do ombro
def vao_ombro(abre):
    """Fios soltos por baixo da luva do atuador lateral do ombro, esticados,
    com o braço aberto `abre` graus: uma hélice rente à luva, da lingueta,
    que não gira, até a coluna do braço, que gira."""
    x0, a0, r0 = PRESO_LUVA
    x1, a1, r1 = PRESO_BRACO
    n = 14
    return [em_volta_do_ombro(x0 + (x1 - x0) * i / n, a0 + (a1 + abre - a0) * i / n,
                              r0 + (r1 - r0) * i / n) for i in range(n + 1)]


def solido_ombro(abre):
    return chato(vao_ombro(abre), do_eixo_do_ombro)


# -------------------------------------------------------------- giro do braço
def vao_giro(gira):
    """Fios soltos entre o rasgo do piso do braço e a canaleta da cunha do
    garfo, com o braço girado `gira` graus. Do rasgo até embaixo do cubo eles
    não se mexem em relação ao braço; a ponta presa no garfo é que gira, a
    4 mm do eixo, e é ali que eles dobram."""
    g = math.radians(gira)
    fx, fy = SAIDA_CUNHA
    p0 = (fx * math.cos(g) - fy * math.sin(g), fx * math.sin(g) + fy * math.cos(g))
    rumo = (math.sin(g), -math.cos(g))                  # para onde o cabo sai da canaleta
    c1 = (p0[0] + 8.0 * rumo[0], p0[1] + 8.0 * rumo[1])
    c2, p3 = (0.0, -7.0), (0.0, -14.0)
    pts = []
    for i in range(11):
        t = i / 10
        k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        x = k[0] * p0[0] + k[1] * c1[0] + k[2] * c2[0] + k[3] * p3[0]
        y = k[0] * p0[1] + k[1] * c1[1] + k[2] * c2[1] + k[3] * p3[1]
        pts.append((x, YS + y, Z_PIVO))
    pts += [(0.0, YS - r, z) for r, z in reversed(RAMPA_GIRO)]
    return pts


def solido_giro(gira):
    return chato(vao_giro(gira), para_cima)


# ------------------------------------------------------------------- cotovelo
def vao_cotovelo(dobra, raio=RAIO + 0.5 + D_SERVOS / 2):
    """Cabo dos servos esticado do garfo até o furo do teto do antebraço,
    com o cotovelo dobrado `dobra` graus. Passa por baixo do atuador do
    cotovelo e encosta nele quando a reta não cabe."""
    d = math.radians(dobra)
    ax, az = PRESO_GARFO[0], PRESO_GARFO[2] - ZC
    hx0, hz0 = FURO_ANTEBRACO[0], FURO_ANTEBRACO[2] - ZC
    hx, hz = hx0 * math.cos(d) - hz0 * math.sin(d), hx0 * math.sin(d) + hz0 * math.cos(d)
    ang_a = math.degrees(math.atan2(az, ax)) % 360
    ang_h = math.degrees(math.atan2(hz, hx)) % 360
    if ang_h < ang_a:
        ang_h += 360
    toca_a = ang_a + math.degrees(math.acos(raio / math.hypot(ax, az)))
    toca_h = ang_h - math.degrees(math.acos(raio / math.hypot(hx, hz)))
    pts = [(ax, az)]
    if toca_h > toca_a:
        n = max(2, int((toca_h - toca_a) / 10))
        pts += [(raio * math.cos(math.radians(toca_a + (toca_h - toca_a) * i / n)),
                 raio * math.sin(math.radians(toca_a + (toca_h - toca_a) * i / n)))
                for i in range(n + 1)]
    else:
        pts.append(((ax + hx) / 2, (az + hz) / 2))
    pts.append((hx, hz))
    y0, y1 = PRESO_GARFO[1], FURO_ANTEBRACO[1]
    return [(x, y0 + (y1 - y0) * i / (len(pts) - 1), ZC + z) for i, (x, z) in enumerate(pts)]


def solido_cotovelo(dobra):
    return tubo(vao_cotovelo(dobra), D_SERVOS)


# ---------------------------------------------------------------------- punho
def em_volta_do_punho(graus, raio, z):
    a = math.radians(graus)
    return (raio * math.cos(a), YS + raio * math.sin(a), z)


def em_pe(pontos, altura=N_FINOS * FIO_FINO, espessura=FIO_FINO):
    """Os três fios um em cima do outro, passando pelos pontos, que ficam
    todos na mesma altura: uma caixa por trecho."""
    s = None
    for a, b in zip(pontos, pontos[1:]):
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-6:
            continue
        caixa = (Plane(origin=(a + b) / 2, x_dir=d.normalized(), z_dir=(0, 0, 1))
                 * Box(d.length + espessura, espessura, altura))
        s = caixa if s is None else s + caixa
    return s


def vao_punho(gira):
    """Fios soltos entre a presilha do punho e a boca do rasgo do prato,
    esticados, com a mão girada `gira` graus. A boca gira com a mão. Perto do
    meio do curso o caminho é uma reta; mais longe, o cabo enrola na borda do
    prato até o ponto de onde enxerga a presilha."""
    fx, fy = PRESO_PUNHO
    r_p, a_p = math.hypot(fx, fy), math.degrees(math.atan2(fy, fx)) % 360
    boca = ANG_RASGO + gira
    meio = math.degrees(math.acos(R_ENROLA_PUNHO / r_p))   # até onde a presilha enxerga a borda
    pts = [(fx, YS + fy, Z_MEIO_PRATO)]
    if abs(boca - a_p) > meio:
        a0 = a_p + math.copysign(meio, boca - a_p)
        n = max(2, int(abs(boca - a0) / 8.0) + 1)
        pts += [em_volta_do_punho(a0 + (boca - a0) * k / n, R_ENROLA_PUNHO, Z_MEIO_PRATO)
                for k in range(n + 1)]
    else:
        pts.append(em_volta_do_punho(boca, R_ENROLA_PUNHO, Z_MEIO_PRATO))
    return pts


def solido_punho(gira):
    return em_pe(vao_punho(gira))


def cursos_punho(extra=3.0):
    """Trecho solto do punho ao longo do giro da mão: comprimento esticado em
    cada ângulo, comprimento a cortar e sobra com a mão no meio."""
    a0, a1 = LIMITES_PUNHO
    angulos = [a0 + (a1 - a0) * i / 12 for i in range(13)]
    esticado = {a: comprimento(vao_punho(a)) for a in angulos}
    cortar = max(esticado.values()) + extra
    return dict(esticado=esticado, cortar=cortar, sobra_no_meio=cortar - esticado[0.0])


def trechos_punho():
    """Cabos dentro do antebraço e da mão, com a mão no meio do giro:
    (nome, elo, sólido, comprimento). O cabo do braço acaba num conector do
    servo do punho; do outro conector sai o cabo do servo dos dedos."""
    sv = STS3215
    x_con = -(sv.conectores[0] + sv.conectores[1]) / 2          # meio dos conectores
    z_plugue = Z_SERVO_PUNHO + sv.altura + sv.reserva_plugue + 0.2    # alto da reserva do plugue
    fx, fy = PRESO_PUNHO
    lista = []
    # cabo do braço: do furo do teto ao conector do lado de fora
    pts = [FURO_ANTEBRACO, (FURO_ANTEBRACO[0], YS, FURO_ANTEBRACO[2] - 10.0),
           (x_con + 0.8, YS + 3.0, z_plugue + 12.0), (x_con, YS + 5.0, z_plugue + 4.0),
           (x_con, YS + 5.0, z_plugue)]
    lista.append(("Antebraço: do furo do teto ao plugue do servo do punho", 4,
                  tubo(pts, D_SERVOS), comprimento(pts)))
    # cabo do servo dos dedos: sai do conector do lado do tronco, passa por
    # cima da travessa e desce pelo vão entre o servo e a tampa do antebraço
    pts = [(x_con, YS - 5.0, z_plugue), (x_con, YS - 5.0, z_plugue + 3.5),
           (x_con - 0.3, YS - 9.5, z_plugue + 5.0), (fx + 0.2, YS - 13.2, Z_TRAVESSA + 3.1),
           (fx, YS + fy - 0.3, Z_TRAVESSA - 0.4), (fx, YS + fy, Z_TRAVESSA - 8.0),
           (fx, YS + fy, Z_SERVO_PUNHO + 4.0), (fx, YS + fy, Z_MEIO_PRATO)]
    lista.append(("Antebraço: do plugue do servo do punho à presilha do punho, ao lado do servo",
                  4, tubo(pts, D_TRES), comprimento(pts)))
    pts = vao_punho(0.0)
    lista.append(("Solto, punho (esticado)", 4, solido_punho(0.0), comprimento(pts)))
    # mão: do rasgo do prato para dentro, pelo rasgo do pescoço para baixo,
    # pela passagem do teto, pelo canal ao lado do ressalto de baixo do servo
    # dos dedos e pelo rebaixo, até o plugue
    x_can = -sv.altura / 2 + 0.3                 # no vão entre a tampa do servo e a parede
    y_can = YS - sv.largura / 2 + 1.65
    z_con = Z_EIXO_DEDOS + sv.conectores[1]      # alto do conector do servo dos dedos
    z_teto = Z_PALMA - P.TETO_PALMA
    no_rasgo = [em_volta_do_punho(ANG_RASGO, r, z) for r, z in (
        (P.PRATO_PUNHO[0] / 2, Z_MEIO_PRATO), (12.0, Z_MEIO_PRATO), (10.0, Z_MEIO_PRATO - 0.6),
        (R_RASGO, Z_PRATO - 0.5), (R_RASGO, Z_PALMA + 2.5), (R_RASGO + 0.2, Z_PALMA + 0.4),
        (10.3, Z_PALMA - 1.1), (11.4, Z_PALMA - 1.7))]
    pts = no_rasgo + [(-10.6, YS - 9.8, z_teto + 3.6), (-13.5, YS - 10.4, z_teto + 1.9),
                      (-16.6, YS - 10.7, z_teto + 0.6), (x_can, y_can, z_teto - 2.5),
                      (x_can, y_can, z_con + 6.3), (x_can - 0.1, y_can + 0.1, z_con + 4.4),
                      (x_can - 0.2, YS - 8.6, z_con + 1.8), (x_can - 0.2, YS - 5.6, z_con + 1.5),
                      (x_can - 0.2, YS - 5.0, z_con + 0.1)]
    lista.append(("Mão: do rasgo do prato do punho ao plugue do servo dos dedos", 4,
                  tubo(pts, D_TRES), comprimento(pts)))
    return lista


VAOS = {"Ombro, lado": (1, vao_ombro, solido_ombro, 3.0),
        "Braço, giro": (2, vao_giro, solido_giro, 2.0),
        "Cotovelo": (3, vao_cotovelo, solido_cotovelo, 5.0)}


def cursos():
    """Para cada junta do braço, o comprimento do trecho solto esticado em
    cada ponta do curso e no repouso, o comprimento a cortar e a sobra."""
    r = {}
    for nome, (junta, vao, _, extra) in VAOS.items():
        a0, a1 = LIMITES_BRACO[junta]
        angulos = [a0 + (a1 - a0) * i / 12 for i in range(13)]
        esticado = {a: comprimento(vao(a)) for a in angulos}
        cortar = max(esticado.values()) + extra
        repouso = comprimento(vao(REPOUSO_BRACO[junta]))
        r[nome] = dict(junta=junta, esticado=esticado, cortar=cortar, repouso=repouso,
                       sobra_repouso=cortar - repouso,
                       sobra_maxima=cortar - min(esticado.values()))
    return r


# ------------------------------------------------------- trechos presos, em zero
def rente_ao_cotovelo(x, r=R_CANALETA):
    """Altura do cabo que contorna o atuador do cotovelo, na posição x."""
    return ZC + math.sqrt(r * r - x * x)


def trechos():
    """Trechos do cabo com as juntas em zero: (nome, elo, sólido, comprimento).
    Os soltos entram na posição de zero, esticados."""
    r_c, ang_c, e_c, l_c = P.RASGO_COLAR
    a = math.radians(ang_c)
    lista = []
    # do peito para o colar, pelo rasgo do disco do ombro
    fita = (Pos(r_c * math.cos(a), Y_OP + ESP / 2 - 6, ZS + r_c * math.sin(a))
            * Rot(0, -ang_c, 0) * Box(FIO_GROSSO, ESP + 14.0, LARGURA_FITA))
    lista.append(("Peito ao colar (fita)", 0, fita, ESP + 14.0))
    e = espiral_colar()
    lista.append(("Espiral do colar (fita)", 1, forma_espiral(), e["comprimento"]))
    # suporte do ombro: do rasgo da aba até a lingueta, por baixo da sela
    r_a, ang_a = P.RASGO_ABA[:2]
    saida = (r_a * math.cos(math.radians(ang_a)), Y_SELA + 1.0, ZS + r_a * math.sin(math.radians(ang_a)))
    pts = [saida, (17.2, Y_SELA + 4.5, ZS - 9.0)]
    pts += [em_volta_do_ombro(17.2, g, 34.6) for g in (205, 214, 223, 232, 241)]
    lista.append(("Suporte do ombro: da aba à lingueta", 1, tubo(pts, D_FEIXE), comprimento(pts)))
    pts = [em_volta_do_ombro(17.2, g, 34.6) for g in (241, 247, 253, 258)]
    lista.append(("Derivação do atuador lateral do ombro", 1, tubo(pts, D_ATUADOR), comprimento(pts)))
    pts = vao_ombro(0.0)
    lista.append(("Solto, lado do ombro", 2, solido_ombro(0.0), comprimento(pts)))
    # braço: da coluna para o lado do tronco, por cima do atuador de giro
    q = em_volta_do_ombro(*PRESO_COLUNA)
    z_cima = Z_GB + COMP + 1.0 + D_FEIXE / 2 + 0.6
    pts = [q, (q[0] + 2.5, q[1] + 1.0, z_cima + 5.0), (-24.0, YS - 26.0, z_cima),
           (-12.0, YS - 27.0, z_cima), (-3.0, YS - 27.2, z_cima)]
    lista.append(("Braço: por cima do atuador de giro", 2, tubo(pts, D_FEIXE), comprimento(pts)))
    pts = [(-24.0, YS - 26.0, z_cima), (-30.0, YS - 14.0, z_cima - 0.5), (-33.5, YS - 3.0, Z_GB + COMP - 2.0)]
    lista.append(("Derivação do atuador de giro", 2, tubo(pts, D_ATUADOR), comprimento(pts)))
    # descida do lado do tronco, com os fios lado a lado entre o atuador e a casca
    # em arco, rentes ao corpo do atuador: os três finos no meio, onde a folga
    # até a casca é menor, e dois grossos de cada lado
    alto = COMP + 1.0
    r0 = RAIO + 0.2
    meio = math.degrees(N_FINOS * FIO_FINO / 2 / r0)
    borda = math.degrees(LARGURA_FITA / 2 / r0)
    fita = None
    for a0, a1, esp in ((270 - borda, 270 - meio, FIO_GROSSO), (270 - meio, 270 + meio, FIO_FINO),
                        (270 + meio, 270 + borda, FIO_GROSSO)):
        arco = [a0 + (a1 - a0) * i / 6 for i in range(7)]
        pontos = [(r0 * math.cos(math.radians(g)), YS + r0 * math.sin(math.radians(g))) for g in arco]
        pontos += [((r0 + esp) * math.cos(math.radians(g)), YS + (r0 + esp) * math.sin(math.radians(g)))
                   for g in reversed(arco)]
        parte = extrude(Plane.XY.offset(Z_GB) * Polygon(*pontos, align=None), amount=alto, dir=(0, 0, 1))
        fita = parte if fita is None else fita + parte
    lista.append(("Braço: descida ao lado do atuador de giro (fios lado a lado)", 2, fita, alto + 8.0))
    pts = vao_giro(0.0)
    lista.append(("Solto, giro do braço", 3, solido_giro(0.0), comprimento(pts)))
    # garfo: os fios entram na canaleta da cunha deitados, fazem a curva e
    # contornam o atuador do cotovelo para trás
    cx, cy = SAIDA_CUNHA
    larg, r_curva, y_reta, _ = P.CANALETA_CUNHA
    curva = [(-r_curva + r_curva * math.cos(math.radians(t)), y_reta - r_curva + r_curva * math.sin(math.radians(t)))
             for t in (0.0, 22.5, 45.0)]
    pts = [(cx, YS + cy, Z_PIVO)] + [(x, YS + y, Z_PIVO - 1.6 * i / 2) for i, (x, y) in enumerate(curva)]
    lista.append(("Garfo: entrada da canaleta", 3, chato(pts, para_cima), comprimento(pts)))
    x_d = -R_CANALETA * math.sin(math.radians(P.PLUGUE_COTOVELO))      # onde sai o cabo do cotovelo
    deriva = (x_d, YS + y_reta, rente_ao_cotovelo(x_d))
    pts = [pts[-1], (-4.32, YS + y_reta - 0.53, rente_ao_cotovelo(4.32, R_CANALETA + 0.4)),
           (-7.0, YS + y_reta, rente_ao_cotovelo(7.0)), (-13.0, YS + y_reta, rente_ao_cotovelo(13.0)), deriva]
    lista.append(("Garfo: canaleta, até a saída do cabo do cotovelo", 3, tubo(pts, D_FEIXE), comprimento(pts)))
    # cabo do atuador do cotovelo: sai de lado e segue rente ao corpo até o plugue
    pts = [deriva, (x_d, YS + y_reta - 6.0, deriva[2]), (x_d, YS - 8.0, deriva[2]),
           (x_d, Y_COT - 42.5, deriva[2])]
    lista.append(("Derivação do atuador do cotovelo", 3, tubo(pts, D_ATUADOR), comprimento(pts)))
    # cabo dos servos: continua na canaleta, sai por baixo da cunha, que acaba
    # 16 mm acima do eixo do cotovelo, e vai até a chapa de lado
    pts = [deriva, (-23.5, YS + y_reta, rente_ao_cotovelo(23.5)), (-28.15, YS + y_reta, rente_ao_cotovelo(28.15)),
           (-30.9, YS + y_reta, rente_ao_cotovelo(30.9)), (-33.6, YS + y_reta + 1.0, ZC + 9.0), PRESO_GARFO]
    lista.append(("Garfo: cabo dos servos, por trás do cotovelo", 3, tubo(pts, D_SERVOS), comprimento(pts)))
    pts = vao_cotovelo(0.0)
    lista.append(("Solto, cotovelo (esticado)", 4, solido_cotovelo(0.0), comprimento(pts)))
    return lista + trechos_punho()


def folga_descida():
    """Folga entre o atuador de giro e a casca do braço do lado do tronco, por
    onde os fios descem lado a lado: (posição ao longo da fita, folga) em mm,
    na altura mais apertada."""
    perfil = perfil_braco()
    pior = []
    for i in range(-5, 6):
        x = i * LARGURA_FITA / 10
        menor = 99.0
        for z in range(int(Z_GB), int(Z_GB + COMP) + 1, 4):
            y = YS
            while perfil.contem(x, y, z, folga=P.PELE_COXA) and y > YS - 60:
                y -= 0.05
            menor = min(menor, (YS - math.sqrt(RAIO ** 2 - x * x)) - y)
        pior.append((x, menor))
    return pior


def raio_livre_gola(z, graus):
    """Até onde a gola, menos a pele, vai a partir do eixo do giro."""
    perfil = perfil_gola_braco()
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    r = 0.0
    while perfil.contem(r * c, YS + r * s, z, folga=P.PELE_COXA) and r < 80:
        r += 0.1
    return r
