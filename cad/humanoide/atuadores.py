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
  Feetech STS3215: modelo 3D (ST3215.step) e desenho que a Waveshare publica
    do ST3215, que é o mesmo servo, conferidos com o desenho da folha de
    dados da Feetech (45,23 x 24,73 mm, 29, 32, 35 e 36,5 mm de altura). A
    profundidade dos furos da carcaça não está em nenhum dos três.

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
    """Distâncias ao longo do corpo: do eixo de saída para a ponta de trás.
    Alturas: da face mais alta da tampa de cima (o ressalto por cima do
    motor), para baixo. `altura` é o que o servo ocupa entre esse ressalto e o
    da tampa de baixo; o corpo em si tem 29 mm."""
    nome: str = "Feetech STS3215"
    massa_kg: float = 0.055
    comprimento: float = 45.22
    largura: float = 24.72
    altura: float = 35.0
    eixo_do_centro: float = 12.5   # o eixo de saída fica a 10,11 mm da ponta da frente
    d_disco: float = 19.2
    h_disco: float = 2.1           # a face de fora do disco fica este tanto acima do ressalto de cima
    e_disco: float = 2.5           # espessura do disco, que é a rosca M3 que ele tem
    d_circ_disco: float = 14.0     # quatro furos M3 neste círculo, mais o parafuso M3 do centro
    # onde começa a peça que o servo move, no punho da mão e na cabeça: entre
    # ela e o disco vai um ressalto da própria peça
    assento: float = 4.0
    # disco de trás: gira solto no pino de trás do corpo, no mesmo eixo, e tem
    # a mesma furação. A face de fora dele passa 0,15 mm do ressalto de baixo
    e_disco_tras: float = 2.2
    passa_disco_tras: float = 0.15
    passa_pino_tras: float = 0.7   # o pino de 6 mm em que ele gira passa este tanto
    # furos da carcaça, para parafuso autoatarraxante de 2 mm: quatro na tampa
    # de cima e quatro na de baixo, em duas fileiras a 10,25 mm do meio
    furos_cima: tuple = (8.3, 29.0)
    furos_baixo: tuple = (8.3, 32.75)
    meio_furos: float = 10.25
    apoio_cima: float = 1.1        # em volta dos furos de cima a tampa fica este tanto abaixo do ressalto
    apoio_baixo: float = 1.9       # e em volta dos de baixo, este tanto acima do ressalto de baixo
    # os dois conectores ficam na tampa de baixo, e o plugue entra ao longo
    # do eixo: (de, até, meia largura)
    conectores: tuple = (11.45, 16.45, 10.0)
    # no modelo do fabricante a face do conector fica a esta altura, 7 mm para
    # dentro do ressalto de baixo. O plugue (Molex 5264 de 3 vias) deve ficar
    # mais ou menos rente à tampa; o modelo reserva, além do ressalto, este
    # tanto para ele e para a curva dos fios (estimativa, a medir com o cabo)
    face_conector: float = 28.0
    reserva_plugue: float = 2.6

    @property
    def frente(self):
        """Do eixo de saída à ponta da frente do corpo."""
        return self.comprimento / 2 - self.eixo_do_centro

    @property
    def tras(self):
        """Do eixo de saída à ponta de trás do corpo."""
        return self.comprimento / 2 + self.eixo_do_centro


STS3215 = Servo()


def _bloco_servo(u0, u1, meia, z0, z1):
    return Pos(-(u0 + u1) / 2, 0, (z0 + z1) / 2) * Box(u1 - u0, 2 * meia, z1 - z0)


def furo_servo(u, v, z0, z1, d):
    """Cilindro ao longo do eixo do servo, a `u` do eixo para trás e `v` do meio."""
    return Pos(-u, v, z0) * Cylinder(d / 2, z1 - z0, align=BAIXO)


def furos_disco_servo(d, z0, z1, giro=0.0, quais=(0, 1, 2, 3), s=STS3215):
    """Furos dos parafusos do disco, de z0 a z1. giro é o ângulo do primeiro."""
    r = s.d_circ_disco / 2
    return [Pos(r * cos(radians(giro + 90 * k)), r * sin(radians(giro + 90 * k)), z0)
            * Cylinder(d / 2, z1 - z0, align=BAIXO) for k in quais]


def furos_carcaca_servo(d, z0, z1, embaixo=False, s=STS3215):
    """Furos dos quatro parafusos de uma tampa do servo, de z0 a z1."""
    return [furo_servo(u, lado * s.meio_furos, z0, z1, d)
            for u in (s.furos_baixo if embaixo else s.furos_cima) for lado in (1, -1)]


def zona_plugue_servo(lados=(1, -1), s=STS3215):
    """Espaço do plugue e da curva dos fios de um ou dos dois conectores do
    servo, nas coordenadas de modelo_servo(). lados: 1 é o conector do lado
    +Y, -1 o do lado -Y. Fica 0,1 mm para dentro da cavidade, para não
    encostar nas paredes dela."""
    u0, u1, meia = s.conectores
    zona = None
    for lado in lados:
        caixa = (Pos(-(u0 + u1) / 2, lado * meia / 2, 0)
                 * _bloco_servo(-(u1 - u0) / 2 + 0.1, (u1 - u0) / 2 - 0.1, meia / 2 - 0.1,
                                -s.altura - s.reserva_plugue, -31.7))
        zona = caixa if zona is None else zona + caixa
    return zona


def modelo_servo(s=STS3215):
    """Devolve (corpo, disco, disco de trás). Origem sobre o eixo, na altura
    do ressalto de cima; +Z é a saída, e o corpo vai para -X."""
    em_volta = s.d_disco / 2 + 0.6
    corpo = _bloco_servo(-s.frente, s.tras, s.largura / 2, -31.6, -2.6)
    # tampa de cima: o degrau dos dois lados e o ressalto por cima do motor
    cima = _bloco_servo(6.23, 34.16, 11.75, -2.7, -s.apoio_cima)
    cima += _bloco_servo(9.57, 33.67, 6.72, -2.7, 0.0)
    corpo += cima - Pos(0, 0, -2.7) * Cylinder(em_volta, 3.0, align=BAIXO)
    # tampa de baixo: a moldura, a cavidade dos conectores, o ressalto e o
    # pino em que o disco de trás gira
    z_baixo = -s.altura + s.apoio_baixo
    baixo = _bloco_servo(6.23, 34.3, 11.8, z_baixo, -31.5)
    baixo += _bloco_servo(19.77, 29.2, 8.74, -s.altura, -31.5)
    baixo -= Pos(0, 0, -31.5) * Cylinder(em_volta, 4.0, align=CIMA)
    u0, u1, meia = s.conectores
    corpo += baixo - _bloco_servo(u0, u1, meia, -s.altura - 1.0, -28.0)
    corpo += Pos(0, 0, -31.5) * Cylinder(3.0, s.altura + s.passa_pino_tras - 31.5, align=CIMA)
    # disco de saída: o cubo, o disco e os furos
    disco = Pos(0, 0, -2.6) * Cylinder(5.3, 2.6 + s.h_disco - s.e_disco, align=BAIXO)
    disco += Pos(0, 0, s.h_disco - s.e_disco) * Cylinder(s.d_disco / 2, s.e_disco, align=BAIXO)
    disco -= furos_disco_servo(2.5, -1.0, s.h_disco + 1.0, s=s)
    disco -= Pos(0, 0, 0.6) * Cylinder(1.6, 3.0, align=BAIXO)
    # disco de trás
    z_fora = -s.altura - s.passa_disco_tras
    tras = Pos(0, 0, z_fora) * Cylinder(s.d_disco / 2, s.e_disco_tras, align=BAIXO)
    tras += Pos(0, 0, -31.6) * Cylinder(4.46, -31.6 - z_fora - s.e_disco_tras + 0.1, align=CIMA)
    tras -= furos_disco_servo(2.5, z_fora - 1.0, z_fora + s.e_disco_tras + 1.0, s=s)
    tras -= Pos(0, 0, -31.0) * Cylinder(3.05, 6.0, align=CIMA)
    return corpo, disco, tras
