r"""Confere que a tarefa de caminhada monta e roda no mjlab, sem treinar.

Uso (na raiz do repositório):
    treino\.venv\Scripts\python treino\conferir_tarefa.py

Roda no processador, com poucos robôs. Não mede se a caminhada é boa: só se o
modelo abre, se a rede lê e escreve o que o documento diz e se a simulação
anda sem erro.
"""
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import humanoide_treino  # noqa: E402  (registra a tarefa)
from humanoide_treino import robo as R  # noqa: E402
from mjlab.envs import ManagerBasedRlEnv  # noqa: E402
from mjlab.tasks.registry import load_env_cfg  # noqa: E402

ROBOS = 8
ENTRADAS, SAIDAS = 45, 12


def main():
    cfg = load_env_cfg(humanoide_treino.TAREFA)
    cfg.scene.num_envs = ROBOS
    ambiente = ManagerBasedRlEnv(cfg=cfg, device="cpu")
    robo = ambiente.scene["robot"]
    falhas = []

    def confere(texto, certo, detalhe=""):
        print(("passou      " if certo else "NÃO PASSOU  ") + texto + (f": {detalhe}" if detalhe else ""))
        if not certo:
            falhas.append(texto)

    leitura, _ = ambiente.reset()
    confere("A rede lê 45 números", leitura["actor"].shape == (ROBOS, ENTRADAS),
            str(tuple(leitura["actor"].shape)))
    confere("A rede escreve 12 números", ambiente.action_manager.total_action_dim == SAIDAS,
            str(ambiente.action_manager.total_action_dim))
    pernas = ambiente.action_manager.get_term("joint_pos")
    confere("Juntas da rede na ordem de juntas.json",
            tuple(pernas.target_names) == R.JUNTAS_DA_REDE, ", ".join(pernas.target_names))
    massa = float(ambiente.sim.mj_model.body_subtreemass[robo.indexing.root_body_id])
    confere("Massa do robô igual à do modelo", abs(massa - 16.766) < 0.001, f"{massa:.3f} kg")
    confere("Passo do simulador e ritmo da rede",
            abs(ambiente.physics_dt - R.PASSO_DO_SIMULADOR) < 1e-9
            and abs(1 / ambiente.step_dt - R.RITMO_DA_REDE) < 1e-6,
            f"{ambiente.physics_dt * 1000:.0f} ms, {1 / ambiente.step_dt:.0f} Hz")

    # 2 s com a rede devolvendo zero: o robô tem de continuar de pé (não é equilíbrio
    # de verdade: em 2 s ele ainda não caiu, ver a seção 3.9 do documento)
    zero = torch.zeros(ROBOS, SAIDAS)
    quedas = 0
    for _ in range(100):
        leitura, nota, caiu, acabou, _ = ambiente.step(zero)
        quedas += int(caiu.sum())
    bracos, _ = robo.find_joints(R.JUNTAS_PARADAS)
    erro_bracos = float((robo.data.joint_pos[:, bracos] - robo.data.default_joint_pos[:, bracos]).abs().max())
    confere("Números finitos depois de 2 s com a rede em zero",
            bool(torch.isfinite(leitura["actor"]).all() and torch.isfinite(nota).all()))
    confere("Braços perto do repouso sem a rede mandar neles", erro_bracos < 0.35,
            f"maior desvio {erro_bracos:.2f} rad, com sorteio de até 0,2")
    print(f"            quedas em 2 s com a rede em zero: {quedas} de {ROBOS} robôs")

    # 10 s com decisões sorteadas: é o que a rede faz no começo do treino
    inicio = time.perf_counter()
    passos = 500
    for _ in range(passos):
        leitura, nota, caiu, acabou, _ = ambiente.step(2 * torch.rand(ROBOS, SAIDAS) - 1)
    gasto = time.perf_counter() - inicio
    confere("Números finitos depois de 10 s com decisões sorteadas",
            bool(torch.isfinite(leitura["actor"]).all() and torch.isfinite(nota).all()))
    maximo = torch.tensor([R.TORQUE_MAX[nome] for nome in robo.joint_names])
    uso = (robo.data.qfrc_actuator.abs() / maximo).max().item()
    confere("Torque de cada junta dentro do máximo do atuador dela", uso <= 1.0 + 1e-4,
            f"a mais exigida está em {uso * 100:.0f}% do máximo")
    print(f"            {passos * ROBOS / gasto:.0f} passos de robô por segundo no processador, com {ROBOS} robôs")

    print("\nRecompensas da tarefa:")
    for nome, termo in zip(ambiente.reward_manager.active_terms, ambiente.reward_manager._term_cfgs):
        print(f"  {termo.weight:+9.5f}  {nome}")
    ambiente.close()
    print("\n" + ("Tudo passou." if not falhas else f"Falhou: {', '.join(falhas)}"))
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
