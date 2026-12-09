"""Usa o modelo do simulador para responder perguntas do projeto que não
dependem de treino (docs/05-simulador-e-treino.md, seção 4).

Uso (na raiz do repositório), depois de cad\\exportar_mujoco.py:
    .venv\\Scripts\\python sim\\perguntas_do_projeto.py

Escreve sim/saida/perguntas.md.

1. Equilíbrio de lado com as pernas a 100 mm, comparado com 120 mm.
2. O limite do quadril com a coxa na horizontal, ao agachar.
3. O esforço de lado no atuador de giro do quadril, no apoio em uma perna.

As contas são paradas (peso e geometria) e os empurrões são com o robô em pé,
preso pela rigidez de teste, sem controle de equilíbrio. O que depende de o
robô andar fica para depois do treino.
"""
import math
import sys
from datetime import date
from pathlib import Path

import mujoco
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from conferir_modelo import (G, MODELO, RAIZ, RIGIDEZ_DE_TESTE, SAIDA, corpos_abaixo,  # noqa: E402
                             dim, momento_da_gravidade, por_junta, pose, tabela)

PERNA = ("quadril_lado", "quadril_frente", "quadril_giro", "joelho", "tornozelo_lado",
         "tornozelo_frente")
PESO = np.array([0.0, 0.0, -G])


def carregar(rigidez=1.0, afasta_pernas=0.0):
    """Modelo com a rigidez multiplicada e, se pedido, cada perna afastada
    para fora este tanto (m). Só o eixo do quadril de lado para baixo muda de
    lugar; a pelve fica como está."""
    modelo = mujoco.MjModel.from_xml_path(str(MODELO / "cena.xml"))
    modelo.actuator_gainprm[:, 0] *= rigidez
    modelo.actuator_biasprm[:, 1] *= rigidez
    modelo.actuator_biasprm[:, 2] *= math.sqrt(rigidez)
    modelo.body("elo_quadril_e").pos[1] += afasta_pernas
    modelo.body("elo_quadril_d").pos[1] -= afasta_pernas
    return modelo, mujoco.MjData(modelo)


def perna(lado, angulos):
    return {f"{nome}_{lado}": graus for nome, graus in zip(PERNA, angulos)}


def assentar(modelo, dados, sola="sola_e", inclina=0.0):
    """Gira o tronco `inclina` graus em volta de Y e o desloca para a sola
    dada ficar no lugar em que fica com o robô em pé. Chamar depois de pôr
    as juntas."""
    q = np.zeros(4)
    mujoco.mju_axisAngle2Quat(q, np.array([0.0, 1.0, 0.0]), math.radians(inclina))
    dados.qpos[3:7] = q
    mujoco.mj_forward(modelo, dados)
    alvo = np.array([ALVO_SOLA[0], ALVO_SOLA[1] if sola == "sola_e" else -ALVO_SOLA[1],
                     ALVO_SOLA[2]])
    dados.qpos[0:3] += alvo - dados.site(sola).xpos
    mujoco.mj_forward(modelo, dados)


def centro_de_massa(modelo, dados):
    return dados.subtree_com[modelo.body("tronco").id].copy()


def todos_menos(modelo, *raizes):
    fora = set()
    for raiz in raizes:
        fora |= set(corpos_abaixo(modelo, raiz))
    return [i for i in range(1, modelo.nbody) if i not in fora]


# posição do centro da sola esquerda com o robô em pé (m)
_m, _d = carregar()
pose(_m, _d, "zero")
ALVO_SOLA = _d.site("sola_e").xpos.copy()
MASSA = float(_m.body_mass.sum())
_pe = _m.geom("colisao_pe_e")
BORDA_DE_FORA = float(_d.geom_xpos[_pe.id][1] + _pe.size[1])      # com o sapato
BORDA_DE_DENTRO = float(_d.geom_xpos[_pe.id][1] - _pe.size[1])
pose(_m, _d, "em_pe")
ALTURA_CM = float(centro_de_massa(_m, _d)[2])


# ----------------------------------------------------------- 1. equilíbrio de lado
def empurrao_maximo(afasta, direcao, rigidez=RIGIDEZ_DE_TESTE):
    """Maior velocidade (m/s) dada de repente ao robô inteiro, na direção
    dada, da qual ele se recupera sozinho, preso só pela rigidez de teste."""
    def aguenta(v):
        modelo, dados = carregar(rigidez, afasta)
        pose(modelo, dados, "partida")
        for _ in range(int(1.0 / modelo.opt.timestep)):       # assenta
            mujoco.mj_step(modelo, dados)
        dados.qvel[0:3] += v * np.asarray(direcao, dtype=float)
        for _ in range(int(6.0 / modelo.opt.timestep)):
            mujoco.mj_step(modelo, dados)
            cima = dados.site("imu").xmat.reshape(3, 3)[2, 2]
            if cima < math.cos(math.radians(30)):
                return False
        return True
    baixo, alto = 0.0, 1.5
    for _ in range(9):
        meio = (baixo + alto) / 2
        baixo, alto = (meio, alto) if aguenta(meio) else (baixo, meio)
    return baixo


def apoio_em_uma_perna(afasta=0.0, pe_no_ar=True):
    """Pose parada com o peso todo no pé esquerdo: as duas pernas inclinam o
    mesmo ângulo, com os pés planos, até o centro de massa ficar sobre o meio
    do pé de apoio. O pé direito sai do chão dobrando a perna."""
    modelo, dados = carregar(1.0, afasta)
    meio_do_pe = ALVO_SOLA[1] + afasta
    solta = (0, -20, 0, 40, 0, -20) if pe_no_ar else (0, 0, 0, 0, 0, 0)

    def erro(graus):
        pose(modelo, dados, "em_pe")
        angulos = perna("e", (-graus, 0, 0, 0, graus, 0))
        angulos |= perna("d", (graus, solta[1], 0, solta[3], -graus, solta[5]))
        por_junta(modelo, dados, angulos)
        dados.qpos[0:3] += np.array([ALVO_SOLA[0], meio_do_pe, ALVO_SOLA[2]]) - dados.site("sola_e").xpos
        mujoco.mj_forward(modelo, dados)
        return centro_de_massa(modelo, dados)[1] - meio_do_pe

    baixo, alto = 0.0, 20.0
    for _ in range(40):
        meio = (baixo + alto) / 2
        baixo, alto = (baixo, meio) if erro(meio) > 0 else (meio, alto)
    graus = (baixo + alto) / 2
    erro(graus)
    # menor distância entre as caixas de colisão das duas pernas
    menor = min(mujoco.mj_geomDistance(modelo, dados, a.id, b.id, 1.0, None)
                for a in (modelo.geom(i) for i in range(modelo.ngeom))
                for b in (modelo.geom(i) for i in range(modelo.ngeom))
                if a.name.startswith("colisao_") and a.name.endswith("_e")
                and b.name.startswith("colisao_") and b.name.endswith("_d"))
    quadril = momento_da_gravidade(modelo, dados, "quadril_lado_e",
                                   todos_menos(modelo, "elo_quadril_e"))
    return modelo, dados, graus, menor * 1000, abs(quadril)


def equilibrio_de_lado():
    omega = math.sqrt(G / ALTURA_CM)
    geometria, empurroes = [], []
    for rotulo, afasta in (("100 mm (projeto)", 0.0), ("120 mm", 0.010)):
        fora = BORDA_DE_FORA + afasta
        geometria.append((
            rotulo,
            f"{2 * fora * 1000:.0f} mm",
            f"{2 * (BORDA_DE_DENTRO + afasta) * 1000:.0f} mm",
            f"{math.degrees(math.atan(fora / ALTURA_CM)):.1f}°",
            f"{fora * omega:.2f} m/s",
        ))
        _, _, graus, vao, quadril = apoio_em_uma_perna(afasta)
        empurroes.append((
            rotulo,
            f"{empurrao_maximo(afasta, (0, 1, 0)):.2f} m/s",
            f"{empurrao_maximo(afasta, (1, 0, 0)):.2f} m/s",
            f"{empurrao_maximo(afasta, (-1, 0, 0)):.2f} m/s",
            f"{graus:.1f}°",
            f"{vao:.0f} mm",
            f"{quadril:.1f} N·m",
        ))
    # balanço de lado ao andar, pelo pêndulo invertido: o apoio troca de pé a
    # cada passo e o centro de massa balança entre os dois
    balanco = []
    meio_do_pe = ALVO_SOLA[1]
    for passos_por_segundo in (2.5, 3.0):
        t = 1 / passos_por_segundo
        amplitude = meio_do_pe * (1 - 1 / math.cosh(omega * t / 2))
        balanco.append((f"{passos_por_segundo:g} passos por segundo", f"{t:.2f} s",
                        f"±{amplitude * 1000:.0f} mm"))
    return omega, geometria, empurroes, balanco


# ------------------------------------------------------------------- 2. agachar
ALVO_CM = 0.020      # centro de massa este tanto à frente do tornozelo (m); o pé vai de -50 a +110 mm


def mobilidade(modelo, dados):
    """Com o tronco parado, a velocidade da junta mais exigida da perna
    esquerda (rad/s) para: girar o pé a 1 rad/s em volta da vertical, com o
    centro da sola no lugar; e levar o pé de lado a 0,1 m/s, sem girar. É o
    mesmo que girar ou deslocar a pelve com o pé plantado. Devolve None quando
    a perna não consegue fazer o movimento."""
    jp, jr = np.zeros((3, modelo.nv)), np.zeros((3, modelo.nv))
    mujoco.mj_jacSite(modelo, dados, jp, jr, modelo.site("sola_e").id)
    colunas = [modelo.joint(f"{nome}_e").dofadr[0] for nome in PERNA]
    j = np.vstack([jp[:, colunas], jr[:, colunas]])

    def exigida(movimento):
        juntas = np.linalg.lstsq(j, movimento, rcond=1e-6)[0]
        if np.abs(j @ juntas - movimento).max() > 1e-6:      # o movimento não sai
            return None
        return float(np.abs(juntas).max())

    return (exigida(np.array([0, 0, 0, 0, 0, 1.0])), exigida(np.array([0, 0.1, 0, 0, 0, 0.0])))


def agachamento(joelho, modelo=None, dados=None):
    """Pose parada nas duas pernas, com os pés planos e o centro de massa
    sobre o pé. O tornozelo dobra na proporção do joelho, até 45° com o
    joelho a 120°, e o quadril inclina o tronco o que for preciso."""
    if modelo is None:
        modelo, dados = carregar()
    tornozelo = -45.0 * joelho / 120.0
    limite = math.degrees(modelo.joint("quadril_frente_e").range[0])

    def colocar(quadril):
        pose(modelo, dados, "em_pe")
        angulos = perna("e", (0, quadril, 0, joelho, 0, tornozelo))
        angulos |= perna("d", (0, quadril, 0, joelho, 0, tornozelo))
        por_junta(modelo, dados, angulos)
        assentar(modelo, dados, inclina=-(quadril + joelho + tornozelo))
        x_tornozelo = dados.xanchor[modelo.joint("tornozelo_frente_e").id][0]
        return centro_de_massa(modelo, dados)[0] - x_tornozelo

    # mais quadril para a frente (ângulo mais negativo) leva o tronco para a frente
    baixo, alto = -140.0, 30.0
    for _ in range(40):
        meio = (baixo + alto) / 2
        baixo, alto = (baixo, meio) if colocar(meio) < ALVO_CM else (meio, alto)
    quadril = (baixo + alto) / 2
    colocar(quadril)
    tronco = -(quadril + joelho + tornozelo)       # positivo = inclinado para a frente
    torques = {
        "joelho": abs(momento_da_gravidade(modelo, dados, "joelho_e",
                                           todos_menos(modelo, "canela_e", "canela_d"))) / 2,
        "quadril": abs(momento_da_gravidade(modelo, dados, "quadril_frente_e",
                                            todos_menos(modelo, "suporte_giro_e", "suporte_giro_d"))) / 2,
    }
    altura = float(dados.xanchor[modelo.joint("quadril_frente_e").id][2])
    return quadril, tornozelo, tronco, torques, limite, altura, mobilidade(modelo, dados)


def movimento_de_agachar(fundo, rigidez=RIGIDEZ_DE_TESTE):
    """Simula descer até o joelho chegar a `fundo` graus, ficar 2 s e subir,
    com as juntas seguindo as poses paradas de `agachamento` e sem controle de
    equilíbrio. Devolve se caiu, o maior torque de cada junta da perna, o
    maior erro de posição do joelho e por onde andou o centro de massa."""
    modelo, dados = carregar(rigidez)
    joelhos = np.arange(30.0, fundo + 0.1, 5.0)
    tabela_de_poses = np.array([agachamento(j, modelo, dados)[:2] for j in joelhos])

    def alvo(joelho):
        quadril = float(np.interp(joelho, joelhos, tabela_de_poses[:, 0]))
        tornozelo = float(np.interp(joelho, joelhos, tabela_de_poses[:, 1]))
        return quadril, joelho, tornozelo

    def joelho_em(t):                      # 1 s parado, 3 s descendo, 2 s no fundo, 3 s subindo, 1 s
        if t < 1:
            return 30.0
        if t < 4:
            return 30.0 + (fundo - 30.0) * (1 - math.cos(math.pi * (t - 1) / 3)) / 2
        if t < 6:
            return fundo
        if t < 9:
            return fundo - (fundo - 30.0) * (1 - math.cos(math.pi * (t - 6) / 3)) / 2
        return 30.0

    agachamento(30.0, modelo, dados)       # deixa o robô na pose do começo
    mujoco.mj_forward(modelo, dados)
    maior = {nome: 0.0 for nome in ("quadril_frente", "joelho", "tornozelo_frente")}
    erro, caiu, cm_min, cm_max = 0.0, None, 1.0, -1.0
    tornozelo_id = modelo.joint("tornozelo_frente_e").id
    while dados.time < 10.0:
        quadril, joelho, tornozelo = alvo(joelho_em(dados.time))
        for lado in "ed":
            dados.ctrl[modelo.actuator(f"quadril_frente_{lado}").id] = math.radians(quadril)
            dados.ctrl[modelo.actuator(f"joelho_{lado}").id] = math.radians(joelho)
            dados.ctrl[modelo.actuator(f"tornozelo_frente_{lado}").id] = math.radians(tornozelo)
        mujoco.mj_step(modelo, dados)
        if dados.xpos[modelo.body("tronco").id][2] < 0.12 or dados.site("imu").xmat[8] < 0.5:
            caiu = dados.time
            break
        for nome in maior:
            maior[nome] = max(maior[nome], abs(dados.actuator_force[modelo.actuator(f"{nome}_e").id]))
        real = math.degrees(dados.qpos[modelo.joint("joelho_e").qposadr[0]])
        erro = max(erro, abs(real - joelho))
        cm = centro_de_massa(modelo, dados)[0] - dados.xanchor[tornozelo_id][0]
        cm_min, cm_max = min(cm_min, cm), max(cm_max, cm)
    return caiu, maior, erro, cm_min * 1000, cm_max * 1000


def vezes(valor, casas=1):
    return "não consegue" if valor is None else f"{valor:.{casas}f} rad/s"


def agachar():
    poses = []
    for joelho in (30, 60, 75, 90, 105, 120):
        quadril, tornozelo, tronco, t, limite, altura, (girar, de_lado) = agachamento(joelho)
        poses.append((f"{joelho}°",
                      f"{-quadril:.0f}°" + ("" if quadril >= limite else " (passa do limite)"),
                      f"{-tornozelo:.0f}°", f"{tronco:.0f}°", f"{altura * 1000:.0f} mm",
                      f"{t['joelho']:.1f} N·m", f"{t['quadril']:.1f} N·m",
                      f"{abs(math.cos(math.radians(quadril))) * 100:.0f}%",
                      vezes(girar), vezes(de_lado, 2)))
    # sentado: o peso fica no assento, o tronco fica reto e o pé plano
    sentado = []
    for quadril in (60, 75, 85, 90):
        modelo, dados = carregar()
        pose(modelo, dados, "em_pe")
        angulos = perna("e", (0, -quadril, 0, 90, 0, 0)) | perna("d", (0, -quadril, 0, 90, 0, 0))
        por_junta(modelo, dados, angulos)
        assentar(modelo, dados, inclina=quadril - 90)
        girar, de_lado = mobilidade(modelo, dados)
        sentado.append((f"{quadril}°", f"{abs(math.cos(math.radians(quadril))) * 100:.0f}%",
                        vezes(girar), vezes(de_lado, 2)))
    movimentos = []
    for fundo in (60, 90, 120):
        caiu, maior, erro, cm_min, cm_max = movimento_de_agachar(fundo)
        movimentos.append((f"{fundo}°", f"cai em {caiu:.1f} s" if caiu else "desce e sobe sem cair",
                           f"{maior['joelho']:.1f} N·m", f"{maior['quadril_frente']:.1f} N·m",
                           f"{maior['tornozelo_frente']:.1f} N·m", f"{erro:.1f}°",
                           f"{cm_min:+.0f} a {cm_max:+.0f} mm"))
    return poses, sentado, movimentos


# ----------------------------------------------------- 3. atuador de giro do quadril
def esforco_no_giro(modelo, dados, apoio):
    """O que passa pelo atuador de giro do quadril esquerdo com o peso todo
    do robô apoiado no ponto dado do chão (m): flexão (N·m), força ao longo
    do eixo (N) e torque em volta do eixo (N·m). É o equilíbrio do que fica
    abaixo da junta: a reação do chão menos o peso da coxa, da canela e do pé."""
    j = modelo.joint("quadril_giro_e").id
    ponto, eixo = dados.xanchor[j], dados.xaxis[j]
    forca = -MASSA * PESO
    momento = np.cross(np.asarray(apoio) - ponto, forca)
    for i in corpos_abaixo(modelo, "coxa_e"):
        momento += np.cross(dados.xipos[i] - ponto, modelo.body_mass[i] * PESO)
        forca = forca + modelo.body_mass[i] * PESO
    ao_longo = float(momento @ eixo)
    return (float(np.linalg.norm(momento - ao_longo * eixo)), abs(float(forca @ eixo)),
            abs(ao_longo))


def atuador_de_giro():
    linhas = []

    def linha(rotulo, modelo, dados, apoio):
        flexao, axial, torque = esforco_no_giro(modelo, dados, apoio)
        linhas.append((rotulo, f"{flexao:.1f} N·m", f"{dim.FATOR_DINAMICO * flexao:.1f} N·m",
                       f"{axial:.0f} N", f"{dim.FATOR_DINAMICO * axial:.0f} N", f"{torque:.1f} N·m"))

    # o caso da conta de resistência: perna na vertical, joelho a 30°, apoio no meio do pé
    modelo, dados = carregar()
    pose(modelo, dados, "partida")
    cm = centro_de_massa(modelo, dados)
    meio = dados.site("sola_e").xpos
    linha("Perna na vertical, joelhos a 30°, apoio no meio do pé", modelo, dados, (cm[0], meio[1], 0))
    # equilibrado de verdade em uma perna
    modelo, dados, graus, _, _ = apoio_em_uma_perna()
    cm = centro_de_massa(modelo, dados)
    linha(f"Equilibrado em uma perna, pernas inclinadas {graus:.1f}°", modelo, dados, (cm[0], cm[1], 0))
    linha("O mesmo, apoio na borda de dentro do pé", modelo, dados, (cm[0], BORDA_DE_DENTRO, 0))
    linha("O mesmo, apoio na borda de fora do pé", modelo, dados, (cm[0], BORDA_DE_FORA, 0))
    linha("O mesmo, apoio na ponta do pé", modelo, dados,
          (dados.geom_xpos[modelo.geom("colisao_pe_e").id][0] + modelo.geom("colisao_pe_e").size[0],
           cm[1], 0))
    return linhas


# -------------------------------------------------------------------- relatório
def main():
    omega, geometria, empurroes, balanco = equilibrio_de_lado()
    poses, sentado, movimentos = agachar()
    giro_quadril = atuador_de_giro()

    partes = [
        "# Perguntas do projeto respondidas com o simulador",
        "",
        "Gerado por `sim/perguntas_do_projeto.py`. Não edite à mão.",
        "",
        f"Modelo de {MASSA:.2f} kg, centro de massa a {ALTURA_CM * 1000:.0f} mm do chão em pé. "
        f"MuJoCo {mujoco.__version__}, {date.today().isoformat()}.",
        "",
        "As contas são paradas, de peso e geometria. Os empurrões são com o robô em pé na pose de "
        f"partida, preso pela rigidez de teste ({RIGIDEZ_DE_TESTE}x a de partida) e sem controle de "
        "equilíbrio. Nada aqui vem de o robô andar.",
        "",
        "## 1. Equilíbrio de lado",
        "",
        "Medidas com os sapatos. O limite sem dar passo é a velocidade de lado da qual um corpo "
        "rígido desta altura ainda volta, se o apoio for até a borda do pé.",
        "",
        tabela(("Distância entre as pernas", "Largura da base", "Vão entre os sapatos",
                "Inclinação de lado até tombar", "Limite sem dar passo"), geometria),
        "",
        "Empurrão que o robô aguenta sem cair, dado como uma velocidade aplicada de repente ao "
        "corpo todo, e o apoio em uma perna: quanto as pernas inclinam para o peso ficar sobre o "
        "meio de um pé, o menor vão entre as caixas de colisão das duas pernas nessa pose, com o "
        "outro pé fora do chão, e o torque no quadril de lado, com a pelve nivelada.",
        "",
        tabela(("Distância entre as pernas", "Empurrão de lado", "Empurrão para a frente",
                "Empurrão para trás", "Inclinação das pernas", "Menor vão entre as pernas",
                "Quadril de lado"), empurroes),
        "",
        "Balanço do centro de massa de um lado para o outro ao andar, pelo modelo do pêndulo "
        "invertido, com cada pé pisando onde ele fica em pé:",
        "",
        tabela(("Ritmo", "Tempo de cada passo", "Balanço de lado"), balanco),
        "",
        "## 2. Agachar, sentar e o limite do quadril",
        "",
        "Poses paradas nas duas pernas, com os pés planos e o centro de massa "
        f"{ALVO_CM * 1000:.0f} mm à frente do tornozelo. O tornozelo dobra na proporção do joelho. "
        "O robô não tem junta na cintura: para o peso ficar sobre os pés, o tronco inclina "
        "dobrando o quadril. Torques por perna.",
        "",
        "As três últimas colunas medem o limite do quadril. O giro que sobra é quanto do giro "
        "da coxa ainda vira o pé. As outras duas são a velocidade da junta mais exigida para "
        "girar o pé a 1 rad/s em volta da vertical e para deslocar a pelve de lado a 0,1 m/s, "
        "com o pé plantado.",
        "",
        tabela(("Joelho", "Quadril para a frente", "Tornozelo para cima", "Tronco para a frente",
                "Altura do quadril", "Torque no joelho", "Torque no quadril", "Giro que sobra",
                "Para girar o pé", "Para ir de lado"), poses),
        "",
        "O movimento simulado: 3 s descendo, 2 s parado no fundo e 3 s subindo, passando pelas "
        f"poses da tabela acima, com a rigidez de teste ({RIGIDEZ_DE_TESTE}x a de partida) e sem "
        "controle de equilíbrio. Torques de pico por perna. O pé vai de 54 mm atrás a 114 mm à "
        "frente do tornozelo.",
        "",
        tabela(("Joelho no fundo", "Resultado", "Joelho", "Quadril", "Tornozelo",
                "Maior erro do joelho", "Centro de massa, à frente do tornozelo"), movimentos),
        "",
        "Sentado, com o peso no assento, o tronco reto, os joelhos a 90° e os pés planos no chão. "
        "A coxa a 90° é a coxa na horizontal.",
        "",
        tabela(("Coxa para a frente", "Giro que sobra", "Para girar o pé", "Para ir de lado"),
               sentado),
        "",
        "## 3. Esforço de lado no atuador de giro do quadril",
        "",
        "O peso todo do robô sobre um pé, parado. A flexão é o momento que entorta o eixo de "
        "saída do atuador de giro, que fica dentro da coxa. As colunas \"no passo\" multiplicam "
        f"pelo fator {dim.FATOR_DINAMICO:.0f} que a especificação usa para o impacto do passo.",
        "",
        tabela(("Caso", "Flexão, parado", "Flexão, no passo", "Força ao longo do eixo, parado",
                "Força ao longo do eixo, no passo", "Torque em volta do eixo"), giro_quadril),
        "",
    ]
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / "perguntas.md").write_text("\n".join(partes), encoding="utf-8")
    print("\n".join(partes))
    print(f"\nRelatório em {(SAIDA / 'perguntas.md').relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
