"""Bancada de teste dos atuadores (etapa 2).

Peças, todas para imprimir sem suporte:
  gabarito(a)      disco fino com a furação da carcaça; imprime em minutos e
                   serve para conferir a furação antes das peças grandes
  espacador(a)     disco entre o flange de saída e a alavanca; também confere
                   a furação do flange
  suporte(a)       cantoneira que prende o atuador na borda de uma mesa
  alavanca(a)      braço com furos a 100, 150, 200 e 250 mm do eixo para
                   pendurar peso

Cada atuador tem o seu jogo de peças: o flange do RobStride 06 usa parafusos
M4 e o do RobStride 00 usa M3, em círculos diferentes.

Coordenadas do suporte: X na largura, Y da frente (borda da mesa, alavanca)
para trás (corpo do atuador), Z para cima, com Z = 0 no tampo da mesa.

Parafusos:
  carcaça no suporte   M3 x 10 no RobStride 06, M3 x 8 no RobStride 00
                       (cabeça cilíndrica, embutida no rebaixo)
  alavanca no flange   6 x M4 x 25 no RobStride 06, 6 x M3 x 25 no RobStride 00,
                       com arruela
  suporte na mesa      6 parafusos de madeira de 4,5 mm, mais dois grampos
"""
from build123d import Align, Box, Cylinder, Plane, Polygon, Pos, extrude

from . import parametros as P
from .atuadores import (BAIXO, RS00, RS06, furos_carcaca, furos_flange,
                        furos_pinos, modelo)
from .esqueleto import Peca, colocar, plano

# altura do espaçador: escolhida para o parafuso de 25 mm do flange pegar de 4
# a 5 mm de rosca, sem encostar no fundo do furo
ESPACADOR = {RS06.nome: 8.5, RS00.nome: 9.5}
D_ESPACADOR = 36.0
M3_CARCACA = {RS06.nome: 10, RS00.nome: 8}      # comprimento do parafuso
# quanto de chapa fica sob a cabeça do M3 da carcaça. No RobStride 00 o rebaixo
# é mais fundo, para o M3 x 8 pegar 3,5 mm: o manual não dá a profundidade
# desses furos, então a rosca usada fica curta de propósito.
SOB_CABECA = {RS00.nome: 4.5}
ARRUELA = {4.0: 0.8, 3.0: 0.5}
FOLGA_ALAVANCA = 2.0       # entre a alavanca e a frente do suporte
ESP_ALAVANCA = 11.0
FUROS_PESO = (100.0, 150.0, 200.0, 250.0)   # distância do eixo, mm
ESP_BASE = 8.0
PROF_BASE = 100.0
ABA = 34.0                 # quanto a base passa de cada lado, para os parafusos
NERVURA = 8.0

# para onde aponta o X do atuador quando montado no suporte: o conector fica
# para cima nos dois
REF_X = {RS06.nome: (0, 0, 1), RS00.nome: (0, 0, 1)}


def esp_placa(a):
    """Espessura da chapa do suporte, para a alavanca livrar a frente por 2 mm."""
    return ESPACADOR[a.nome] + a.h_flange - FOLGA_ALAVANCA


def rebaixo(a):
    """Profundidade do rebaixo da cabeça do M3 da carcaça."""
    if a.nome in SOB_CABECA:
        return esp_placa(a) - SOB_CABECA[a.nome]
    return P.H_CABECA_M3


def medidas_suporte(a):
    largura = a.d_max + 2 * (6.0 + NERVURA)
    z_eixo = ESP_BASE + 8.0 + a.d_max / 2
    altura = z_eixo + a.d_max / 2 + 8.0
    return largura, z_eixo, altura


def d_furo_central(a):
    """Furo por onde passa a saída. No RobStride 06 ele encaixa no ressalto."""
    return a.d_ressalto + 0.4 if a.d_ressalto else a.d_flange + 2.0


def gabarito(a, esp=3.0):
    s = Cylinder(a.d_max / 2 + 2.0, esp, align=BAIXO)
    s -= Cylinder(d_furo_central(a) / 2, esp, align=BAIXO)
    s -= furos_carcaca(a, P.D_FURO_M3, esp)
    # entalhe na direção do ângulo zero (no RobStride 06, o lado do conector)
    s -= Pos(a.d_max / 2 + 2.0, 0, 0) * Box(5, 3, esp, align=BAIXO)
    return s


def _furos_saida(a, altura):
    d = P.D_FURO_M4 if a.rosca_flange == 4.0 else P.D_FURO_M3
    return (furos_flange(a, d, altura) + furos_pinos(a, a.d_pino + 0.1, altura)
            + [Cylinder(5.0, altura, align=BAIXO)])


def espacador(a):
    s = Cylinder(D_ESPACADOR / 2, ESPACADOR[a.nome], align=BAIXO)
    s -= _furos_saida(a, ESPACADOR[a.nome])
    return s


def alavanca(a):
    """Eixo do atuador em Z, braço ao longo de +X, apoiada em Z = 0."""
    comprimento = FUROS_PESO[-1]
    perfil = Polygon((0, -20), (comprimento, -12), (comprimento, 12), (0, 20), align=None)
    s = extrude(perfil, amount=ESP_ALAVANCA)
    s += Cylinder(28.0, ESP_ALAVANCA, align=BAIXO)
    s += Pos(comprimento, 0, 0) * Cylinder(12.0, ESP_ALAVANCA, align=BAIXO)
    s -= _furos_saida(a, ESP_ALAVANCA)
    s -= [Pos(x, 0, 0) * Cylinder(3.1, ESP_ALAVANCA, align=BAIXO) for x in FUROS_PESO]
    return s


def suporte(a):
    t = esp_placa(a)
    largura, z_eixo, altura = medidas_suporte(a)
    frente = (Align.CENTER, Align.MIN, Align.MIN)
    s = Box(largura, t, altura, align=frente)
    s += Box(largura + 2 * ABA, PROF_BASE, ESP_BASE, align=frente)
    nervura = extrude(
        Plane.YZ * Polygon((t, ESP_BASE), (PROF_BASE - 10, ESP_BASE), (t, altura - 15), align=None),
        amount=NERVURA / 2, both=True)
    for lado in (1, -1):
        s += Pos(lado * (largura - NERVURA) / 2, 0, 0) * nervura

    # furação do atuador: face de fixação em Y = t, saída para a frente (-Y)
    face = plano((0, t, z_eixo), (0, -1, 0), REF_X[a.nome]).location
    cortes = [Cylinder(d_furo_central(a) / 2, t, align=BAIXO)]
    cortes += furos_carcaca(a, P.D_FURO_M3, t)
    cortes += furos_carcaca(a, P.D_CABECA_M3, rebaixo(a) + 0.01, z=t - rebaixo(a))
    s -= [face * c for c in cortes]

    # furos para prender na mesa
    xs = (largura / 2 + ABA / 2, -(largura / 2 + ABA / 2))
    ys = (18.0, PROF_BASE / 2, PROF_BASE - 18.0)
    s -= [Pos(x, y, 0) * Cylinder(2.5, ESP_BASE, align=BAIXO) for x in xs for y in ys]
    return s


def montagem(a):
    """Bancada montada com o atuador, para imagem e conferência."""
    t = esp_placa(a)
    largura, z_eixo, _ = medidas_suporte(a)
    ref = REF_X[a.nome]
    corpo, flange = modelo(a)
    origem, eixo = (0, t, z_eixo), (0, -1, 0)
    y_flange = t - a.h_flange
    tabua = Pos(0, 0, -18) * Box(largura + 2 * ABA + 160, 260, 18,
                                 align=(Align.CENTER, Align.MIN, Align.MIN))
    return [
        Peca("Tábua", tabua, "madeira", "bancada"),
        Peca("Suporte", suporte(a), "impresso", "bancada", impressa=True),
        Peca(a.nome, colocar(corpo, origem, eixo, ref), "atuador", "bancada"),
        # o flange gira: aqui ele está na posição em que a alavanca fica horizontal
        Peca("Flange", colocar(flange, origem, eixo, (1, 0, 0)), "flange", "bancada"),
        Peca("Espaçador", colocar(espacador(a), (0, y_flange, z_eixo), eixo, (1, 0, 0)),
             "impresso2", "bancada", impressa=True),
        Peca("Alavanca", colocar(alavanca(a), (0, y_flange - ESPACADOR[a.nome], z_eixo), eixo,
                                 (1, 0, 0)),
             "impresso2", "bancada", impressa=True),
    ]


def conferir(a):
    """Folgas e comprimentos de parafuso da bancada, para o relatório."""
    t = esp_placa(a)
    sob_cabeca = t - rebaixo(a)
    m3 = M3_CARCACA[a.nome]
    pilha = ESP_ALAVANCA + ESPACADOR[a.nome] + ARRUELA[a.rosca_flange]
    return {
        "chapa": t,
        "m3": m3,
        "rosca_m3": m3 - sob_cabeca,
        "prof_m3": a.prof_m3,
        "flange": f"M{a.rosca_flange:.0f}",
        "m4": 25,
        "rosca_m4": 25 - pilha,
        "prof_m4": a.prof_m4,
        "peso_pico_kg": a.torque_pico / (FUROS_PESO[-1] / 1000) / 9.81,
        "peso_nominal_kg": a.torque_nominal / (FUROS_PESO[-1] / 1000) / 9.81,
        # tensão de flexão na raiz da alavanca, no torque de pico
        "tensao_mpa": a.torque_pico * 1000 * 20 / (ESP_ALAVANCA * 40 ** 3 / 12),
    }
