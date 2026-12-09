"""Gera o modelo do robô para o MuJoCo a partir do CAD.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\exportar_mujoco.py

Leva alguns minutos: monta o esqueleto, para as massas, e a prévia da
carenagem, para o desenho e as caixas de colisão.

Saídas, em sim/modelo (geradas; não edite à mão):
    humanoide.xml         o robô: 21 corpos e 20 juntas com motor
    cena.xml              o robô sobre um piso, para abrir no visualizador
    malhas/*.stl          o desenho de cada corpo, uma malha por cor
    juntas.json           nome, ordem, limites e atuador de cada junta; é a
                          lista que o treino e o programa em C# leem
    referencia_cad.json   o que o CAD calcula (massa, centro de massa, eixos e
                          a posição das solas nas poses de teste), para
                          sim/conferir_modelo.py comparar com o simulador

Como o modelo é montado (docs/05-simulador-e-treino.md, seção 3):
  - As peças que não se mexem uma em relação à outra viram um corpo só. O
    corpo de cada peça sai do membro e do elo dela (esqueleto.Peca).
  - A origem de cada corpo fica no eixo da junta que o liga ao corpo anterior,
    com os eixos X, Y e Z do robô. Medidas em metros e radianos.
  - Massa, centro de massa e inércia saem dos sólidos, com a massa de cada
    peça espalhada por igual dentro dela.
  - Punhos, mãos e pescoço ficam travados: o peso entra, a junta não.
  - O tornozelo de lado é uma junta simples no pino. A manivela e a biela
    entram como peso da canela.
"""
import json
import math
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from build123d import CenterOf, Compound, Pos, export_stl  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402

from humanoide import carenagem, esqueleto  # noqa: E402
from humanoide import parametros as P  # noqa: E402
from humanoide.perfil import z_giro_braco  # noqa: E402
from humanoide.render import CORES  # noqa: E402

SAIDA = P.RAIZ / "sim" / "modelo"
MALHAS = SAIDA / "malhas"

# Origem do tronco: no meio da pelve, na altura dos eixos que abrem as pernas.
# A central inercial ainda não tem lugar no CAD; o modelo a põe neste ponto.
ORIGEM_TRONCO = (0.0, 0.0, P.Z_QUADRIL_LADO)

# ----------------------------------------------------------------- atuadores
# Torque: manuais do fabricante (spec/dimensionamento.py). Velocidade: sem
# carga a 36 V, seção 5.1 da especificação (360 e 235 rpm).
# Rigidez e amortecimento: ponto de partida, a ajustar no simulador e na
# bancada. Inércia do rotor e atrito: PROVISÓRIOS, copiados do modelo do
# Berkeley Humanoid no MuJoCo Playground, até a bancada medir os nossos.
ATUADORES = {
    "rs06": {
        "modelo": "RobStride 06",
        "torque_continuo": P.dim.CAPACIDADE["G"][0],
        "torque_max": P.dim.CAPACIDADE["G"][1],
        "velocidade_max": round(360 * 2 * math.pi / 60, 2),
        "rigidez": 40.0,
        "amortecimento": 1.5,
        "inercia_rotor": 0.0076,
        "atrito": 0.3,
    },
    "rs00": {
        "modelo": "RobStride 00",
        "torque_continuo": P.dim.CAPACIDADE["P"][0],
        "torque_max": P.dim.CAPACIDADE["P"][1],
        "velocidade_max": round(235 * 2 * math.pi / 60, 2),
        "rigidez": 20.0,
        "amortecimento": 1.0,
        "inercia_rotor": 0.0056,
        "atrito": 0.3,
    },
}
PROVISORIOS = ("rigidez", "amortecimento", "inercia_rotor", "atrito")

# ------------------------------------------------------------------- membros
# Na ordem de esqueleto.JUNTAS_PERNA e JUNTAS_BRACO. O corpo N de um membro é
# o que fica depois da junta N. `partida` é a pose que a rede pede quando
# devolve zero (graus); nos braços é a de repouso.
MEMBROS = {
    "perna": {
        "juntas": esqueleto.JUNTAS_PERNA,
        "limites": esqueleto.LIMITES_PERNA,
        "nomes": ("quadril_lado", "quadril_frente", "quadril_giro", "joelho",
                  "tornozelo_lado", "tornozelo_frente"),
        "corpos": ("elo_quadril", "suporte_giro", "coxa", "canela", "berco_tornozelo", "pe"),
        "atuadores": ("rs06", "rs06", "rs00", "rs06", "rs00", "rs00"),
        "partida": (0, -15, 0, 30, 0, -15),
        "z_giro": P.Z_GIRO_COXA,
        "rede": True,
        "colisao": True,
    },
    "braco": {
        "juntas": esqueleto.JUNTAS_BRACO,
        "limites": esqueleto.LIMITES_BRACO,
        "nomes": ("ombro_frente", "ombro_lado", "braco_giro", "cotovelo"),
        "corpos": ("suporte_ombro", "braco", "garfo_cotovelo", "antebraco"),
        "atuadores": ("rs00", "rs00", "rs00", "rs00"),
        "partida": esqueleto.REPOUSO_BRACO,
        "z_giro": float(z_giro_braco()),
        "rede": False,
        "colisao": False,
    },
}
ORDEM = (("perna", "e"), ("perna", "d"), ("braco", "e"), ("braco", "d"))
LADO = {"e": 1, "d": -1}
ROTULO_LADO = {"e": "esquerdo", "d": "direito"}

# ------------------------------------------------------------------- colisão
# Bits de contato. O piso (cena.xml) tem contype 1. Cada caixa de uma perna
# só encosta nas caixas da outra perna; as dos pés encostam também no piso.
BIT_PISO, BIT_ESQ, BIT_DIR = 1, 2, 4
ATRITO_SOLA = P.dim.ATRITO_SOLA

# ------------------------------------------------------------------- malhas
TOLERANCIA = 0.3          # mm; as malhas servem só para desenhar
TOLERANCIA_ANGULO = 0.5   # rad
PASSO = 0.005             # s; quatro passos por decisão da rede, a 50 Hz


def n(valor):
    """Número para o XML, sem zeros nem ruído no fim."""
    texto = f"{valor:.6f}".rstrip("0").rstrip(".")
    return "0" if texto in ("-0", "") else texto


def nn(valores):
    return " ".join(n(v) for v in valores)


def metros(ponto_mm):
    return np.asarray(ponto_mm, dtype=float) / 1000.0


# --------------------------------------------------------------- geometria
def ancora(membro, indice, lado):
    """Ponto e direção do eixo da junta `indice` do membro, do lado dado (mm).
    Nas juntas de eixo vertical o CAD dá um ponto qualquer da linha; a origem
    do corpo fica na face de fixação do atuador de giro."""
    _, (x, y, z), (dx, dy, dz) = membro["juntas"][indice]
    if (dx, dy) == (0, 0):
        z = membro["z_giro"]
    s = LADO[lado]
    return np.array([x, s * y, z], dtype=float), np.array([s * dx, dy, s * dz], dtype=float)


def corpo_da_peca(q):
    """Nome do corpo do simulador em que a peça fica."""
    if q.grupo == "tronco" or q.elo == 0:
        return "tronco"
    nome, lado = q.grupo.split("_")
    return f"{MEMBROS[nome]['corpos'][q.elo - 1]}_{lado}"


def origem_do_corpo(corpo):
    if corpo == "tronco":
        return np.array(ORIGEM_TRONCO)
    base, lado = corpo.rsplit("_", 1)
    for membro in MEMBROS.values():
        if base in membro["corpos"]:
            return ancora(membro, membro["corpos"].index(base), lado)[0]
    raise KeyError(corpo)


def propriedades(forma):
    """Volume (mm³), centro (mm) e inércia em volta do centro, com densidade 1
    (mm⁵), nos eixos do robô."""
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(forma.wrapped, p)
    c, m = p.CentreOfMass(), p.MatrixOfInertia()
    inercia = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    return p.Mass(), np.array([c.X(), c.Y(), c.Z()]), inercia


def massa_do_corpo(pecas):
    """Massa (kg), centro de massa (mm) e inércia em volta dele (kg·m²)."""
    itens = [(q.massa,) + propriedades(q.forma) for q in pecas if q.massa > 0]
    if not itens:
        raise ValueError("corpo sem nenhuma peça com massa")
    massa = sum(m for m, _, _, _ in itens)
    cm = sum(m * c for m, _, c, _ in itens) / massa
    inercia = np.zeros((3, 3))
    for m, volume, c, unitaria in itens:
        d = c - cm
        inercia += unitaria * (m / volume) + m * (d @ d * np.eye(3) - np.outer(d, d))
    return massa, cm, inercia * 1e-6


def caixa_das_pecas(pecas):
    caixas = [q.forma.bounding_box() for q in pecas]
    menor = np.array([min(b.min.X for b in caixas), min(b.min.Y for b in caixas),
                      min(b.min.Z for b in caixas)])
    maior = np.array([max(b.max.X for b in caixas), max(b.max.Y for b in caixas),
                      max(b.max.Z for b in caixas)])
    return menor, maior


def base_e_lado(corpo):
    if corpo == "tronco":
        return "tronco", None
    return tuple(corpo.rsplit("_", 1))


# ------------------------------------------------------------------ malhas
def exportar_malhas(desenho):
    """Uma malha por corpo e por cor, com a origem na origem do corpo. O lado
    direito usa as malhas do esquerdo, espelhadas. Devolve, por corpo, a lista
    de (nome da malha, arquivo, cor, espelhada)."""
    MALHAS.mkdir(parents=True, exist_ok=True)
    for velho in MALHAS.glob("*.stl"):
        velho.unlink()
    grupos = {}
    for q in desenho:
        if "(plugue)" in q.nome:      # espaço reservado para o plugue, não é peça
            continue
        grupos.setdefault((corpo_da_peca(q), q.cor), []).append(q)
    por_corpo = {}
    for (corpo, cor), pecas in sorted(grupos.items()):
        base, lado = base_e_lado(corpo)
        arquivo = f"{base}_{cor}.stl"
        if lado != "d":
            origem = origem_do_corpo(corpo)
            formas = [Pos(*(-origem)) * q.forma for q in pecas]
            export_stl(Compound(children=formas), str(MALHAS / arquivo),
                       tolerance=TOLERANCIA, angular_tolerance=TOLERANCIA_ANGULO)
        por_corpo.setdefault(corpo, []).append((f"{corpo}_{cor}", arquivo, cor, lado == "d"))
    return por_corpo


def cor_rgba(cor):
    h = CORES[cor].lstrip("#")
    return nn([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1])


# ------------------------------------------------------------ referência do CAD
def centro(forma):
    c = forma.center(CenterOf.MASS)
    return [round(c.X, 4), round(c.Y, 4), round(c.Z, 4)]


def referencia_do_cad(pecas):
    """O que o CAD calcula com as próprias funções, sem passar pelas contas
    deste arquivo. Medidas em mm e kg, ângulos em graus."""
    cm_zero, total = esqueleto.centro_de_massa(pecas)
    cm_em_pe, _ = esqueleto.centro_de_massa(esqueleto.posar(pecas))
    solas = [q for q in pecas if q.nome.startswith("Sola")]
    poses = []
    for nome, esq, dir_ in esqueleto.POSES:
        posadas = {q.grupo: centro(q.forma) for q in esqueleto.posar(solas, esq, dir_)}
        poses.append({"nome": nome, "esq": list(esq), "dir": list(dir_ or esqueleto.PARADA),
                      "sola_e": posadas["perna_e"], "sola_d": posadas["perna_d"]})
    eixos = []
    for nome, lado in ORDEM:
        s = LADO[lado]
        for rotulo, (x, y, z), (dx, dy, dz) in MEMBROS[nome]["juntas"]:
            eixos.append({"junta": rotulo, "lado": lado, "ponto": [x, s * y, z],
                          "direcao": [s * dx, dy, s * dz]})
    return {
        "gerado_em": date.today().isoformat(),
        "massa_total": round(total, 6),
        "centro_de_massa_juntas_em_zero": [round(v, 4) for v in (cm_zero.X, cm_zero.Y, cm_zero.Z)],
        "centro_de_massa_em_pe": [round(v, 4) for v in (cm_em_pe.X, cm_em_pe.Y, cm_em_pe.Z)],
        "repouso_braco": list(esqueleto.REPOUSO_BRACO),
        "eixos": eixos,
        "poses": poses,
    }


# -------------------------------------------------------------------- juntas
def lista_de_juntas():
    juntas = []
    for nome, lado in ORDEM:
        membro = MEMBROS[nome]
        for i, base in enumerate(membro["nomes"]):
            classe = membro["atuadores"][i]
            a = ATUADORES[classe]
            ponto, eixo = ancora(membro, i, lado)
            minimo, maximo = membro["limites"][i]
            juntas.append({
                "nome": f"{base}_{lado}",
                "rotulo": f"{membro['juntas'][i][0]}, {ROTULO_LADO[lado]}",
                "membro": nome,
                "lado": lado,
                "corpo": f"{membro['corpos'][i]}_{lado}",
                "atuador": classe,
                "eixo": [int(v) for v in eixo],
                "ponto_mm": [round(float(v), 3) for v in ponto],
                "limite_min": round(math.radians(minimo), 6),
                "limite_max": round(math.radians(maximo), 6),
                "limite_min_graus": minimo,
                "limite_max_graus": maximo,
                "pose_partida": round(math.radians(membro["partida"][i]), 6),
                "pose_partida_graus": membro["partida"][i],
                "comandada_pela_rede": membro["rede"],
                "escala_da_acao": round(0.25 * a["torque_max"] / a["rigidez"], 4),
                "rigidez": a["rigidez"],
                "amortecimento": a["amortecimento"],
                "torque_max": a["torque_max"],
                "velocidade_max": a["velocidade_max"],
            })
    return juntas


def altura_na_partida():
    """Quanto o tronco desce e anda para trás na pose de partida, com as solas
    no chão e no mesmo lugar (mm). Vale para uma pose só de quadril da frente,
    joelho e tornozelo da frente, com o pé plano."""
    lado, frente, giro, joelho, t_lado, t_frente = MEMBROS["perna"]["partida"]
    if (lado, giro, t_lado) != (0, 0, 0) or frente + joelho + t_frente != 0:
        raise ValueError("pose de partida fora do caso que esta conta cobre")
    coxa, canela = P.Z_QUADRIL - P.Z_JOELHO, P.Z_JOELHO - P.Z_TORNOZELO
    a, b = math.radians(frente), math.radians(frente + joelho)
    # ângulo positivo leva o membro para trás (eixo +Y)
    x_tornozelo = -coxa * math.sin(a) - canela * math.sin(b)
    desce = coxa * (1 - math.cos(a)) + canela * (1 - math.cos(b))
    return -x_tornozelo, desce


# ----------------------------------------------------------------------- XML
def escrever_xml(raiz, arquivo):
    ET.indent(raiz, space="  ")
    texto = ET.tostring(raiz, encoding="unicode")
    aviso = ("<!-- Gerado por cad/exportar_mujoco.py a partir do CAD. Não edite à mão: "
             "mude o CAD e gere de novo. -->\n")
    arquivo.write_text(aviso + texto + "\n", encoding="utf-8")


def montar_xml(corpos, malhas, caixas, pontos, juntas):
    raiz = ET.Element("mujoco", model="humanoide")
    ET.SubElement(raiz, "compiler", angle="radian", meshdir="malhas", autolimits="true")
    ET.SubElement(raiz, "option", timestep=n(PASSO), integrator="implicitfast")

    padroes = ET.SubElement(raiz, "default")
    classe = ET.SubElement(padroes, "default", {"class": "humanoide"})
    ET.SubElement(classe, "joint", type="hinge", damping="0")
    ET.SubElement(classe, "geom", contype="0", conaffinity="0")
    ET.SubElement(classe, "site", size="0.006", rgba="0.9 0.2 0.2 1", group="4")
    for nome, a in ATUADORES.items():
        c = ET.SubElement(classe, "default", {"class": nome})
        ET.SubElement(c, "joint", armature=n(a["inercia_rotor"]), frictionloss=n(a["atrito"]))
        ET.SubElement(c, "position", kp=n(a["rigidez"]), kv=n(a["amortecimento"]),
                      forcerange=nn((-a["torque_max"], a["torque_max"])))
    c = ET.SubElement(classe, "default", {"class": "visual"})
    ET.SubElement(c, "geom", type="mesh", group="2", mass="0")
    c = ET.SubElement(classe, "default", {"class": "colisao"})
    ET.SubElement(c, "geom", type="box", group="3", mass="0", rgba="0.9 0.3 0.2 0.3",
                  friction=n(ATRITO_SOLA), condim="3")

    recursos = ET.SubElement(raiz, "asset")
    for corpo in sorted(malhas):
        for nome, arquivo, _, espelhada in malhas[corpo]:
            escala = (0.001, -0.001, 0.001) if espelhada else (0.001, 0.001, 0.001)
            ET.SubElement(recursos, "mesh", name=nome, file=arquivo, scale=nn(escala))

    def corpo_xml(pai, corpo, origem_pai):
        massa, cm, inercia = corpos[corpo]
        origem = origem_do_corpo(corpo)
        atributos = {"name": corpo, "pos": nn(metros(origem - origem_pai))}
        if corpo == "tronco":
            atributos["childclass"] = "humanoide"
        b = ET.SubElement(pai, "body", atributos)
        if corpo == "tronco":
            ET.SubElement(b, "freejoint", name="flutuante")
        else:
            j = next(j for j in juntas if j["corpo"] == corpo)
            ET.SubElement(b, "joint", {"name": j["nome"], "class": j["atuador"],
                                       "axis": nn(j["eixo"]),
                                       "range": nn((j["limite_min"], j["limite_max"]))})
        ET.SubElement(b, "inertial", pos=nn(metros(cm - origem)), mass=n(massa),
                      fullinertia=nn((inercia[0, 0], inercia[1, 1], inercia[2, 2],
                                      inercia[0, 1], inercia[0, 2], inercia[1, 2])))
        for nome, _, cor, _ in malhas.get(corpo, []):
            ET.SubElement(b, "geom", {"class": "visual", "mesh": nome, "rgba": cor_rgba(cor)})
        if corpo in caixas:
            menor, maior = caixas[corpo]
            lado = corpo.rsplit("_", 1)[1]
            proprio, outro = (BIT_ESQ, BIT_DIR) if lado == "e" else (BIT_DIR, BIT_ESQ)
            encosta = outro | (BIT_PISO if corpo.startswith("pe_") else 0)
            ET.SubElement(b, "geom", {"class": "colisao", "name": f"colisao_{corpo}",
                                      "pos": nn(metros((menor + maior) / 2 - origem)),
                                      "size": nn(metros((maior - menor) / 2)),
                                      "contype": str(proprio), "conaffinity": str(encosta)})
        for nome, ponto in pontos.get(corpo, []):
            ET.SubElement(b, "site", name=nome, pos=nn(metros(np.asarray(ponto) - origem)))
        return b, origem

    mundo = ET.SubElement(raiz, "worldbody")
    tronco, origem_tronco = corpo_xml(mundo, "tronco", np.zeros(3))
    for nome, lado in ORDEM:
        pai, origem_pai = tronco, origem_tronco
        for base in MEMBROS[nome]["corpos"]:
            pai, origem_pai = corpo_xml(pai, f"{base}_{lado}", origem_pai)

    atuadores = ET.SubElement(raiz, "actuator")
    for j in juntas:
        ET.SubElement(atuadores, "position", {"name": j["nome"], "joint": j["nome"],
                                              "class": j["atuador"],
                                              "ctrlrange": nn((j["limite_min"], j["limite_max"]))})

    sensores = ET.SubElement(raiz, "sensor")
    ET.SubElement(sensores, "gyro", name="imu_ang_vel", site="imu")
    ET.SubElement(sensores, "velocimeter", name="imu_lin_vel", site="imu")
    ET.SubElement(sensores, "accelerometer", name="imu_acel", site="imu")
    ET.SubElement(sensores, "framequat", name="imu_quat", objtype="site", objname="imu")
    ET.SubElement(sensores, "framezaxis", name="imu_cima", objtype="site", objname="imu")

    # poses prontas: juntas em zero, em pé (braços em repouso) e de partida
    z0 = ORIGEM_TRONCO[2] / 1000.0
    recua, desce = altura_na_partida()
    zero = [0.0] * len(juntas)
    em_pe = [j["pose_partida"] if j["membro"] == "braco" else 0.0 for j in juntas]
    partida = [j["pose_partida"] for j in juntas]
    poses = ET.SubElement(raiz, "keyframe")
    for nome, base, alvo in (("zero", (0, 0, z0), zero), ("em_pe", (0, 0, z0), em_pe),
                             ("partida", (recua / 1000.0, 0, z0 - desce / 1000.0), partida)):
        ET.SubElement(poses, "key", name=nome, qpos=nn(list(base) + [1, 0, 0, 0] + alvo),
                      ctrl=nn(alvo))
    return raiz


def montar_cena():
    raiz = ET.Element("mujoco", model="humanoide no piso")
    ET.SubElement(raiz, "include", file="humanoide.xml")
    ET.SubElement(raiz, "statistic", center="0 0 0.45", extent="1.2")
    visual = ET.SubElement(raiz, "visual")
    ET.SubElement(visual, "headlight", diffuse="0.6 0.6 0.6", ambient="0.35 0.35 0.35",
                  specular="0 0 0")
    ET.SubElement(visual, "global", azimuth="140", elevation="-15")
    recursos = ET.SubElement(raiz, "asset")
    ET.SubElement(recursos, "texture", type="skybox", builtin="gradient", rgb1="0.95 0.96 0.98",
                  rgb2="0.78 0.82 0.88", width="256", height="1536")
    ET.SubElement(recursos, "texture", type="2d", name="piso", builtin="checker",
                  rgb1="0.82 0.84 0.87", rgb2="0.74 0.76 0.80", width="300", height="300")
    ET.SubElement(recursos, "material", name="piso", texture="piso", texrepeat="5 5",
                  reflectance="0.05")
    mundo = ET.SubElement(raiz, "worldbody")
    ET.SubElement(mundo, "light", pos="0 0 3", dir="0 0 -1", directional="true")
    ET.SubElement(mundo, "geom", name="piso", type="plane", size="0 0 0.05", material="piso",
                  contype=str(BIT_PISO), conaffinity="0", friction=n(ATRITO_SOLA), condim="3")
    return raiz


# ---------------------------------------------------------------------- main
def main():
    t0 = time.time()
    print("Montando o esqueleto (massas)...")
    pecas = esqueleto.montar()
    print(f"  {len(pecas)} peças, {time.time() - t0:.0f} s")
    print("Montando a prévia da carenagem (desenho e colisão)...")
    desenho = carenagem.montar_previa()
    print(f"  {len(desenho)} peças, {time.time() - t0:.0f} s")

    # massa de cada corpo
    por_corpo = {}
    for q in pecas:
        por_corpo.setdefault(corpo_da_peca(q), []).append(q)
    corpos = {corpo: massa_do_corpo(lista) for corpo, lista in por_corpo.items()}

    # caixas de colisão das pernas: a caixa de tudo o que o corpo tem, com a
    # carenagem e o sapato
    visiveis = {}
    for q in desenho:
        if "(plugue)" not in q.nome:
            visiveis.setdefault(corpo_da_peca(q), []).append(q)
    caixas = {}
    for nome, lado in ORDEM:
        if MEMBROS[nome]["colisao"]:
            for base in MEMBROS[nome]["corpos"]:
                caixas[f"{base}_{lado}"] = caixa_das_pecas(visiveis[f"{base}_{lado}"])

    # pontos de referência: central inercial, centro de cada sola e cada palma
    pontos = {"tronco": [("imu", ORIGEM_TRONCO)]}
    for q in pecas:
        for prefixo, nome in (("Sola", "sola"), ("Palma", "mao")):
            if q.nome.startswith(prefixo + " ("):
                lado = q.grupo[-1]
                pontos.setdefault(corpo_da_peca(q), []).append((f"{nome}_{lado}", centro(q.forma)))

    print("Exportando as malhas...")
    malhas = exportar_malhas(desenho)
    print(f"  {len(list(MALHAS.glob('*.stl')))} arquivos, {time.time() - t0:.0f} s")

    juntas = lista_de_juntas()
    SAIDA.mkdir(parents=True, exist_ok=True)
    escrever_xml(montar_xml(corpos, malhas, caixas, pontos, juntas), SAIDA / "humanoide.xml")
    escrever_xml(montar_cena(), SAIDA / "cena.xml")

    recua, desce = altura_na_partida()
    (SAIDA / "juntas.json").write_text(json.dumps({
        "aviso": "Gerado por cad/exportar_mujoco.py. Não edite à mão.",
        "gerado_em": date.today().isoformat(),
        "unidades": "radianos, N·m, N·m/rad, N·m·s/rad e rad/s, salvo onde o nome diz graus ou mm",
        "ritmo_da_rede_hz": 50,
        "passo_do_simulador_s": PASSO,
        "origem_do_tronco_mm": list(ORIGEM_TRONCO),
        "altura_do_tronco_na_partida_mm": round(ORIGEM_TRONCO[2] - desce, 3),
        "atuadores": ATUADORES,
        "valores_provisorios": list(PROVISORIOS),
        "juntas": juntas,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("Calculando a referência do CAD (poses de teste)...")
    (SAIDA / "referencia_cad.json").write_text(
        json.dumps(referencia_do_cad(pecas), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")

    total = sum(m for m, _, _ in corpos.values())
    print(f"\n{len(corpos)} corpos, {len(juntas)} juntas, {total:.3f} kg. "
          f"Arquivos em {SAIDA.relative_to(P.RAIZ)}. {time.time() - t0:.0f} s.")


if __name__ == "__main__":
    main()
