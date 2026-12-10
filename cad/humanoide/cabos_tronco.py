"""Caminho dos cabos dentro do tronco, do lado esquerdo. O direito sai por
espelhamento; os cabos da bateria existem uma vez só.

Nada aqui cruza junta: tudo é preso no tronco. O arranjo é este:

- o barramento de energia fica embaixo do mini PC, dentro da casca das costas.
  É ali que o canal da tampa de trás da cintura chega: os cabos das pernas
  saem do canal para trás, por uma janela no alto da tampa, e os da bateria
  saem ao lado deles;
- do barramento, um feixe sobe ao lado do mini PC e entra no peito por uma
  janela na chapa das costas. Ele leva a energia do braço e o CAN da perna.
  Dentro do peito ele passa por trás do atuador da frente do ombro, por cima
  do plugue dele, e vem para a frente pelo vão entre esse atuador e o servo
  do pescoço;
- o atuador da frente do ombro entra com o cabo já ligado: o rabicho dele vem
  para a frente pelo mesmo vão;
- a fita do braço, que entra no colar pelo rasgo do disco do ombro, segue
  deitada no corpo do atuador até a ponta de dentro dele. A emenda do braço
  fica ali, atrás da tampa da frente do peito, ao lado das reservas dos
  adaptadores.

As reservas de espaço da eletrônica não são peças do modelo: são caixas que
só existem aqui, para a conferência.

As medidas dos fios são estimativas, a conferir com os fios comprados.
"""
import math

from build123d import Box, Pos, Rot

from . import parametros as P
from .atuadores import RS00, STS3215
from .cabos import FIO_FINO, FIO_GROSSO, LARGURA_FITA, comprimento
from .cabos_perna import D_FEIXE as D_PERNA
from .cabos_perna import FIO_CAN, tubo
from .esqueleto import ESP, Peca, caixa

FIO_BATERIA = 3.5       # 14 AWG de silicone, com a capa
# feixe do barramento ao peito: 2 fios 20 AWG (energia do braço) e 2 de 26 AWG
# (CAN da perna), juntos e redondos
D_TRONCO = 4.5
D_RABICHO = 5.0         # os 4 fios 20 AWG do atuador da frente do ombro, juntos

ZS = P.Z_OMBRO
Y_OP = P.TRONCO_LARGURA / 2 - ESP                   # face do atuador da frente do ombro
X_CANAL = P.PELVE_X[0] - P.CANAL_CABOS / 2 - 0.2    # onde o cabo da perna sobe, no canal
Y_PERNA = 4.0                                       # e a que distância do meio
Z_JANELA = P.MINI_PC_Z - 2.0                        # alto da tampa de trás da cintura
X_BARRA = P.BARRAMENTO[0][1]                        # face da frente do barramento
Y_BARRA = P.BARRAMENTO[1][1]                        # e a face do lado esquerdo
Y_BATERIA = (10.0, 13.6)                            # os dois cabos da bateria, lado a lado
# corredor atrás do atuador do ombro, entre a chapa das costas e o berço
X_CORREDOR = P.MINI_PC_X + P.CHAPA_COSTAS + 3.8
# vão entre a ponta de dentro do atuador do ombro e a nervura do servo do pescoço
Y_VAO = 22.5
Z_FEIXE, Z_RABICHO = ZS + 14.0, ZS + 7.0            # o feixe passa por cima do rabicho
Y_EMENDA = 24.0                                     # onde a fita do braço acaba, dentro do peito
# reserva do plugue em que o rabicho entra
PLUGUE = {"Rabicho do atuador da frente do ombro": "Ombro, frente (plugue)"}
# trechos que ficam dentro da casca das costas, e não dentro do peito
NAS_COSTAS = ("Perna: do canal ao barramento, pela janela", "Bateria: da face de trás ao barramento",
              "Feixe do barramento ao peito", "Fusível: do barramento à baia ao lado do mini PC",
              "Chave de laço: do barramento à tomada, na baia do lado direito")
X_FUSIVEL = (-72.0, -75.6)                          # ida e volta do fusível, lado a lado


RESERVAS = {
    "Barramento de energia": (P.BARRAMENTO, ("Casca das costas", "Casca do peito", "Cintura"), 2.0),
    "Fusível": (P.RESERVA_FUSIVEL, ("Casca das costas",), 2.0),
    "Tomada da chave de laço, do flange para dentro": (P.RESERVA_CHAVE, ("Casca das costas",), 2.0),
    "Reserva da eletrônica, centro": (P.RESERVA_PEITO_CENTRO, ("Casca do peito",), 3.0),
    "Reserva da eletrônica, frente": (P.RESERVA_PEITO_FRENTE, ("Casca do peito",), 3.0),
}


def reservas():
    """As reservas de espaço como peças, para a conferência e para a imagem."""
    return [Peca(nome, caixa(*medidas), "eletronica", "tronco") for nome, (medidas, _, _) in RESERVAS.items()]


def janela_das_costas():
    """Centro da janela da chapa das costas, do lado esquerdo: (y, z)."""
    ya, yb, za, zb = P.JANELA_COSTAS
    return (ya + yb) / 2, (za + zb) / 2


def fita_do_braco():
    """A fita do braço do rasgo do disco do ombro até a emenda, deitada no
    corpo do atuador: (sólido, comprimento). É a continuação, para dentro do
    peito, da fita que entra no colar."""
    r_c, ang_c, _, _ = P.RASGO_COLAR
    a = math.radians(ang_c)
    y1 = Y_OP + ESP / 2 - 6 - (ESP + 14.0) / 2          # onde a fita do colar acaba
    comp = y1 - Y_EMENDA
    forma = (Pos(r_c * math.cos(a), (y1 + Y_EMENDA) / 2, ZS + r_c * math.sin(a))
             * Rot(0, -ang_c, 0) * Box(FIO_GROSSO, comp, LARGURA_FITA))
    return forma, comp


def trechos(folga=0.0):
    """Trechos do cabo: (nome, lado, sólido, comprimento). O lado é "esq." para
    o que também existe espelhado do lado direito e "meio" para o que existe
    uma vez só. Com folga, os cabos redondos saem engrossados esse tanto para
    todos os lados: serve para conferir a distância até as cascas."""
    lista = []

    def mais(nome, lado, pts, d):
        lista.append((nome, lado, tubo(pts, d + 2 * folga), comprimento(pts)))

    z_cabo = Z_JANELA - 2.7
    # ---- embaixo do mini PC
    pts = [(X_CANAL, Y_PERNA, Z_JANELA - 6.5), (X_CANAL, Y_PERNA, z_cabo - 2.3),
           (X_CANAL - 1.6, Y_PERNA, z_cabo - 0.5), (X_CANAL - 4.8, Y_PERNA, z_cabo),
           (X_BARRA + 0.3, Y_PERNA, z_cabo)]
    mais(NAS_COSTAS[0], "esq.", pts, D_PERNA)
    z_bat = P.BARRAMENTO[2][0] + 3.5
    forma, comp = None, 0.0
    for y in Y_BATERIA:
        pts = [(P.BATERIA_X[0] - 0.2, y, z_bat - 0.5), (P.BATERIA_X[0] - 7.0, y, z_bat),
               (X_BARRA + 0.3, y, z_bat)]
        t = tubo(pts, FIO_BATERIA + 2 * folga)
        forma, comp = (t if forma is None else forma + t), comprimento(pts)
    lista.append((NAS_COSTAS[1], "meio", forma, comp))
    # ---- o positivo passa pelo fusível, que fica de pé na baia do lado
    # esquerdo do mini PC: ida e volta
    (_, _), (yf, _), (zf, _) = P.RESERVA_FUSIVEL
    forma, comp = None, 0.0
    for x in X_FUSIVEL:
        pts = [(x, Y_BARRA + 0.3, z_bat + 0.5), (x, Y_BARRA + 12.0, z_bat + 1.0),
               (x, yf + 3.0, P.MINI_PC_Z), (x, yf + 4.0, zf - 0.2)]
        t = tubo(pts, FIO_BATERIA + 2 * folga)
        forma, comp = (t if forma is None else forma + t), comprimento(pts)
    lista.append((NAS_COSTAS[3], "meio", forma, comp))
    # ---- o positivo dos motores passa pela chave de laço: vai do barramento
    # à tomada, na baia do lado direito do mini PC, e volta
    (_, xt), (ya, yb), (za, zb) = P.RESERVA_CHAVE
    yc, zc = (ya + yb) / 2, (za + zb) / 2
    forma, comp = None, 0.0
    for x, dy, dz in zip(X_FUSIVEL, (2.5, -2.5), (5.5, -5.5)):
        pts = [(x, -Y_BARRA - 0.3, z_bat + 0.5), (x, -Y_BARRA - 12.0, z_bat + 1.0),
               (x, yc + 4.0, P.MINI_PC_Z), (x, yc + 4.0, P.MINI_PC_Z + 6.0),
               (xt + 5.0, yc + dy, za - 14.0), (xt + 5.0, yc + dy, zc + dz), (xt + 2.0, yc, zc + dz)]
        t = tubo(pts, FIO_BATERIA + 2 * folga)
        forma, comp = (t if forma is None else forma + t), max(comp, comprimento(pts))
    lista.append((NAS_COSTAS[4], "meio", forma, comp))
    # ---- do barramento ao peito: ao lado do mini PC, pela janela da chapa das
    # costas, por trás do atuador do ombro e pelo vão até a frente
    yj, zj = janela_das_costas()
    x_sobe = P.MINI_PC_X - 5.0
    z_b = (P.BARRAMENTO[2][0] + P.BARRAMENTO[2][1]) / 2
    pts = [(-66.0, Y_BARRA + 0.3, z_b), (-66.0, Y_BARRA + 3.5, z_b), (-62.0, Y_BARRA + 11.0, z_b),
           (x_sobe - 2.0, yj - 2.0, z_b + 2.5),
           (x_sobe, yj, P.MINI_PC_Z + 2.0), (x_sobe, yj, zj - 4.0), (x_sobe + 1.5, yj, zj),
           (X_CORREDOR - 2.3, yj, zj), (X_CORREDOR, yj - 2.5, zj + 1.5), (X_CORREDOR, yj - 8.0, Z_FEIXE - 5.0),
           (X_CORREDOR, yj - 12.0, Z_FEIXE), (X_CORREDOR, Y_VAO + 3.5, Z_FEIXE),
           (X_CORREDOR + 2.2, Y_VAO, Z_FEIXE), (20.0, Y_VAO, Z_FEIXE)]
    mais(NAS_COSTAS[2], "esq.", pts, D_TRONCO)
    # ---- rabicho do atuador da frente do ombro, do plugue até a emenda
    pts = [(-35.0, 31.5, ZS), (-37.5, 27.5, ZS + 1.0), (-37.5, Y_VAO + 1.0, ZS + 4.5),
           (-34.0, Y_VAO, Z_RABICHO), (20.0, Y_VAO, Z_RABICHO)]
    mais("Rabicho do atuador da frente do ombro", "esq.", pts, D_RABICHO)
    # ---- fita do braço, do rasgo do disco do ombro até a emenda
    forma, comp = fita_do_braco()
    lista.append(("Fita do braço, do colar à emenda", "esq.", forma, comp))
    return lista


def fios():
    """O que passa em cada trecho, para o relatório: (trecho, fios)."""
    return [
        (NAS_COSTAS[0], f"os 4 fios da perna, juntos ({D_PERNA:.0f} mm)"),
        (NAS_COSTAS[1], f"2 fios 14 AWG, {FIO_BATERIA:.1f} mm cada, lado a lado"),
        (NAS_COSTAS[3], f"o positivo da bateria, ida e volta: 2 fios 14 AWG, {FIO_BATERIA:.1f} mm cada"),
        (NAS_COSTAS[4], f"o positivo dos motores, ida e volta: 2 fios 14 AWG, {FIO_BATERIA:.1f} mm cada"),
        (NAS_COSTAS[2], f"2 fios 20 AWG ({FIO_GROSSO:.1f} mm), da energia do braço, e 2 de 26 AWG "
                        f"({FIO_CAN:.1f} mm), do CAN da perna: juntos, {D_TRONCO:.1f} mm"),
        ("Rabicho do atuador da frente do ombro", f"4 fios 20 AWG, juntos ({D_RABICHO:.0f} mm)"),
        ("Fita do braço, do colar à emenda",
         f"os 7 fios do braço lado a lado: {LARGURA_FITA:.1f} x {FIO_GROSSO:.1f} mm "
         f"(4 de 20 AWG e 3 de 26 AWG, {FIO_FINO:.1f} mm)"),
    ]


def folgas():
    """Vãos apertados do caminho, calculados das medidas: (onde, vão, o que passa)."""
    r00 = RS00.d_corpo / 2
    r_c = P.RASGO_COLAR[0]
    return [
        ("Entre o cabo da perna e o fundo do mini PC, na janela da tampa de trás",
         P.MINI_PC_Z - (Z_JANELA - 2.7 + D_PERNA / 2), None),
        ("Corredor atrás do atuador do ombro, entre a chapa das costas e o berço",
         (-P.MEIO_BERCO) - (P.MINI_PC_X + P.CHAPA_COSTAS), D_TRONCO),
        ("Do feixe ao alto da reserva do plugue do atuador do ombro",
         (Z_FEIXE - D_TRONCO / 2) - (ZS + 8.5), None),
        ("Vão entre a nervura do servo do pescoço e a ponta de dentro do atuador do ombro",
         (Y_OP - RS00.l_corpo - RS00.l_tampa) - (STS3215.largura / 2 + 0.5 + P.PRATELEIRA_PESCOCO),
         D_RABICHO),
        ("Entre a fita do braço e o corpo do atuador do ombro", r_c - FIO_GROSSO / 2 - r00, None),
    ]
