"""Atuadores do robô, com as medidas dos manuais oficiais.

Sistema de coordenadas de cada modelo: origem no centro da face de fixação
(a face da carcaça do lado da saída), +Z saindo pelo flange de saída. O corpo
fica em Z negativo. Ângulos medidos em torno de +Z, a partir de +X.

Fontes das medidas:
  RobStride 06: manual do usuário RS06 (versão 260713), seção 1.1; modelo 3D
    oficial RS06.STEP e fotos do fabricante (posição do conector, na lateral
    da tampa de trás, e a nervura ao longo do corpo, na mesma direção).
  RobStride 02: manual do usuário RS02 (versão 260713), seção 1.1. Saiu do robô
    na versão 0.7 da especificação; fica aqui para comparação.
  RobStride 00: manual do usuário RS00 (versão 260713), seção 1.1, e modelo 3D
    oficial RS00-20261117.stp (posição do conector).
  Feetech STS3215: medidas aproximadas de catálogo; conferir na peça.

O que os manuais NÃO cotam e foi medido no desenho (conferir com o gabarito
impresso antes de imprimir peça grande):
  - ângulo do primeiro furo M3 da carcaça;
  - posição dos pinos no flange (no meio de dois furos de parafuso);
  - diâmetro do corpo do RobStride 06 entre as orelhas (84 mm);
  - RobStride 00: profundidade dos furos M3 da carcaça e dos pinos do flange
    (o manual só dá 5 mm para os M3 do flange e para os pinos da carcaça).

Os campos com "m4" no nome são os dos parafusos do flange de saída: M4 no
RobStride 06 e no 02, M3 no 00 (campo rosca_flange).
"""
from dataclasses import dataclass
from math import cos, radians, sin

from build123d import Align, Box, Cylinder, Pos, Rot

BAIXO = (Align.CENTER, Align.CENTER, Align.MIN)   # sólido de z = 0 para cima
CIMA = (Align.CENTER, Align.CENTER, Align.MAX)    # sólido de z = 0 para baixo


@dataclass(frozen=True)
class Atuador:
    nome: str
    massa_kg: float
    torque_nominal: float      # N·m
    torque_pico: float         # N·m
    # carcaça
    d_corpo: float             # diâmetro do corpo
    l_corpo: float             # da face de fixação até o começo da tampa
    d_orelhas: float           # diâmetro por fora das orelhas dos furos M3 (0 = sem)
    d_tampa: float             # tampa traseira (eletrônica)
    l_tampa: float
    d_ressalto: float          # ressalto de centragem na face de fixação (0 = sem)
    h_ressalto: float
    # fixação da carcaça: furos M3 cegos na face de fixação
    n_m3: int
    d_circ_m3: float
    prof_m3: float
    ang0_m3: float
    # flange de saída
    d_flange: float
    h_flange: float            # quanto o flange passa da face de fixação
    prof_m4: float             # 6 furos M4 cegos
    prof_pino: float           # 3 furos de pino de 4 mm
    ang_conectores: tuple      # ângulos em que saem os conectores XT30(2+2)
    n_m4: int = 6
    d_circ_m4: float = 24.0
    ang0_m4: float = 0.0
    n_pinos: int = 3
    d_pino: float = 4.0
    d_circ_pinos: float = 0.0  # 0 = mesmo círculo dos parafusos do flange
    rosca_flange: float = 4.0  # M4 ou M3
    conector_no_lado: bool = False   # conector embutido na lateral, perto do fundo
    conector_na_tampa: bool = False  # conector na lateral da tampa de trás, junto ao degrau

    @property
    def d_max(self):
        return max(self.d_corpo, self.d_orelhas)

    @property
    def comprimento(self):
        """Do fundo da tampa até a ponta do flange."""
        return self.l_corpo + self.l_tampa + max(self.h_flange, self.h_ressalto)

    @property
    def ang0_pinos(self):
        return self.ang0_m4 + 180.0 / self.n_m4


RS06 = Atuador(
    nome="RobStride 06", massa_kg=0.621, torque_nominal=11.0, torque_pico=36.0,
    d_corpo=84.0, l_corpo=33.0, d_orelhas=88.0, d_tampa=70.0, l_tampa=16.0,
    d_ressalto=52.0, h_ressalto=1.5,
    n_m3=8, d_circ_m3=82.0, prof_m3=8.5, ang0_m3=22.5,
    d_flange=37.0, h_flange=1.5, prof_m4=6.0, prof_pino=4.0,
    ang_conectores=(0.0,), conector_na_tampa=True,
)

RS02 = Atuador(
    nome="RobStride 02", massa_kg=0.380, torque_nominal=6.0, torque_pico=17.0,
    d_corpo=78.5, l_corpo=28.0, d_orelhas=0.0, d_tampa=65.0, l_tampa=13.5,
    d_ressalto=0.0, h_ressalto=0.0,
    n_m3=9, d_circ_m3=73.0, prof_m3=8.0, ang0_m3=90.0,
    d_flange=43.0, h_flange=3.5, prof_m4=7.0, prof_pino=4.0,
    ang_conectores=(90.0, 270.0),
)

# Corpo cilíndrico de 57 mm do começo ao fim (51 mm); a "tampa" abaixo é só o
# trecho final, do mesmo diâmetro. O flange de 35 mm passa 1 mm da face.
# Carcaça: 6 furos M3 em círculo de 50 mm. Flange: 6 furos M3 de 5 mm em
# círculo de 27 mm e 3 furos de pino de 3 mm em círculo de 24,46 mm. Atrás há
# 4 furos M3 de 4 mm em círculo de 38 mm (não modelados). O conector XT30(2+2)
# fica embutido na lateral, de 4 a 9 mm do fundo, e o plugue entra de lado.
RS00 = Atuador(
    nome="RobStride 00", massa_kg=0.310, torque_nominal=5.0, torque_pico=14.0,
    d_corpo=57.0, l_corpo=41.0, d_orelhas=0.0, d_tampa=57.0, l_tampa=10.0,
    d_ressalto=0.0, h_ressalto=0.0,
    n_m3=6, d_circ_m3=50.0, prof_m3=5.0, ang0_m3=0.0,
    d_flange=35.0, h_flange=1.0, prof_m4=5.0, prof_pino=3.0,
    ang_conectores=(0.0,),
    d_circ_m4=27.0, d_pino=3.0, d_circ_pinos=24.46, rosca_flange=3.0,
    conector_no_lado=True,
)
PLUGUE = 12.0     # quanto o plugue XT30(2+2) e a curva do cabo passam do corpo (estimativa)


def polar(raio, n, ang0, z=0.0):
    """Posições igualmente espaçadas em um círculo."""
    return [Pos(raio * cos(radians(ang0 + 360.0 * i / n)),
                raio * sin(radians(ang0 + 360.0 * i / n)), z) for i in range(n)]


def furos_carcaca(a, d, comprimento, z=0.0):
    """Cilindros nos furos M3 da carcaça, de z para cima."""
    return [p * Cylinder(d / 2, comprimento, align=BAIXO)
            for p in polar(a.d_circ_m3 / 2, a.n_m3, a.ang0_m3, z)]


def furos_flange(a, d, comprimento, z=0.0):
    """Cilindros nos furos M4 do flange, de z para cima."""
    return [p * Cylinder(d / 2, comprimento, align=BAIXO)
            for p in polar(a.d_circ_m4 / 2, a.n_m4, a.ang0_m4, z)]


def furos_pinos(a, d, comprimento, z=0.0):
    """Cilindros nos furos de pino do flange, de z para cima."""
    circulo = a.d_circ_pinos or a.d_circ_m4
    return [p * Cylinder(d / 2, comprimento, align=BAIXO)
            for p in polar(circulo / 2, a.n_pinos, a.ang0_pinos, z)]


def zona_plugue(a):
    """Espaço que o plugue e o cabo ocupam do lado de fora do atuador, para
    atuadores com o conector na lateral. Mesmo sistema de coordenadas do modelo.
    No RobStride 06 o conector fica na parede da tampa de trás, logo depois do
    degrau: o plugue entra de lado e passa por cima do degrau do corpo."""
    if a.conector_na_tampa:
        caixa = (Pos(a.d_tampa / 2 + PLUGUE / 2 - 1.0, 0, -a.l_corpo - 5.0)
                 * Box(PLUGUE + 2.0, 17, 7))
        return Rot(0, 0, a.ang_conectores[0]) * caixa
    fundo = a.l_corpo + a.l_tampa
    caixa = Pos(a.d_corpo / 2 + PLUGUE / 2 - 1.0, 0, -fundo + 6.5) * Box(PLUGUE + 2.0, 17, 7)
    return Rot(0, 0, a.ang_conectores[0]) * caixa


def modelo(a):
    """Devolve (corpo, flange) do atuador."""
    corpo = Cylinder(a.d_corpo / 2, a.l_corpo, align=CIMA)
    if a.d_orelhas > a.d_corpo:
        r = (a.d_orelhas - a.d_circ_m3) / 2
        for p in polar(a.d_circ_m3 / 2, a.n_m3, a.ang0_m3):
            corpo += p * Cylinder(r, a.l_corpo, align=CIMA)
    corpo += Pos(0, 0, -a.l_corpo) * Cylinder(a.d_tampa / 2, a.l_tampa, align=CIMA)
    if a.h_ressalto:
        corpo += Cylinder(a.d_ressalto / 2, a.h_ressalto, align=BAIXO)
    # conectores: bloco no degrau entre o corpo e a tampa
    for ang in a.ang_conectores:
        if a.d_orelhas:      # RobStride 06: nervura ao longo do corpo, até 43,5 mm do eixo
            bloco = Pos(a.d_corpo / 2, 0, -a.l_corpo / 2) * Box(3.0, 15.6, a.l_corpo)
        elif a.conector_no_lado:   # RobStride 00: embutido, não passa do corpo
            continue
        else:                # RobStride 02: sobre a tampa, dentro do diâmetro do corpo
            bloco = Pos(a.d_tampa / 2 + 2.0, 0, -a.l_corpo - 6) * Box(7, 16, 11)
        corpo += Rot(0, 0, ang) * bloco
    # alojamento do flange e furos M3
    corpo -= Pos(0, 0, a.h_ressalto) * Cylinder(a.d_flange / 2 + 0.4, a.h_ressalto + 3, align=CIMA)
    corpo -= [Pos(0, 0, -a.prof_m3) * f for f in furos_carcaca(a, 2.5, a.prof_m3)]

    flange = Pos(0, 0, a.h_flange) * Cylinder(a.d_flange / 2, a.h_flange + 3, align=CIMA)
    flange -= [Pos(0, 0, a.h_flange - a.prof_m4) * f
               for f in furos_flange(a, a.rosca_flange * 0.83, a.prof_m4)]
    flange -= [Pos(0, 0, a.h_flange - a.prof_pino) * f for f in furos_pinos(a, a.d_pino, a.prof_pino)]
    flange -= Pos(0, 0, a.h_flange) * Cylinder(5.0, 3.0, align=CIMA)
    return corpo, flange


def envelope(a):
    """Cilindro simples que envolve o atuador, para testes de interferência."""
    return (Pos(0, 0, max(a.h_flange, a.h_ressalto))
            * Cylinder(a.d_max / 2, a.comprimento, align=CIMA))


# ----------------------------------------------------------------- servo pequeno
@dataclass(frozen=True)
class Servo:
    nome: str = "Feetech STS3215"
    massa_kg: float = 0.055
    comprimento: float = 45.2
    largura: float = 24.7
    altura: float = 35.0
    eixo_do_centro: float = 11.3   # distância do eixo de saída ao centro do corpo
    d_disco: float = 20.0
    h_disco: float = 4.0


STS3215 = Servo()


def modelo_servo(s=STS3215):
    """Devolve (corpo, disco). Origem na face de cima, sobre o eixo; +Z é a saída."""
    corpo = Pos(-s.eixo_do_centro, 0, 0) * Box(
        s.comprimento, s.largura, s.altura,
        align=(Align.CENTER, Align.CENTER, Align.MAX))
    disco = Cylinder(s.d_disco / 2, s.h_disco, align=BAIXO)
    return corpo, disco
