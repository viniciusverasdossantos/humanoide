"""Tarefa de caminhada do humanoide para o mjlab.

Importar este pacote registra a tarefa com o nome abaixo.
"""
from mjlab.tasks.registry import register_mjlab_task
from mjlab.tasks.velocity.rl import VelocityOnPolicyRunner

from .tarefa import tarefa
from .treino_cfg import treino

TAREFA = "Humanoide-Caminhada-Plano"

register_mjlab_task(
    task_id=TAREFA,
    env_cfg=tarefa(),
    play_env_cfg=tarefa(play=True),
    rl_cfg=treino(),
    runner_cls=VelocityOnPolicyRunner,
)
