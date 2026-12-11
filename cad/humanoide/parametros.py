"""Parâmetros do robô em milímetros.

A geometria básica (alturas e comprimentos dos membros) e as massas vêm de
spec/dimensionamento.py, para existir um lugar só onde mudar. Aqui ficam as
medidas que só o CAD usa.

Eixos: X para a frente, Y para a esquerda do robô, Z para cima. Origem no chão,
no meio dos dois pés.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "spec"))
import dimensionamento as dim  # noqa: E402


def mm(metros):
    return metros * 1000.0


ALTURA = mm(dim.ALTURA)
Z_TORNOZELO = mm(dim.Z_TORNOZELO)
Z_JOELHO = mm(dim.Z_JOELHO)
Z_QUADRIL = mm(dim.Z_QUADRIL)
Z_OMBRO = mm(dim.Z_OMBRO)
Z_COTOVELO = Z_OMBRO - mm(dim.L_BRACO)
Z_PUNHO = Z_COTOVELO - mm(dim.L_ANTEBRACO)
Z_PONTA_GARRA = Z_PUNHO - mm(dim.L_GARRA)
Y_QUADRIL = mm(dim.DIST_QUADRIS) / 2
Y_OMBRO = mm(dim.DIST_OMBROS) / 2
PE_COMPRIMENTO = mm(dim.PE_COMPRIMENTO)
PE_LARGURA = mm(dim.PE_LARGURA)
PE_PARA_FORA = mm(dim.PE_PARA_FORA)
PE_CALCANHAR = mm(dim.PE_CALCANHAR)

# chapas e folgas
ESP = 8.0                # espessura padrão das chapas que seguram atuador
FOLGA = 1.0              # entre peças que giram uma em relação à outra
D_FURO_M3 = 3.4          # furo passante
D_FURO_M4 = 4.4
D_CABECA_M3 = 6.5        # rebaixo para cabeça cilíndrica
H_CABECA_M3 = 3.4
# parafusos das juntas do braço: cabeça cilíndrica com arruela de 7 mm, que é
# o que a conta de resistência supõe
D_REBAIXO_ARRUELA_M3 = 7.6   # rebaixo em que cabem a cabeça e a arruela
SOB_CABECA_CARCACA = 4.0     # plástico sob a cabeça do M3 x 8 da carcaça (3,5 mm de rosca no atuador)
# altura do assento da cabeça dos parafusos do flange, medida da face do
# atuador, em cada junta (ombro da frente, ombro de lado, giro e cotovelo):
# fica logo depois do cubo. Dá M3 x 12 nas duas de 9 mm, M3 x 16 na de 13 e
# M3 x 25 na da frente do ombro, em que o cubo atravessa o colar
ASSENTO_FLANGE_BRACO = (22.0, 13.0, 9.0, 9.0)
D_REBAIXO_ARRUELA_M4 = 9.6   # cabeça do M4 com a arruela de 9 mm; serve também à arruela larga de 9 mm do M3
# servos STS3215. O corpo é preso por parafusos autoatarraxantes de 2 mm, de
# 6 mm de comprimento, nos furos da carcaça. A peça que o servo move é presa
# por M3 de cabeça abaulada nos furos do disco, sem arruela
D_FURO_PA2 = 2.4             # furo passante
D_CABECA_PA2 = 4.6           # rebaixo da cabeça
SOB_CABECA_PA2 = 3.0         # plástico sob a cabeça: dos 6 mm do parafuso, 3 entram no servo
D_PILAR_SERVO = 5.5          # pilar que encosta na carcaça em volta de cada furo
SOB_CABECA_DISCO = 3.5       # plástico sob a cabeça do M3 x 6 do disco de saída (2,5 mm de rosca)
SOB_CABECA_DISCO_TRAS = 5.8  # e do M3 x 8 do disco de trás (2,2 mm de rosca)
# furo para a cabeça do parafuso que prende o disco no eixo; com 8 mm ele se
# junta aos rebaixos das cabeças dos M3, em vez de deixar uma parede de 0,25 mm
D_CENTRO_DISCO = 8.0
D_PINO_TRAS_SERVO = 8.0      # rebaixo para a ponta do pino de trás, onde o disco de trás não é usado
# punho: quatro M3 x 16 de cabeça abaulada sobem de dentro da palma, atravessam
# o teto dela, o pescoço da mão e o prato, e pegam a rosca do disco do servo
SOB_CABECA_PUNHO = 13.5
ACESSO_PUNHO = 5.0           # furos no piso do punho para a chave dos dois parafusos do servo
# janela por onde os plugues entram nos conectores, que ficam na tampa de
# baixo do servo: na prateleira do servo de giro do pescoço e na travessa do
# punho. (de, até, meia largura), do eixo para trás
JANELA_PLUGUE_SERVO = (11.2, 17.6, 11.0)
# cabo do servo dos dedos: três fios de 26 AWG com um plugue em cada ponta.
# O servo entra pelas costas da mão já com o plugue ligado. Um rebaixo na
# parede de trás da palma, aberto para as costas,
# dá lugar ao plugue e à curva dos fios: (fundura, quanto começa abaixo do
# conector, quanto passa acima dele)
REBAIXO_PLUGUE_MAO = (2.5, 0.35, 3.3)
# dali os fios sobem ao lado do ressalto de baixo do servo, num canal raso da
# mesma parede: (fundura, largura a partir da parede do lado da coxa)
CANAL_CABO_MAO = (1.2, 5.3)
# passagem no teto da palma, encostada na parede do lado da coxa. É do
# tamanho do plugue, que passa por ela uma vez, na montagem: (comprimento, largura)
PASSAGEM_TETO_MAO = (10.4, 5.0)
# rasgo do cabo no punho, igual no pescoço da mão e no prato: (direção, em
# graus a partir da frente, virando para a esquerda; largura; raio do fundo).
# Fica na diagonal de trás, do lado do tronco, entre dois parafusos do punho.
# O cabo sai pelo rasgo do prato e enrola na borda dele quando a mão gira
RASGO_CABO_PUNHO = (225.0, 3.6, 7.6)
# Pernas, por junta: quadril de lado, quadril da frente, giro, joelho,
# tornozelo de lado e tornozelo da frente.
# Plástico sob a cabeça do parafuso da carcaça. O rebaixo é o que sobra da
# chapa (10, 13, 14, 13, 8 e 10 mm) e esconde a cabeça com a arruela (3,5 mm).
# Parafusos M3 x 12, 16, 12, 16, 8 e 10.
SOB_CABECA_PERNA = (6.5, 9.5, 8.0, 9.5, 4.0, 6.0)
# Altura, a partir da face do atuador, em que assenta a cabeça do parafuso do
# flange. Parafusos M4 x 20, M4 x 25, M3 x 25, M4 x 25, M3 x 8 e M3 x 20.
# No lateral do tornozelo os parafusos vão sem arruela, da carcaça e do
# flange: o rebaixo da arruela não cabe na manivela nem na antepara.
ASSENTO_FLANGE_PERNA = (16.0, 21.0, 21.2, 21.0, 5.0, 17.0)

# tronco
TRONCO_LARGURA = 174.0
TRONCO_X = (-62.0, 66.0)             # de trás para a frente
TRONCO_Z = (592.0, 752.0)
PELVE_LARGURA = 2 * (Y_QUADRIL + 44.0)   # até a borda dos atuadores laterais do quadril
PELVE_X = (-46.0, 50.0)

# quadril: ordem das juntas lado -> frente -> giro
Z_QUADRIL_LADO = 548.0   # eixo do atuador lateral, que fica dentro da pelve
CHAPA_PELVE = 10.0       # chapa de trás da pelve, onde os dois atuadores laterais são aparafusados
X_QUADRIL_LADO = PELVE_X[0] + CHAPA_PELVE   # face de fixação desse atuador (saída para trás)
Y_GIRO_COXA = Y_QUADRIL   # eixo do giro, na linha da perna (passa pelo joelho e pelo tornozelo)
Z_GIRO_COXA = 355.0      # face de fixação do atuador de giro (saída para baixo)
RAIO_LOBO_PELVE = 46.0   # a pelve envolve cada atuador lateral com este raio
# A bateria fica de comprido, da frente para trás, para a cintura ser fina:
# 71 mm de largura no lugar de 106. Com isso o mini PC não cabe mais atrás
# dela e sobe para as costas do peito, como uma mochila.
BATERIA = (106.0, 71.0, 85.0)        # 10S2P de células 21700 deitadas (x, y, z)
BATERIA_X = (TRONCO_X[1] - 5.0 - BATERIA[0], TRONCO_X[1] - 5.0)   # de trás para a frente
MINI_PC = (40.0, 90.0, 90.0)         # limite de tamanho (x, y, z)
MINI_PC_X = -47.0                    # face da frente do mini PC, 2 mm atrás da bateria
MINI_PC_Z = 650.0                    # face de baixo
CINTURA_LARGURA = 80.0               # tronco estrutural na altura da bateria
CINTURA_X = (-50.0, 64.0)
Z_ALARGA = 684.0                     # daqui para cima o tronco tem a largura dos ombros

# cabeça em forma de ovo: mais larga em cima, afinando para o queixo
CABECA_RX, CABECA_RY = 62.0, 55.0    # meia profundidade e meia largura no ponto mais largo
CABECA_RZ_CIMA = 56.0                # do ponto mais largo ao alto da cabeça
CABECA_Z0 = 768.0                    # queixo
CABECA_X = 8.0
# gola: o alto do peito é rebaixado em volta do pescoço, entre os dois
# atuadores da frente dos ombros (esfera de raio GOLA_RAIO)
GOLA_RAIO = 31.0
GOLA_CENTRO = (5.0, 0.0, 772.0)
Z_PESCOCO = GOLA_CENTRO[2] - GOLA_RAIO   # 741: fundo da gola

# tornozelo: o pé inclina para o lado em volta de um pino, logo acima do
# atuador da frente (57 mm de diâmetro, eixo a 60 mm do chão). O atuador que
# faz esse movimento fica na panturrilha e puxa o pé por uma biela
Z_TORNOZELO_LADO = mm(dim.Z_TORNOZELO_LADO)   # altura do pino
Z_ATUADOR_TORNOZELO = 166.0                  # eixo do atuador lateral, na panturrilha
BRACO_BIELA = mm(dim.BRACO_BIELA)
PAREDE_CANELA = 2.5      # parede da casca da canela onde ela trabalha como estrutura
PINO_TORNOZELO = 8.0     # diâmetro do pino (parafuso M8 de haste lisa)
ORELHA_DE_TRAS = 11.0    # espessura da orelha de trás do berço, que leva a biela
ESP_BERCO = 10.0         # chapa do berço, entre as orelhas e o atuador da frente do tornozelo
# As chapas da perna ficam só do lado de fora, e o peso desce pelo meio: o
# momento de lado pede chapas mais grossas que os 8 mm padrão (ver
# cad/resistencia.py). Para a perna não alargar por fora, os atuadores da
# frente do quadril e do joelho ficam mais para dentro que a face dos outros
# de eixo lateral, e a espessura a mais cresce para dentro.
RECUO_JOELHO = 6.0
RECUO_QUADRIL = 8.0
DISCO_ATUADOR = 13.0     # disco preso à carcaça desses dois atuadores (canela e elo do quadril)
ESP_GIRO = 14.0          # prateleiras acima e abaixo do atuador de giro da coxa
ELO_TRAS = 12.0          # chapa de trás do elo do quadril, por baixo da almofada branca
# Cabos da perna (ver humanoide/cabos_perna.py). Nas três juntas grandes (lado
# e frente do quadril, joelho) os fios cruzam a junta em espiral, como no colar
# do ombro: em volta do cubo da peça movida, dentro do furo central da chapa em
# que o atuador é preso. No elo do quadril e na canela esse furo é maior que o
# ressalto de centragem do atuador, para caber a espiral
R_ESPIRAL_PERNA = 31.0
# a fita sai do furo de lado, por um rasgo estreito: largura e fundura, a
# partir da face de fora da chapa
RASGO_ESPIRAL = (3.2, 8.0)
# direção desse rasgo nos discos do quadril e do joelho: para trás e para
# baixo, entre dois parafusos da carcaça (graus a partir da frente, subindo)
ANG_RASGO_ESPIRAL = -135.0
# e, na chapa de trás da pelve, para cima e para o meio, até a boca do duto
ANG_RASGO_PELVE = 135.0
# canaletas em que a fita corre deitada, do cubo para fora: largura e fundura
CANALETA_FIOS = (9.0, 3.5)
# furo no piso da canela, ao lado da haste do tornozelo, por onde desce o
# cabo do atuador da frente do tornozelo: meio (x, y), comprimento e largura
FURO_PISO_CANELA = (-8.0, 33.5, 8.0, 7.0)
# rebaixo raso na face de dentro da parede da canela, do lado de dentro da
# perna, por onde os fios descem deitados entre a parede e o atuador lateral
# do tornozelo: x de, x até, z de, z até, fundura. A parede de 2,5 mm fica
# com 1,5 mm nesse trecho
RELEVO_CANELA = (-10.0, 2.0, 152.0, 177.0, 1.0)
ALTO_CANALETA_COXA = 57.0   # até onde sobe, a partir do eixo do joelho, a canaleta da chapa da coxa
BAIXO_CANALETA_ELO = 52.0   # e até onde desce, a partir do eixo, a da chapa de trás do elo do quadril
PELE_COXA = 1.0          # as chapas de fora da coxa enchem a casca até este tanto da superfície
# estrutura da pelve: chapa de trás, bloco entre os dois atuadores laterais do
# quadril e piso da bateria, numa peça só
FOLGA_FURO_PELVE = 1.0   # entre as orelhas do atuador e o furo em que ele entra
QUILHA_PELVE = 24.0      # quanto o bloco desce abaixo do eixo, entre os dois atuadores
PISO_BATERIA = 4.0       # espessura do piso em que a bateria apoia
# caixa da bateria: duas paredes de lado e um teto, na mesma peça da estrutura
# da pelve. Por fora as paredes são a faixa preta da cintura. A bateria entra
# pela frente, como uma gaveta; a frente e as costas são tampas aparafusadas
FOLGA_BATERIA = 1.0      # em volta da bateria, dentro da caixa
TETO_BATERIA = 3.5       # os atuadores da frente dos ombros ficam 1 mm acima dele
BATENTE_TAMPA = 8.0      # soleira e verga onde a tampa da frente é aparafusada
DUTO_CABOS = (16.0, 8.0)     # largura e altura do duto dos cabos, por cima da espinha da pelve
CANAL_CABOS = 6.0        # fundura do canal dos cabos na tampa de trás da cintura
# estrutura do peito: uma peça só, aberta na frente. Atrás, a chapa das costas,
# onde o mini PC encosta; dos lados, um disco para cada atuador da frente do
# ombro e, por baixo dele, um berço que desce até a parede da caixa da bateria
CHAPA_COSTAS = 5.0       # chapa das costas do peito; o mini PC é preso nela
# ---- cabos do tronco (versão 0.28)
# janela no alto da tampa de trás da cintura, por onde os cabos das pernas e
# os da bateria passam do canal para baixo do mini PC: meia largura e altura
JANELA_TAMPA_TRAS = (16.0, 11.0)
# janela de cada lado da chapa das costas, ao lado do mini PC, por onde os
# cabos passam da casca das costas para dentro do peito: y de, y até, z de, z até
JANELA_COSTAS = (47.0, 59.0, 700.0, 724.0)
# Reservas de espaço da eletrônica (x, y, z). Não são peças do modelo: as
# placas ainda não foram escolhidas. Entram na conferência dos cabos
# (cad/cabos_tronco.py), que confere se estão livres e se cabem nas cascas.
# Barramento de energia, embaixo do mini PC: é onde chegam a bateria e os
# cabos das pernas e de onde saem os dos braços
BARRAMENTO = ((-79.0, -58.0), (-32.0, 32.0), (640.0, 648.0))
# adaptadores e conversor, atrás da tampa da frente do peito: um bloco no
# centro, à frente do servo do pescoço, e uma faixa de um ombro ao outro, à
# frente dos atuadores
RESERVA_PEITO_CENTRO = ((14.0, 31.0), (-19.0, 19.0), (688.0, 735.0))
RESERVA_PEITO_FRENTE = ((31.0, 53.0), (-56.0, 56.0), (694.0, 739.0))
# fusível, na baia do lado esquerdo do mini PC, dentro da casca das costas
RESERVA_FUSIVEL = ((-78.0, -58.0), (47.0, 63.0), (656.0, 704.0))
# cabos da cabeça. Atrás do pescoço a casca do peito tem uma abertura por
# onde eles entram: (x de, x até, meia largura). Dali seguem por cima do
# servo de giro e passam para as costas por um rasgo na parede de cima do
# peito, atrás do bolso do servo: (x de, x até, meia largura)
# Chave de laço nas costas, do lado direito: uma tomada de painel XT90 presa
# na casca e uma chave XT90-S com um laço de fio. Tirar a chave corta o
# barramento dos motores; pôr de volta faz a pré-carga. As medidas da tomada
# são estimativa: só achei 42 x 25,3 x 19 mm para a de painel, sem dizer qual
# medida é qual.
CHAVE_LACO = (-90.5, -55.0, 700.0)      # face em que o flange apoia (x) e centro (y, z)
CHAVE_FLANGE = (2.0, 19.0, 42.0)        # espessura, largura e altura do flange
CHAVE_CORPO = (10.5, 21.0)              # seção do corpo do conector (y, z)
CHAVE_DENTRO = (16.0, 6.0)              # corpo para dentro do flange e terminais de solda
CHAVE_FORA = 27.0                       # do flange à ponta da chave encaixada
CHAVE_ALCA = (8.0, 3.5)                 # raio do laço de fio e diâmetro do fio
RESERVA_CHAVE = ((CHAVE_LACO[0] + 2.5, CHAVE_LACO[0] + sum(CHAVE_DENTRO)),
                 (CHAVE_LACO[1] - CHAVE_CORPO[0] / 2, CHAVE_LACO[1] + CHAVE_CORPO[0] / 2),
                 (CHAVE_LACO[2] - CHAVE_CORPO[1] / 2, CHAVE_LACO[2] + CHAVE_CORPO[1] / 2))
ABERTURA_NUCA = (-33.0, -18.0, 12.0)
RASGO_NUCA = (-44.5, -34.0, 6.0)
X_EMENDA_PEITO = 34.0    # daqui para a frente o peito é uma tampa
PAREDE_PEITO = 4.0       # parede que acompanha a casca, do disco do ombro à chapa das costas
D_DISCO_OMBRO = 66.0     # disco em que o atuador da frente do ombro é aparafusado pela face
# colar do ombro: entre o peito e o braço, em volta do cubo do suporte do
# ombro. É a caixa da espiral do cabo, que enrola e desenrola quando o braço
# gira para a frente e para trás. O anel de fora é do peito; a aba que fecha
# a caixa do lado do braço é do suporte do ombro e gira com ele
COLAR_OMBRO = 13.0       # quanto o braço fica mais para fora por causa do colar
R_COLAR_OMBRO = D_DISCO_OMBRO / 2
PAREDE_COLAR = 1.5
ABA_COLAR = 1.5
# rasgo por onde a fita de cabos entra no colar, vinda de dentro do peito:
# (raio do meio, ângulo a partir da frente, subindo, e os dois lados do rasgo)
RASGO_COLAR = (30.1, 30.0, 2.6, 13.5)
# rasgo na aba por onde a fita sai do colar para o braço, encostada no cubo
RASGO_ABA = (19.6, -20.0, 2.8, 13.5)
# lingueta na ponta da luva, onde o cabo é preso antes de passar para o
# braço: (de, até) em graus, como na sela, e comprimento
LINGUETA_LUVA = (232.0, 250.0, 12.0)
# rasgo no piso do braço, do lado do tronco, por onde os fios descem para o
# garfo do cotovelo: (meia largura, raio de dentro)
RASGO_PISO = (6.75, 24.6)
# do lado do tronco o teto do garfo do cotovelo acaba a este tanto do eixo,
# para o lado de fora: é a faixa que o cabo varre quando o braço gira. Em
# volta do cubo fica um disco com este raio
CORTE_TETO_GARFO = (4.0, 18.5)
FOLGA_OMBRO = 1.0        # entre o corpo desse atuador e o berço
BERCO_OMBRO = 15.0       # atrás do eixo do ombro, o berço sobe este tanto acima dele
MEIO_BERCO = 34.0        # o berço vai deste tanto atrás do eixo do ombro ao mesmo tanto à frente
PRATELEIRA_PESCOCO = 4.0     # prateleira e nervuras em volta do servo de giro do pescoço
# o peito é preso em cada parede da caixa da bateria por 4 parafusos M4, de
# dentro da caixa para o berço: a este tanto à frente e atrás do eixo dos
# ombros, nestas duas alturas
PARAFUSOS_PEITO = (24.0, 660.0, 678.0)

# pescoço e cabeça. O servo de inclinação fica preso no alto do pescoço,
# dentro de uma bola centrada no eixo dele. A cabeça tem por baixo um soquete
# redondo em volta da bola e pendura no servo por duas chapas, uma no disco
# de saída e outra num pino do lado oposto
Z_INCLINA = CABECA_Z0 + 18.0     # eixo de inclinação da cabeça
Y_INCLINA = 17.0                 # face de saída do servo de inclinação
RAIO_PESCOCO = 19.0
GARGANTA = (22.0, 54.0)          # meio ângulo do cone da frente do pescoço: de frente e de lado
BOLA_PESCOCO = 27.0              # raio da bola do alto do pescoço
FOLGA_BOLA = 1.0                 # entre a bola e o soquete da cabeça
PAREDE_BOLA = 5.0                # parede da bola atrás do servo, onde ele é aparafusado
# garfo do pescoço: do lado do disco de saída, a bola continua para fora e
# sobem dois dentes, onde o servo de inclinação é aparafusado pela tampa de
# cima: (altura acima do eixo, espessura, largura do rasgo do eixo, meia largura)
GARFO_PESCOCO = (32.5, 2.9, 7.0, 15.0)
CANAL_PESCOCO = (10.0, 6.0)      # canal dos cabos atrás do pescoço: largura e fundura
# guia dos cabos dentro da cabeça: uma lingueta curva pendurada no prato, com
# o centro no eixo de inclinação. (raio de dentro, espessura, meia largura,
# ângulo em que acaba, medido da frente para cima e para trás, em graus)
GUIA_CABECA = (43.8, 3.0, 5.0, 152.0)
CHAPA_CABECA = 3.0               # chapas que penduram a cabeça no servo
PRATO_CABECA = 4.0               # prato da cabeça, por cima do servo
PAREDE_CABECA = 2.0              # espessura da casca da cabeça
# volumes reservados na cabeça (x, y, z); os modelos não foram escolhidos
CAMERA = (18.0, 38.0, 38.0)      # atrás do visor
CAMERA_X = 38.0                  # face de trás dela
ALTO_FALANTE = (20.0, 40.0, 40.0)
ALTO_FALANTE_X = -38.0           # face de trás dele
MASSA_CAMERA = 0.03              # kg, estimativa
MASSA_ALTO_FALANTE = 0.04
INCLINA_CABECA = 30.0            # graus, para cima e para baixo
GIRA_CABECA = 70.0               # graus, para cada lado

# braço. As quatro peças são em L e seguram o atuador só de um lado. Para
# aguentar o torque de pico do atuador em qualquer direção, elas enchem a
# casca por dentro, como as chapas de fora da coxa
DESVIO_COTOVELO = 6.0    # quanto o atuador do cotovelo fica para dentro da linha do braço
# sela do suporte do ombro: entre o tronco e o atuador lateral do ombro, do
# disco de trás até X_SELA. Fica na fatia do lado do tronco por onde a casca
# do braço nunca passa (ela é aberta de 30 a 212 graus e o braço abre até
# 110: sobra de 140 a 212). Ângulos medidos a partir de +Y, subindo
SELA_OMBRO = (143.0, 209.0)
X_SELA = 20.0
FOLGA_SELA = 0.3         # entre a sela e o corpo do atuador, que é preso nela
# luva: tubo fino em volta do corpo do atuador lateral do ombro, do disco de
# trás até X_LUVA. Mais à frente a casca do braço fecha e não sobra parede
# para ela. É redonda em volta do eixo em que o braço abre, e a casca do
# braço gira por fora dela
LUVA_OMBRO = 2.5
RAIO_LUVA = 57.0 / 2 + FOLGA_SELA + LUVA_OMBRO
X_LUVA = 12.0
ALTO_BRACO = 26.0        # a coluna de trás do braço sobe este tanto acima do eixo do ombro
BOLSO_PLUGUE = 7.0       # fundura do bolso do plugue do atuador de giro, na coluna do braço
# encosto: do piso até 1 mm acima do atuador de giro, a coluna do braço avança
# até o corpo dele, dos dois lados do plugue, e para a frente até este tanto
# atrás do eixo. Compensa o bolso do plugue, que enfraquece a coluna. O
# atuador continua entrando pela frente, já com o cabo ligado
ENCOSTO_BRACO = 24.0
FRENTE_GARFO = 20.0      # a chapa do garfo do cotovelo vai até este tanto à frente do eixo
# cunha no canto entre o teto e a chapa do garfo: enche o espaço acima do
# atuador do cotovelo, da chapa para dentro e até este tanto à frente do eixo
CUNHA_GARFO = (15.5, 12.0)
# canaleta na cunha, por onde o cabo vem de trás, por cima do atuador do
# cotovelo, e vira para o eixo do giro: (largura, raio da curva, distância do
# trecho reto ao eixo do giro, para o lado de fora, e altura). É um túnel
# baixo, rente ao corpo do atuador: por cima dele a cunha continua inteira
CANALETA_CUNHA = (7.5, 7.0, 11.5, 8.0)
BOCA_CANALETA = 2.5      # quanto a boca da canaleta abre de cada lado, nos 2 mm da ponta
# o plugue do atuador do cotovelo aponta para cima e para trás: graus a partir
# de cima. Reto para cima ele fica no caminho do cabo que cruza o giro do
# braço; mais para trás do que isso ele não cabe na cotoveleira
PLUGUE_COTOVELO = 36.0
# abertura de lado na canaleta, por onde sai o cabo do atuador do cotovelo:
# largura. Fica na direção do plugue
DERIVA_CUNHA = 6.5
D_DISCO_ANTEBRACO = 56.0     # disco do antebraço, por baixo da tampa do cotovelo
MEIA_CHAPA_ANTEBRACO = 26.0  # meia largura da chapa que desce desse disco
# corpo do antebraço: uma calha oca que segue a casca por dentro, aberta do
# lado do tronco e fechada por uma tampa. O servo do punho entra por esse lado
PAREDE_ANTEBRACO = 2.5
CORTE_TAMPA_ANTEBRACO = 13.0  # a calha vai do lado de fora até este tanto do meio para o lado do tronco
ALTO_ANTEBRACO = 60.0         # o teto da calha fica este tanto abaixo do eixo do cotovelo
TETO_ANTEBRACO = 4.0
TRAVESSA_PUNHO = 4.0          # parede por cima do servo do punho
COLAR_PUNHO = 5.0             # altura dos dois colares que seguram os lados do servo, um em cada ponta
PRATELEIRA_PUNHO = 3.0        # apoio embaixo da metade de trás do servo
# punho: a mão não fica pendurada só no disco do servo. O piso da calha tem um
# furo; por ele passa o pescoço da mão, preso por cima num prato que é mais
# largo que o furo. Forçada de lado, a mão apoia no piso por baixo e o prato
# apoia por cima, e o servo só leva o giro
Z_PALMA = 10.0                # alto da palma, acima do punho
PISO_PUNHO = 5.0
FOLGA_PUNHO = 0.2             # entre o piso e o prato, e entre o furo e o pescoço da mão
D_PESCOCO_MAO = 22.0
PRATO_PUNHO = (30.0, 4.0)     # diâmetro e espessura
BATENTE_MAO = 29.0            # diâmetro do batente da mão, que apoia no piso por baixo
# mão: o servo fica de pé dentro da palma, com o eixo atravessado, na linha
# dos nós dos dedos. Os quatro dedos são uma peça só, o pente: um braço de
# cada lado da palma e, por baixo dela, uma barra de onde saem os dedos. O
# braço da frente é preso no disco do servo; o de trás gira num pino. O
# polegar é fixo na palma, do lado para onde os dedos fecham, e desce quase
# paralelo a eles: os dedos fecham até encostar nele, como numa pinça
TETO_PALMA = 6.0              # parede da palma por cima do servo, onde o pescoço da mão é preso
MEIA_PALMA = (26.0, 16.0)     # meia largura e meia espessura da palma
RAIO_PALMA = 19.0             # a palma é redonda embaixo, em volta do eixo dos dedos
BRACO_PENTE = 4.0             # espessura de cada braço do pente
DISCO_PENTE = 26.0            # diâmetro do braço em volta do eixo
DEDO = (11.0, 12.0)           # largura e espessura de cada dedo
VAO_DEDOS = 1.4               # vão entre dois dedos
NO_DEDO = 46.0                # do eixo até o nó do meio de cada dedo
PONTAS_DEDOS = (25.0, 28.0, 26.5, 20.5)   # do nó do meio até a ponta, do indicador ao mínimo
DOBRA_DEDOS = 22.0            # quanto a ponta de cada dedo é dobrada para o lado do polegar (graus)
BARRA_PENTE = (8.0, 30.0)     # espessura da barra e quanto ela passa para trás dos dedos (graus)
POLEGAR = (56.0, 17.0)        # comprimento e inclinação para o lado da coxa (graus)
LADO_POLEGAR = 13.0           # a seção dele é quadrada
RAIZ_POLEGAR = (14.0, 8.0)    # onde ele nasce: para o lado da coxa e acima do eixo dos dedos
BASE_POLEGAR = (3.0, 10.0)    # reforço da palma onde o polegar nasce: espessura e até onde desce, abaixo do eixo
CURSO_MAO = (-40.0, 18.0)     # dos dedos abertos para trás até fechados contra o polegar (graus)
FUNDO_DO_BRACO = 35.5    # com o cotovelo todo dobrado, a chapa do antebraço sobe até aqui acima do eixo

# impressora
VOLUME_IMPRESSORA = (350.0, 350.0, 350.0)

# densidades para estimar a massa das peças impressas (g/cm³)
DENSIDADE = {"PA-CF": 1.17, "PETG": 1.27, "ASA": 1.07, "PLA": 1.24, "TPU": 1.21}
