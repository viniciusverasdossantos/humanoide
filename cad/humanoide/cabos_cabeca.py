"""Caminho dos cabos da cabeça, da passagem do prato até o alto do mini PC.

Os cabos cruzam duas juntas, e nas duas ficam soltos:

- inclinação da cabeça (30° para cima e para baixo): dentro da cabeça os
  cabos descem presos numa guia curva pendurada no prato, com o centro no
  eixo de inclinação. Da ponta da guia eles vão soltos até a boca do túnel
  da bola do pescoço. A guia fica quase na mesma direção da boca do túnel,
  vista do eixo: é o que faz o trecho solto mudar pouco de comprimento;
- giro do pescoço (70° para cada lado): os cabos descem pelo túnel da bola
  e saem dele atrás do pescoço. Dali vão soltos até a presilha de dentro do
  peito, por uma abertura da casca atrás do pescoço. Com o pescoço virado,
  o trecho enrola em volta da coluna; com o pescoço reto, sobra e faz um
  laço atrás do pescoço.

Dentro do peito os cabos vão deitados, lado a lado, por cima do servo de
giro, passam para as costas por um rasgo na parede de cima do peito e
acabam em cima do mini PC.

As medidas dos fios são estimativas, a conferir com os fios comprados.
"""
import math

from build123d import Axis, Cylinder, Pos, Vector

from . import parametros as P
from .atuadores import STS3215
from .cabos import FIO_FINO, comprimento
from .cabos_perna import tubo
from .esqueleto import caixa, prato_cabeca

# fios finos de silicone, soltos: câmera (4), microfone (4), alto-falante (2)
# e servo de inclinação (3)
N_CABECA, N_SERVO = 10, 3
D_CABECA = 5.0          # os 10 da cabeça juntos, redondos, com malha
D_PESCOCO = 5.5         # os 13 juntos, redondos, com malha
D_INCLINA = 3.0         # os três do servo de inclinação juntos, sem malha
# deitados em duas camadas, como passam dentro do peito: largura e espessura
FITA = (7 * FIO_FINO, 2 * FIO_FINO)

EIXO_GIRO = Axis(Vector(0, 0, 0), Vector(0, 0, 1))
EIXO_INCLINA = Axis(Vector(0, 0, P.Z_INCLINA), Vector(0, 1, 0))
GIROS = (0.0, P.GIRA_CABECA, -P.GIRA_CABECA)
INCLINACOES = (0.0, P.INCLINA_CABECA, -P.INCLINA_CABECA)

ZC = P.Z_INCLINA
X_TUNEL = -(P.RAIO_PESCOCO + 1.0 + STS3215.largura / 2) / 2      # meio do canal do pescoço
Z_BOCA = ZC + 6.0 + 1.5             # boca de cima do túnel: 1,5 mm acima do alto da bola
Z_SAIDA = ZC - 19.0                 # saída de baixo do túnel, onde a bola acaba atrás
R_GUIA = P.GUIA_CABECA[0] - D_CABECA / 2       # raio do cabo deitado na face de dentro da guia
A_GUIA = P.GUIA_CABECA[3] - 2.0                # ângulo da presilha, na ponta da guia
# em volta da coluna do pescoço o cabo fica a este raio do eixo de giro
R_ENROLA = P.RAIO_PESCOCO + D_PESCOCO / 2 + 0.5
# presilha de dentro do peito, em cima do servo de giro, atrás do pescoço
Z_SERVO = P.Z_PESCOCO + 5.0
PRESILHA = (-27.0, 0.0, Z_SERVO + 1.1 + FITA[1] / 2)
# por onde a fita passa dentro do peito e das costas
# (x, z), no meio do robô. Ela começa a descer logo atrás do servo, porque a
# casca do peito arredonda para baixo no canto de trás
FITA_XZ = [(PRESILHA[0], PRESILHA[2]), (-35.5, PRESILHA[2]), (-43.0, 745.6), (-48.0, 744.2),
           (-52.0, 743.0), (-62.0, 743.0)]


def inclinar(p, graus):
    """Ponto da cabeça com a cabeça inclinada (positivo: olhando para baixo)."""
    a = math.radians(graus)
    x, z = p[0], p[2] - ZC
    return (x * math.cos(a) + z * math.sin(a), p[1], ZC - x * math.sin(a) + z * math.cos(a))


def girar(p, graus):
    """Ponto do pescoço com o pescoço virado (positivo: para a esquerda)."""
    a = math.radians(graus)
    return (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2])


def na_guia(graus):
    """Ponto do cabo na face de dentro da guia, a esse ângulo do eixo de inclinação."""
    a = math.radians(graus)
    return (R_GUIA * math.cos(a), 0.0, ZC + R_GUIA * math.sin(a))


def guia():
    """Trecho preso na guia, da presilha da ponta até acima do prato."""
    z0, z1 = prato_cabeca()
    a_fim = math.degrees(math.acos(-11.0 / R_GUIA))        # no meio da passagem do prato
    n = 8
    pts = [na_guia(A_GUIA + (a_fim - A_GUIA) * k / n) for k in range(n + 1)]
    pts.append((pts[-1][0], 0.0, z1 + 3.0))
    return pts


def vao_inclina(graus):
    """Trecho solto dentro da cabeça, da boca do túnel à ponta da guia. Com a
    cabeça olhando para cima a ponta da guia desce por trás da bola, e o cabo
    passa por cima da borda dela."""
    boca = (X_TUNEL, 0.0, Z_BOCA)
    ponta = inclinar(na_guia(A_GUIA), graus)
    pts = [boca]
    borda = (-math.sqrt(P.BOLA_PESCOCO ** 2 - 36.0) - 1.0, 0.0, ZC + 6.0 + D_CABECA / 2 + 1.2)
    # a reta da boca à ponta passa abaixo da borda da bola?
    if ponta[0] < borda[0]:
        z_reta = boca[2] + (ponta[2] - boca[2]) * (borda[0] - boca[0]) / (ponta[0] - boca[0])
        if z_reta < borda[2]:
            pts.append(borda)
    pts.append(ponta)
    return pts


def vao_giro(graus):
    """Trecho solto atrás do pescoço, da saída do túnel à presilha do peito.
    Sai do canal para trás e, com o pescoço virado, enrola em volta da coluna
    até o ponto de onde enxerga a presilha em linha reta."""
    saida = girar((X_TUNEL, 0.0, Z_SAIDA), graus)
    fora = girar((-R_ENROLA, 0.0, Z_SAIDA - 3.0), graus)
    r_p = math.hypot(PRESILHA[0], PRESILHA[1])
    meio = math.degrees(math.acos(R_ENROLA / r_p))         # até onde a presilha enxerga a coluna
    plano = [fora[:2]]
    if abs(graus) > meio:
        sinal = 1.0 if graus > 0 else -1.0
        n = max(2, int((abs(graus) - meio) / 6.0) + 1)
        for k in range(1, n + 1):
            a = math.radians(180.0 + sinal * (abs(graus) + (meio - abs(graus)) * k / n))
            plano.append((R_ENROLA * math.cos(a), R_ENROLA * math.sin(a)))
    plano.append(PRESILHA[:2])
    # a altura desce por igual ao longo do caminho, visto de cima
    passos = [math.dist(a, b) for a, b in zip(plano, plano[1:])]
    total, andado, pts = sum(passos), 0.0, [saida, fora]
    for passo, (x, y) in zip(passos, plano[1:]):
        andado += passo
        pts.append((x, y, fora[2] + (PRESILHA[2] - fora[2]) * andado / total))
    return pts


def tunel():
    """Trecho preso no pescoço: o túnel da bola, de baixo até a boca de cima."""
    return [(X_TUNEL, 0.0, Z_SAIDA), (X_TUNEL, 0.0, Z_BOCA)]


def rabicho_inclinacao():
    """Fios do servo de inclinação, do plugue à boca do túnel. O conector fica
    na tampa de baixo do servo, virada para a direita do robô: os fios saem
    do plugue para trás, rentes à tampa, dão a volta pelo canto de trás do
    servo, por cima da bola, e descem para a boca do túnel."""
    sv = STS3215
    y_fio = P.Y_INCLINA - sv.altura - 0.3 - D_INCLINA / 2
    z_con = ZC + (sv.conectores[0] + sv.conectores[1]) / 2
    return [(-5.0, y_fio, z_con), (-10.5, y_fio + 0.1, z_con), (-14.3, -17.2, z_con - 0.5),
            (-14.8, -12.0, z_con - 1.8), (-15.4, -7.0, z_con - 3.8), (X_TUNEL, -3.4, ZC + 8.6)]


def folga_plugue_inclinacao():
    """Da reserva do plugue do servo de inclinação, com os fios dobrados, à
    chapa da direita da cabeça, que passa na frente dele quando a cabeça inclina."""
    return P.PAREDE_BOLA + P.FOLGA_BOLA - STS3215.reserva_plugue


def fita(folga=0.0):
    """Os cabos deitados em duas camadas, da presilha do peito até em cima do
    mini PC. Com folga, a fita sai engrossada esse tanto para todos os lados."""
    largura, espessura = FITA[0] + 2 * folga, FITA[1] + 2 * folga
    s = None
    for (xa, za), (xb, zb) in zip(FITA_XZ, FITA_XZ[1:]):
        comp = math.hypot(xb - xa, zb - za)
        inclina = math.degrees(math.atan2(zb - za, xb - xa))
        trecho = (Pos((xa + xb) / 2, 0, (za + zb) / 2)
                  * caixa((-comp / 2, comp / 2), (-largura / 2, largura / 2),
                          (-espessura / 2, espessura / 2)).rotate(Axis.Y, -inclina))
        s = trecho if s is None else s + trecho
    for x, z in FITA_XZ[1:-1]:
        s += Pos(x, 0, z) * Cylinder(espessura / 2, largura).rotate(Axis.X, 90)
    return s


def comprimento_fita():
    return sum(math.dist(a, b) for a, b in zip(FITA_XZ, FITA_XZ[1:]))


def presos():
    """Trechos presos: (nome, corpo, sólido, comprimento). Corpo 0: tronco;
    1: gira com o pescoço; 2: também inclina com a cabeça."""
    g, t, r = guia(), tunel(), rabicho_inclinacao()
    return [
        ("Cabeça: na guia, da presilha à passagem do prato", 2, tubo(g, D_CABECA), comprimento(g)),
        ("Pescoço: túnel da bola", 1, tubo(t, D_PESCOCO), comprimento(t)),
        ("Pescoço: do plugue do servo de inclinação à boca do túnel", 1, tubo(r, D_INCLINA),
         comprimento(r)),
        ("Peito: da presilha, por cima do servo e do mini PC", 0, fita(), comprimento_fita()),
    ]


def soltos():
    """Trechos soltos: (nome, junta, função dos pontos, diâmetro, ângulos)."""
    return [
        ("Cabeça: solto, da boca do túnel à guia", "inclina", vao_inclina, D_CABECA, INCLINACOES),
        ("Pescoço: solto, do túnel à presilha do peito", "giro", vao_giro, D_PESCOCO, GIROS),
    ]


def fios():
    f = f"{FIO_FINO:.1f}".replace(".", ",")
    return [
        f"Câmera: 4 fios de 26 AWG ({f} mm), com o par de dados trançado.",
        "Microfone: 4 fios iguais.",
        "Alto-falante: 2 fios iguais, do amplificador, que fica no peito.",
        "Servo de inclinação: 3 fios iguais. Saem do plugue, do lado direito do servo, dão a volta "
        "por trás dele e entram no túnel pela boca de cima; por isso só descem do pescoço para baixo.",
    ]
