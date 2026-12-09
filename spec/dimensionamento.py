"""Dimensionamento preliminar do humanoide de 90 cm.

Uso:  python spec/dimensionamento.py

Calcula massa total, torque de cada junta nas posturas críticas e autonomia
da bateria. Usa só a biblioteca padrão.

As massas da estrutura são ESTIMATIVAS de projeto; as dos atuadores vêm dos
manuais do fabricante. Depois do teste de bancada e das primeiras peças
impressas, troque os valores em MASSA e CAPACIDADE e rode de novo.

O CAD (cad/humanoide/parametros.py) lê a geometria e as massas deste arquivo.
"""
import math

G = 9.81

# ---------------------------------------------------------------- geometria (m)
ALTURA = 0.900
Z_TORNOZELO = 0.060          # eixo do tornozelo acima do chão
Z_TORNOZELO_LADO = 0.103     # pino em que o pé inclina para o lado, logo acima do atuador da frente
BRACO_BIELA = 0.020          # braço da manivela e da orelha do berço: a biela fica a 20 mm do eixo
EMPURRAO_LATERAL = 0.15      # força de lado no pé, em fração do peso (estimativa)
L_CANELA = 0.195
L_COXA = 0.200
Z_JOELHO = Z_TORNOZELO + L_CANELA
Z_QUADRIL = Z_JOELHO + L_COXA
Z_OMBRO = 0.715
L_BRACO = 0.150
L_ANTEBRACO = 0.150
L_GARRA = 0.100              # do punho à ponta dos dedos
DIST_QUADRIS = 0.100         # entre os eixos das duas pernas
DIST_OMBROS = 0.274          # com o colar de 13 mm de cada lado, por onde passa o cabo
PE_COMPRIMENTO = 0.160
PE_LARGURA = 0.085
PE_PARA_FORA = 0.0065        # o pé fica deslocado para fora da linha da perna: 36 mm por dentro, 49 mm por fora
PE_CALCANHAR = 0.050         # do eixo do tornozelo até a borda de trás

# ------------------------------------------------------------------ massas (kg)
MASSA = {
    "atuador_grande": 0.621,  # RobStride 06 (manual: 621 g ± 3 g)
    "atuador_pequeno": 0.310, # RobStride 00 (manual: 310 g ± 3 g)
    "servo": 0.06,            # Feetech STS3215, 55 g
    "pe": 0.20,
    "canela": 0.30,           # estrutura + carenagem
    # ferragens do tornozelo com biela, pesos de catálogo e de tabela de parafuso:
    "biela": 0.055,           # 2 terminais rotulares M5 (18 g cada), haste M5 com 2 porcas, 2 parafusos M5
    "pino_tornozelo": 0.060,  # parafuso M8 x 75, porca, 2 arruelas e 2 buchas de bronze 8 x 12 x 12
    "coxa": 0.65,             # elo do quadril, suporte do giro e coxa maciços (0,56) mais a casca
    "pelve": 0.75,            # estrutura da pelve com a caixa da bateria, as duas tampas e as cascas
    "tronco": 1.05,           # peito: estrutura e cascas (a cintura passou para a pelve)
    "bateria": 1.20,          # 10S, cerca de 6 Ah
    "eletronica": 0.60,       # computador, CAN, conversores, botão de emergência
    "cabeca": 0.45,           # casca, visor, câmera, microfone, alto-falante
    "braco": 0.37,            # suporte do ombro, braço e garfo do cotovelo maciços (0,32) mais as cascas
    "antebraco": 0.155,
    "garra": 0.105,
    "cabos_parafusos": 0.50,
}
CARGA_UTIL = 0.30            # kg na garra, braço esticado

# ---------------------------------------------- capacidade alvo dos atuadores
# (torque contínuo, torque de pico) em N·m na saída, dos manuais do fabricante.
#   G: RobStride 06, redutor planetário 9:1 (quadril, lado e frente, e joelho).
#      11 N·m é o nominal girando a 100 rpm, com dissipador de 130 x 160 mm.
#   P: RobStride 00, redutor planetário 10:1 (giro do quadril, tornozelos e braços).
#      O nominal girando a 100 rpm é 5 N·m; PARADO, que é como o robô segura uma
#      postura, o manual dá 3,6 N·m contínuos, com dissipador de 90 x 85 mm.
# Confirmar na bancada (etapa 2), com o atuador preso em plástico.
CAPACIDADE = {
    "G": (11.0, 36.0),
    "P": (3.6, 14.0),
}
# RobStride 00 parado: por quantos segundos ele segura cada torque (manual, 1.3)
PARADO_P = ((14, 1.5), (12, 2), (10, 5), (9, 9), (8, 16), (7, 43), (6, 74), (5, 110))
FATOR_DINAMICO = 2.0         # pico exigido = estático x fator (passo, impacto)
ATRITO_SOLA = 0.8            # borracha em piso seco

# ------------------------------------------------------------------- energia
BATERIA_V = 36.0             # 10S
BATERIA_AH = 6.0
POTENCIA_W = {"parado em pé": 60.0, "andando": 180.0, "pico (segundos)": 900.0}


def m(nome):
    return MASSA[nome]


def massa_perna():
    """Perna inteira, com os seis atuadores.

    Ordem das juntas do quadril: lado (atuador preso na pelve), frente e giro
    (atuador dentro da coxa).
    """
    return (m("pe") + 2 * m("atuador_pequeno")          # tornozelo: 2 juntas
            + m("biela") + m("pino_tornozelo")
            + m("canela") + m("atuador_grande")          # joelho
            + m("coxa") + 2 * m("atuador_grande")        # quadril: lado e frente
            + m("atuador_pequeno"))                      # giro da coxa


def massa_braco():
    return (4 * m("atuador_pequeno") + m("braco") + m("antebraco")
            + 2 * m("servo") + m("garra"))


def massa_tronco():
    return (m("pelve") + m("tronco") + m("bateria") + m("eletronica")
            + m("cabeca") + 2 * m("servo") + m("cabos_parafusos"))


def massa_total():
    return 2 * massa_perna() + 2 * massa_braco() + massa_tronco()


def raio_medio_da_sola(passos=80):
    """Distância média dos pontos da sola ao eixo de giro da perna, que passa
    pelo tornozelo. Com o peso espalhado por igual na sola, o torque para
    girar o pé no chão é atrito x peso x esta distância."""
    soma = 0.0
    for i in range(passos):
        x = -PE_CALCANHAR + (i + 0.5) * PE_COMPRIMENTO / passos
        for j in range(passos):
            y = PE_PARA_FORA - PE_LARGURA / 2 + (j + 0.5) * PE_LARGURA / passos
            soma += math.hypot(x, y)
    return soma / passos ** 2


def momento(itens):
    """Soma de massa x distância x g para uma lista de (massa, distância)."""
    return G * sum(massa * dist for massa, dist in itens)


def torques():
    """Devolve lista de (junta, classe, postura, torque estático, modo).

    modo: "pico"     -> exigido = estático x FATOR_DINAMICO, compara com o pico
          "limite"   -> máximo físico utilizável, compara com o pico
          "continuo" -> postura mantida por minutos, compara com o contínuo
    """
    total = massa_total()
    # massa da perna de apoio abaixo do joelho (metade do atuador do joelho)
    abaixo_joelho = (m("pe") + 2 * m("atuador_pequeno") + m("canela")
                     + m("biela") + m("pino_tornozelo")
                     + 0.5 * m("atuador_grande"))
    acima_joelho = total - abaixo_joelho
    acima_dois_joelhos = total - 2 * abaixo_joelho
    casos = []

    # Joelho: corpo equilibrado sobre o tornozelo, joelho avançado
    def avanco(flexao):
        return L_CANELA * math.sin(math.radians(flexao / 2))

    casos.append(("Joelho", "G", "em pé nas duas pernas, joelhos dobrados 30 graus",
                  acima_dois_joelhos / 2 * G * avanco(30), "continuo"))
    for flexao in (30, 45, 60):
        casos.append(("Joelho", "G",
                      f"apoio em uma perna, joelho dobrado {flexao} graus",
                      acima_joelho * G * avanco(flexao), "pico"))
    casos.append(("Joelho", "G", "agachado nas duas pernas, joelhos a 90 graus",
                  acima_dois_joelhos / 2 * G * avanco(90), "pico"))

    # Quadril lateral: apoio em uma perna, resto do corpo pendurado ao lado.
    # Da perna de apoio, só o atuador lateral fica do lado da pelve.
    perna_abaixo_quadril = massa_perna() - m("atuador_grande")
    resto = total - perna_abaixo_quadril
    casos.append(("Quadril (lado)", "G", "apoio em uma perna, corpo ereto",
                  resto * G * DIST_QUADRIS / 2, "pico"))

    # Quadril frente: levantar a perna esticada até a horizontal
    perna_solta = [
        (m("atuador_pequeno"), 0.07),               # giro da coxa
        (m("coxa"), L_COXA / 2),
        (m("atuador_grande"), L_COXA),
        (m("canela"), L_COXA + L_CANELA / 2),
        (2 * m("atuador_pequeno") + m("biela") + m("pino_tornozelo"), L_COXA + L_CANELA),
        (m("pe"), L_COXA + L_CANELA + 0.03),
    ]
    casos.append(("Quadril (frente)", "G", "perna esticada na horizontal",
                  momento(perna_solta), "pico"))
    acima_quadril = massa_tronco() + 2 * massa_braco()
    altura_cm = 0.20          # centro de massa do tronco acima do quadril
    casos.append(("Quadril (frente)", "G",
                  "apoio em uma perna, tronco inclinado 30 graus",
                  acima_quadril * G * altura_cm * math.sin(math.radians(30)), "pico"))

    # Quadril giro: o máximo útil é o que faz o pé de apoio escorregar girando
    casos.append(("Quadril (giro)", "P", "girar o pé no chão com o peso todo nele",
                  ATRITO_SOLA * total * G * raio_medio_da_sola(), "limite"))

    # Tornozelo: o máximo útil é o que tomba o robô sobre a borda do pé
    ponta = PE_COMPRIMENTO - PE_CALCANHAR
    casos.append(("Tornozelo (frente)", "P",
                  "em pé nas duas pernas, peso 3 cm à frente do tornozelo",
                  total / 2 * G * 0.03, "continuo"))
    casos.append(("Tornozelo (frente)", "P", "andando (cerca de 40% do limite)",
                  0.4 * total * G * ponta, "limite"))
    casos.append(("Tornozelo (frente)", "P", "peso todo na ponta de um pé",
                  total * G * ponta, "limite"))
    casos.append(("Tornozelo (lado)", "P", "peso todo na borda de fora de um pé",
                  total * G * (PE_LARGURA / 2 + PE_PARA_FORA), "limite"))
    # o eixo lateral fica acima do chão: a força de lado no chão também pesa nele
    casos.append(("Tornozelo (lado)", "P",
                  f"o mesmo, com força de lado de {EMPURRAO_LATERAL * 100:.0f}% do peso",
                  total * G * (PE_LARGURA / 2 + PE_PARA_FORA
                               + EMPURRAO_LATERAL * Z_TORNOZELO_LADO), "limite"))

    # Braço esticado na horizontal segurando a carga útil
    carga = f"{CARGA_UTIL * 1000:.0f} g"
    braco = [
        (m("atuador_pequeno"), 0.0),                  # ombro lateral, sobre o eixo
        (m("atuador_pequeno"), 0.055),                # giro do braço
        (m("braco"), L_BRACO / 2),
        (m("atuador_pequeno"), L_BRACO),              # cotovelo
        (m("antebraco"), L_BRACO + L_ANTEBRACO / 2),
        (m("servo"), L_BRACO + L_ANTEBRACO - 0.01),
        (m("garra") + m("servo"), L_BRACO + L_ANTEBRACO + 0.03),
        (CARGA_UTIL, L_BRACO + L_ANTEBRACO + 0.06),
    ]
    casos.append(("Ombro", "P", f"segurando {carga} com o braço na horizontal",
                  momento(braco), "continuo"))
    casos.append(("Ombro", "P", f"levantando {carga} com o braço esticado",
                  momento(braco), "pico"))
    antebraco = [
        (m("antebraco"), L_ANTEBRACO / 2),
        (m("servo"), L_ANTEBRACO - 0.01),
        (m("garra") + m("servo"), L_ANTEBRACO + 0.03),
        (CARGA_UTIL, L_ANTEBRACO + 0.06),
    ]
    casos.append(("Cotovelo", "P", f"segurando {carga} com o antebraço na horizontal",
                  momento(antebraco), "continuo"))
    return casos


def main():
    total = massa_total()
    print("## Massa\n")
    print("| Conjunto | Massa (kg) |")
    print("|---|---|")
    print(f"| Uma perna (6 atuadores) | {massa_perna():.2f} |")
    print(f"| Um braço (4 atuadores, 2 servos) | {massa_braco():.2f} |")
    print(f"| Tronco, pelve, cabeça, bateria e eletrônica | {massa_tronco():.2f} |")
    print(f"| **Robô completo** | **{total:.1f}** |")
    atuadores = (6 * m("atuador_grande") + 14 * m("atuador_pequeno") + 6 * m("servo"))
    print(f"\nAtuadores somam {atuadores:.1f} kg ({100 * atuadores / total:.0f}% do robô).\n")

    print("## Torque por junta\n")
    print("| Junta | Atuador | Postura | Tipo | Exigido (N·m) | Disponível (N·m) | Folga |")
    print("|---|---|---|---|---|---|---|")
    rotulo = {"pico": "pico", "limite": "pico", "continuo": "contínuo"}
    for junta, classe, postura, estatico, modo in torques():
        continuo, pico = CAPACIDADE[classe]
        exigido = estatico * FATOR_DINAMICO if modo == "pico" else estatico
        disponivel = continuo if modo == "continuo" else pico
        nome = {"G": "06", "P": "00"}[classe]
        print(f"| {junta} | {nome} | {postura} | {rotulo[modo]} | {exigido:.1f} "
              f"| {disponivel:.1f} | {disponivel / exigido:.1f}x |")

    lado = max(estatico for junta, _, _, estatico, _ in torques()
               if junta == "Tornozelo (lado)")
    _, pico = CAPACIDADE["P"]
    print(f"\nBiela do tornozelo, com braço de {BRACO_BIELA * 1000:.0f} mm: "
          f"{lado / BRACO_BIELA:.0f} N no pior caso da tabela e "
          f"{pico / BRACO_BIELA:.0f} N com o atuador no pico.")

    print("\n## Autonomia\n")
    energia = BATERIA_V * BATERIA_AH
    print(f"Bateria de {BATERIA_V:.1f} V e {BATERIA_AH:.0f} Ah: {energia:.0f} Wh "
          f"(80% utilizável: {0.8 * energia:.0f} Wh).\n")
    print("| Situação | Potência (W) | Corrente (A) | Duração |")
    print("|---|---|---|---|")
    for nome, watts in POTENCIA_W.items():
        corrente = watts / BATERIA_V
        minutos = 0.8 * energia / watts * 60
        duracao = "—" if "pico" in nome else f"{minutos:.0f} min"
        print(f"| {nome} | {watts:.0f} | {corrente:.0f} | {duracao} |")


if __name__ == "__main__":
    main()
