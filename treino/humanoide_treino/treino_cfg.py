"""Configuração do treino (PPO, da biblioteca RSL-RL), seção 5.8 do documento."""
from mjlab.rl import RslRlModelCfg, RslRlOnPolicyRunnerCfg, RslRlPpoAlgorithmCfg

RODADAS = 1500
PASSOS_POR_RODADA = 24


def treino() -> RslRlOnPolicyRunnerCfg:
    return RslRlOnPolicyRunnerCfg(
        actor=RslRlModelCfg(
            hidden_dims=(512, 256, 128), activation="elu", obs_normalization=True,
            distribution_cfg={"class_name": "GaussianDistribution", "init_std": 1.0,
                              "std_type": "scalar"}),
        critic=RslRlModelCfg(
            hidden_dims=(512, 256, 128), activation="elu", obs_normalization=True),
        algorithm=RslRlPpoAlgorithmCfg(
            value_loss_coef=1.0, use_clipped_value_loss=True, clip_param=0.2,
            entropy_coef=0.01, num_learning_epochs=5, num_mini_batches=4,
            learning_rate=1.0e-3, schedule="adaptive", gamma=0.99, lam=0.95,
            desired_kl=0.01, max_grad_norm=1.0),
        experiment_name="humanoide_caminhada",
        save_interval=50,
        num_steps_per_env=PASSOS_POR_RODADA,
        max_iterations=RODADAS,
        # os resultados ficam só no disco: nada é enviado para serviço de fora
        logger="tensorboard",
        upload_model=False,
    )
