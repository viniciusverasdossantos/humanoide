"""O robô, para o mjlab: o modelo de sim/modelo e os atuadores.

Nada aqui repete número do projeto. O modelo vem de sim/modelo/humanoide.xml e
os valores das juntas (limites, atuador, rigidez, pose de partida, escala da
ação) vêm de sim/modelo/juntas.json, os dois gerados por cad/exportar_mujoco.py.
"""
import json
from pathlib import Path

import mujoco

from mjlab.actuator import BuiltinPositionActuatorCfg
from mjlab.entity import EntityArticulationInfoCfg, EntityCfg

RAIZ = Path(__file__).resolve().parents[2]
MODELO = RAIZ / "sim" / "modelo"
XML = MODELO / "humanoide.xml"

_dados = json.loads((MODELO / "juntas.json").read_text(encoding="utf-8"))
JUNTAS = _dados["juntas"]
ATUADORES = _dados["atuadores"]
PASSO_DO_SIMULADOR = _dados["passo_do_simulador_s"]
RITMO_DA_REDE = _dados["ritmo_da_rede_hz"]

# as juntas que a rede comanda, na ordem em que ela as lê e escreve
JUNTAS_DA_REDE = tuple(j["nome"] for j in JUNTAS if j["comandada_pela_rede"])
JUNTAS_PARADAS = tuple(j["nome"] for j in JUNTAS if not j["comandada_pela_rede"])
ESCALA_DA_ACAO = {j["nome"]: j["escala_da_acao"] for j in JUNTAS if j["comandada_pela_rede"]}
TORQUE_MAX = {j["nome"]: j["torque_max"] for j in JUNTAS}
LIMITES = {j["nome"]: (j["limite_min"], j["limite_max"]) for j in JUNTAS}

TRONCO = "tronco"
PES = ("pe_e", "pe_d")
SOLAS = ("sola_e", "sola_d")
CAIXAS_DOS_PES = ("colisao_pe_e", "colisao_pe_d")
RAIZ_DA_PERNA = ("elo_quadril_e", "elo_quadril_d")
MAO_DA_CARGA = "antebraco_d"

# Atraso do comando: de 0 a 20 ms, em passos do simulador (seção 5.6 do documento).
ATRASO_MAXIMO = round(0.020 / PASSO_DO_SIMULADOR)


def modelo() -> mujoco.MjSpec:
    """O modelo do robô sem os motores e sem as poses gravadas, que o mjlab põe
    do jeito dele, e com o sensor de momento angular que a recompensa usa."""
    spec = mujoco.MjSpec.from_file(str(XML))
    for atuador in list(spec.actuators):
        spec.delete(atuador)
    for pose in list(spec.keys):
        spec.delete(pose)
    # O passo e o integrador são os da tarefa (tarefa.py). Aqui voltam ao padrão
    # do MuJoCo para a cena do mjlab não acusar conflito ao receber o robô.
    spec.option.timestep = mujoco.MjOption().timestep
    spec.option.integrator = mujoco.MjOption().integrator
    spec.add_sensor(name="root_angmom", type=mujoco.mjtSensor.mjSENS_SUBTREEANGMOM,
                    objtype=mujoco.mjtObj.mjOBJ_BODY, objname=TRONCO)
    return spec


def _atuador(tipo: str) -> BuiltinPositionActuatorCfg:
    a = ATUADORES[tipo]
    return BuiltinPositionActuatorCfg(
        target_names_expr=tuple(j["nome"] for j in JUNTAS if j["atuador"] == tipo),
        stiffness=a["rigidez"],
        damping=a["amortecimento"],
        effort_limit=a["torque_max"],
        armature=a["inercia_rotor"],
        frictionloss=a["atrito"],
        delay_min_lag=0,
        delay_max_lag=ATRASO_MAXIMO,
    )


def robo() -> EntityCfg:
    """Configuração nova a cada chamada, porque o mjlab altera a que recebe."""
    return EntityCfg(
        spec_fn=modelo,
        init_state=EntityCfg.InitialStateCfg(
            pos=(0.0, 0.0, _dados["altura_do_tronco_na_partida_mm"] / 1000.0),
            joint_pos={j["nome"]: j["pose_partida"] for j in JUNTAS},
            joint_vel={".*": 0.0},
        ),
        articulation=EntityArticulationInfoCfg(
            actuators=tuple(_atuador(tipo) for tipo in ATUADORES),
            soft_joint_pos_limit_factor=0.95,
        ),
    )
