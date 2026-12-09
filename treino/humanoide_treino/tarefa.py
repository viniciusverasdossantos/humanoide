"""A tarefa de andar em piso plano seguindo um comando de velocidade.

Parte da tarefa de velocidade do mjlab, a mesma do Unitree G1, e muda o que
docs/05-simulador-e-treino.md manda mudar (seções 5.2 a 5.7). Os valores
marcados lá como "ponto de partida" estão aqui como constantes no começo.
"""
import math

from mjlab.envs import ManagerBasedRlEnvCfg
from mjlab.envs.mdp import dr
from mjlab.envs.mdp.actions import JointPositionActionCfg
from mjlab.managers.event_manager import EventTermCfg
from mjlab.managers.observation_manager import ObservationGroupCfg, ObservationTermCfg
from mjlab.managers.reward_manager import RewardTermCfg
from mjlab.managers.scene_entity_config import SceneEntityCfg
from mjlab.sensor import (ContactMatch, ContactSensorCfg, ObjRef, RingPatternCfg,
                          TerrainHeightSensorCfg)
from mjlab.tasks.velocity import mdp
from mjlab.tasks.velocity.mdp import UniformVelocityCommandCfg
from mjlab.tasks.velocity.velocity_env_cfg import make_velocity_env_cfg
from mjlab.utils.noise import UniformNoiseCfg as Ruido

from . import robo as R
from .termos import ManterPoseCfg, torque_perto_do_maximo

# ---- comando (seção 5.2)
VELOCIDADE_FRENTE = (-0.3, 0.5)      # m/s
VELOCIDADE_LADO = (-0.2, 0.2)        # m/s
VELOCIDADE_GIRO = (-1.0, 1.0)        # rad/s
FRACAO_PARADO = 0.1

# ---- recompensas (seção 5.5)
ALTURA_DO_PASSO = 0.05               # m
PESO_TORQUE = -1.0                   # provisório: peso a definir nos primeiros treinos
FRACAO_DO_TORQUE = 0.8
# tolerância da pose por junta (rad), as do G1 no mjlab: parado, andando e correndo
TOLERANCIA_PARADO = {".*": 0.05}
TOLERANCIA_ANDANDO = {
    "quadril_frente_.*": 0.3, "quadril_lado_.*": 0.15, "quadril_giro_.*": 0.15,
    "joelho_.*": 0.35, "tornozelo_frente_.*": 0.25, "tornozelo_lado_.*": 0.1,
    "ombro_frente_.*": 0.15, "ombro_lado_.*": 0.15, "braco_giro_.*": 0.1, "cotovelo_.*": 0.15,
}
TOLERANCIA_CORRENDO = {
    "quadril_frente_.*": 0.5, "quadril_lado_.*": 0.2, "quadril_giro_.*": 0.2,
    "joelho_.*": 0.6, "tornozelo_frente_.*": 0.35, "tornozelo_lado_.*": 0.15,
    "ombro_frente_.*": 0.5, "ombro_lado_.*": 0.2, "braco_giro_.*": 0.15, "cotovelo_.*": 0.35,
}

# ---- variações (seção 5.6)
ATRITO_DOS_PES = (0.4, 1.0)
MASSA_DOS_CORPOS = 0.10              # ±10%
MASSA_DO_TRONCO = 1.0                # ±1 kg
CARGA_NA_MAO = 0.3                   # 0 a 300 g
ERRO_DE_ZERO = 0.03                  # ±rad
RIGIDEZ_E_AMORTECIMENTO = (0.9, 1.1)
INERCIA_DO_ROTOR = (0.7, 1.3)
ATRITO_INTERNO = (0.5, 1.5)
EMPURRAO = 0.5                       # m/s
INTERVALO_DOS_EMPURROES = (3.0, 6.0)  # s
VARIACAO_DOS_BRACOS = 0.2            # ±rad em volta do repouso


def _pernas() -> SceneEntityCfg:
    # preserve_order: a ordem das entradas da rede é a de juntas.json
    return SceneEntityCfg("robot", joint_names=R.JUNTAS_DA_REDE, preserve_order=True)


def tarefa(play: bool = False) -> ManagerBasedRlEnvCfg:
    """play=True é para ver a rede andando: sem ruído, sem empurrões e sem fim."""
    cfg = make_velocity_env_cfg()

    cfg.sim.mujoco.timestep = R.PASSO_DO_SIMULADOR
    cfg.decimation = round(1.0 / (R.RITMO_DA_REDE * R.PASSO_DO_SIMULADOR))
    cfg.sim.njmax = 300
    cfg.sim.mujoco.ccd_iterations = 50
    cfg.sim.contact_sensor_maxmatch = 64
    cfg.sim.nconmax = None

    cfg.scene.entities = {"robot": R.robo()}

    # ---- piso plano
    assert cfg.scene.terrain is not None
    cfg.scene.terrain.terrain_type = "plane"
    cfg.scene.terrain.terrain_generator = None
    cfg.terminations.pop("out_of_terrain_bounds", None)
    cfg.curriculum = {}          # sem piso por níveis e sem aumento de velocidade

    # ---- sensores
    altura_dos_pes = next(s for s in cfg.scene.sensors if s.name == "foot_height_scan")
    assert isinstance(altura_dos_pes, TerrainHeightSensorCfg)
    altura_dos_pes.frame = tuple(ObjRef(type="site", name=s, entity="robot") for s in R.SOLAS)
    altura_dos_pes.pattern = RingPatternCfg.single_ring(radius=0.03, num_samples=6)
    pes_no_chao = ContactSensorCfg(
        name="feet_ground_contact",
        primary=ContactMatch(mode="subtree", pattern=f"^({'|'.join(R.PES)})$", entity="robot"),
        secondary=ContactMatch(mode="body", pattern="terrain"),
        fields=("found", "force"), reduce="netforce", num_slots=1, track_air_time=True,
    )
    perna_com_perna = ContactSensorCfg(
        name="perna_com_perna",
        primary=ContactMatch(mode="subtree", pattern=R.RAIZ_DA_PERNA[0], entity="robot"),
        secondary=ContactMatch(mode="subtree", pattern=R.RAIZ_DA_PERNA[1], entity="robot"),
        fields=("found", "force"), reduce="none", num_slots=1, history_length=4,
    )
    cfg.scene.sensors = (altura_dos_pes, pes_no_chao, perna_com_perna)

    # ---- o que a rede comanda (seção 5.4): 12 juntas das pernas
    cfg.actions = {
        # o nome "joint_pos" é o que o mjlab procura ao gravar a rede em ONNX
        "joint_pos": JointPositionActionCfg(
            entity_name="robot",
            actuator_names=R.JUNTAS_DA_REDE,
            scale=dict(R.ESCALA_DA_ACAO),
            use_default_offset=True,
            preserve_order=True,
            clip={nome: (0.95 * R.LIMITES[nome][0], 0.95 * R.LIMITES[nome][1])
                  for nome in R.JUNTAS_DA_REDE},
        ),
        "bracos": ManterPoseCfg(entity_name="robot", joint_names=R.JUNTAS_PARADAS,
                                variacao=0.0 if play else VARIACAO_DOS_BRACOS),
    }

    # ---- o que a rede lê (seção 5.3): 45 números, sem a velocidade do corpo
    rede = {
        "giro_do_corpo": ObservationTermCfg(
            func=mdp.builtin_sensor, params={"sensor_name": "robot/imu_ang_vel"},
            noise=Ruido(n_min=-0.2, n_max=0.2)),
        "gravidade": ObservationTermCfg(
            func=mdp.projected_gravity, noise=Ruido(n_min=-0.05, n_max=0.05)),
        "posicao_das_juntas": ObservationTermCfg(
            func=mdp.joint_pos_rel, params={"biased": True, "asset_cfg": _pernas()},
            noise=Ruido(n_min=-0.01, n_max=0.01)),
        "velocidade_das_juntas": ObservationTermCfg(
            func=mdp.joint_vel_rel, params={"asset_cfg": _pernas()},
            noise=Ruido(n_min=-1.5, n_max=1.5)),
        "ultima_decisao": ObservationTermCfg(func=mdp.last_action),
        "comando": ObservationTermCfg(
            func=mdp.generated_commands, params={"command_name": "twist"}),
    }
    # a parte que dá a nota vê mais coisa, e não vai para o robô
    nota = {
        "velocidade_do_corpo": ObservationTermCfg(
            func=mdp.builtin_sensor, params={"sensor_name": "robot/imu_lin_vel"}),
        "giro_do_corpo": ObservationTermCfg(
            func=mdp.builtin_sensor, params={"sensor_name": "robot/imu_ang_vel"}),
        "gravidade": ObservationTermCfg(func=mdp.projected_gravity),
        "posicao_das_juntas": ObservationTermCfg(func=mdp.joint_pos_rel),
        "velocidade_das_juntas": ObservationTermCfg(func=mdp.joint_vel_rel),
        "ultima_decisao": ObservationTermCfg(func=mdp.last_action),
        "comando": ObservationTermCfg(
            func=mdp.generated_commands, params={"command_name": "twist"}),
        "altura_dos_pes": ObservationTermCfg(
            func=mdp.foot_height, params={"sensor_name": "foot_height_scan"}),
        "tempo_dos_pes_no_ar": ObservationTermCfg(
            func=mdp.foot_air_time, params={"sensor_name": "feet_ground_contact"}),
        "pes_no_chao": ObservationTermCfg(
            func=mdp.foot_contact, params={"sensor_name": "feet_ground_contact"}),
        "forca_nos_pes": ObservationTermCfg(
            func=mdp.foot_contact_forces, params={"sensor_name": "feet_ground_contact"}),
    }
    cfg.observations = {
        "actor": ObservationGroupCfg(terms=rede, concatenate_terms=True,
                                     enable_corruption=not play),
        "critic": ObservationGroupCfg(terms=nota, concatenate_terms=True,
                                      enable_corruption=False),
    }

    # ---- comando (seção 5.2)
    comando = cfg.commands["twist"]
    assert isinstance(comando, UniformVelocityCommandCfg)
    comando.ranges.lin_vel_x = VELOCIDADE_FRENTE
    comando.ranges.lin_vel_y = VELOCIDADE_LADO
    comando.ranges.ang_vel_z = VELOCIDADE_GIRO
    comando.rel_standing_envs = FRACAO_PARADO
    comando.viz.z_offset = 0.75
    cfg.viewer.body_name = R.TRONCO
    cfg.viewer.distance = 2.0

    # ---- recompensas (seção 5.5)
    r = cfg.rewards
    r["upright"].params["asset_cfg"].body_names = (R.TRONCO,)
    r["body_ang_vel"].params["asset_cfg"].body_names = (R.TRONCO,)
    r["body_ang_vel"].weight = -0.05
    r["angular_momentum"].weight = -0.02
    r["air_time"].weight = 0.0
    r["pose"].params["std_standing"] = dict(TOLERANCIA_PARADO)
    r["pose"].params["std_walking"] = dict(TOLERANCIA_ANDANDO)
    r["pose"].params["std_running"] = dict(TOLERANCIA_CORRENDO)
    for nome in ("foot_clearance", "foot_slip"):
        r[nome].params["asset_cfg"].site_names = R.SOLAS
    r["foot_clearance"].params["target_height"] = ALTURA_DO_PASSO
    r["foot_swing_height"].params["target_height"] = ALTURA_DO_PASSO
    r["perna_com_perna"] = RewardTermCfg(
        func=mdp.self_collision_cost, weight=-1.0,
        params={"sensor_name": perna_com_perna.name, "force_threshold": 10.0})
    r["torque_perto_do_maximo"] = RewardTermCfg(
        func=torque_perto_do_maximo, weight=PESO_TORQUE,
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=R.JUNTAS_DA_REDE),
                "torque_max": dict(R.TORQUE_MAX), "fracao": FRACAO_DO_TORQUE})

    # ---- variações (seção 5.6)
    e = cfg.events
    e["foot_friction"].params["asset_cfg"].geom_names = R.CAIXAS_DOS_PES
    e["foot_friction"].params["ranges"] = ATRITO_DOS_PES
    e["encoder_bias"].params["bias_range"] = (-ERRO_DE_ZERO, ERRO_DE_ZERO)
    e["base_com"].params["asset_cfg"].body_names = (R.TRONCO,)
    e["push_robot"].interval_range_s = INTERVALO_DOS_EMPURROES
    e["push_robot"].params["velocity_range"] = {"x": (-EMPURRAO, EMPURRAO),
                                                "y": (-EMPURRAO, EMPURRAO)}
    e["massa_dos_corpos"] = EventTermCfg(
        mode="startup", func=dr.pseudo_inertia,
        params={"asset_cfg": SceneEntityCfg("robot", body_names=(".*",)),
                # a massa e a inércia mudam juntas, por exp(2·alfa)
                "alpha_range": (math.log(1 - MASSA_DOS_CORPOS) / 2,
                                math.log(1 + MASSA_DOS_CORPOS) / 2)})
    e["massa_do_tronco"] = EventTermCfg(
        mode="startup", func=dr.body_mass,
        params={"asset_cfg": SceneEntityCfg("robot", body_names=(R.TRONCO,)),
                "operation": "add", "ranges": (-MASSA_DO_TRONCO, MASSA_DO_TRONCO)})
    e["carga_na_mao"] = EventTermCfg(
        mode="startup", func=dr.body_mass,
        params={"asset_cfg": SceneEntityCfg("robot", body_names=(R.MAO_DA_CARGA,)),
                "operation": "add", "ranges": (0.0, CARGA_NA_MAO)})
    e["rigidez_e_amortecimento"] = EventTermCfg(
        mode="startup", func=dr.pd_gains,
        params={"asset_cfg": SceneEntityCfg("robot"),
                "kp_range": RIGIDEZ_E_AMORTECIMENTO, "kd_range": RIGIDEZ_E_AMORTECIMENTO,
                "operation": "scale"})
    e["inercia_do_rotor"] = EventTermCfg(
        mode="startup", func=dr.joint_armature,
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=(".*",)),
                "operation": "scale", "ranges": INERCIA_DO_ROTOR})
    e["atrito_interno"] = EventTermCfg(
        mode="startup", func=dr.joint_friction,
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=(".*",)),
                "operation": "scale", "ranges": ATRITO_INTERNO})

    if play:
        cfg.episode_length_s = int(1e9)
        cfg.events.pop("push_robot", None)

    return cfg
