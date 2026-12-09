"""Termos da tarefa que o mjlab não tem prontos."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import torch

from mjlab.managers.action_manager import ActionTerm, ActionTermCfg
from mjlab.managers.reward_manager import RewardTermCfg
from mjlab.managers.scene_entity_config import SceneEntityCfg

if TYPE_CHECKING:
    from mjlab.envs import ManagerBasedRlEnv


@dataclass(kw_only=True)
class ManterPoseCfg(ActionTermCfg):
    """Segura as juntas dadas na pose de partida, sem a rede mandar nelas.
    Não acrescenta nenhum número à saída da rede."""

    joint_names: tuple[str, ...]
    variacao: float = 0.0
    """A cada começo de tentativa a pose é deslocada até este tanto (rad) em
    cada junta, para a caminhada não depender dos braços sempre no mesmo lugar."""

    def build(self, env: ManagerBasedRlEnv) -> ManterPose:
        return ManterPose(self, env)


class ManterPose(ActionTerm):
    cfg: ManterPoseCfg

    def __init__(self, cfg: ManterPoseCfg, env: ManagerBasedRlEnv):
        super().__init__(cfg=cfg, env=env)
        ids, _ = self._entity.find_joints(cfg.joint_names)
        self._ids = torch.tensor(ids, device=self.device, dtype=torch.long)
        self._partida = self._entity.data.default_joint_pos[:, self._ids].clone()
        self._alvo = self._partida.clone()
        self._nada = torch.zeros(self.num_envs, 0, device=self.device)

    @property
    def action_dim(self) -> int:
        return 0

    @property
    def raw_action(self) -> torch.Tensor:
        return self._nada

    def process_actions(self, actions: torch.Tensor) -> None:
        del actions

    def apply_actions(self) -> None:
        erro_de_zero = self._entity.data.encoder_bias[:, self._ids]
        self._entity.set_joint_position_target(self._alvo - erro_de_zero, joint_ids=self._ids)

    def reset(self, env_ids: torch.Tensor | slice | None = None) -> None:
        if self.cfg.variacao <= 0.0:
            return
        if env_ids is None:
            env_ids = slice(None)
        partida = self._partida[env_ids]
        sorteio = (2.0 * torch.rand_like(partida) - 1.0) * self.cfg.variacao
        limites = self._entity.data.soft_joint_pos_limits[env_ids][:, self._ids]
        self._alvo[env_ids] = torch.clamp(partida + sorteio, limites[..., 0], limites[..., 1])


class torque_perto_do_maximo:
    """Desconta nota quando o torque de uma junta passa de uma fração do máximo
    do atuador. Cada junta conta de 0, na fração dada, a 1, no torque máximo."""

    def __init__(self, cfg: RewardTermCfg, env: ManagerBasedRlEnv):
        robo = env.scene[cfg.params["asset_cfg"].name]
        ids, nomes = robo.find_joints(cfg.params["asset_cfg"].joint_names)
        self._ids = torch.tensor(ids, device=env.device, dtype=torch.long)
        maximos = cfg.params["torque_max"]
        self._maximo = torch.tensor([maximos[n] for n in nomes], device=env.device,
                                    dtype=torch.float32)

    def __call__(self, env: ManagerBasedRlEnv, asset_cfg: SceneEntityCfg,
                 torque_max: dict[str, float], fracao: float = 0.8) -> torch.Tensor:
        del torque_max
        robo = env.scene[asset_cfg.name]
        uso = torch.abs(robo.data.qfrc_actuator[:, self._ids]) / self._maximo
        return torch.sum(torch.clamp((uso - fracao) / (1.0 - fracao), 0.0, 1.0), dim=1)
