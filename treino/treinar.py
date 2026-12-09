r"""Treina a caminhada. Precisa de Linux com placa NVIDIA; ver docs/05, seção 5.8.

Uso (na pasta treino, com o ambiente dela):
    python treinar.py Humanoide-Caminhada-Plano --env.scene.num-envs 4096

É o programa de treino do mjlab com a nossa tarefa registrada. Os resultados
ficam em treino/saida, e nada é enviado para fora da máquina.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import humanoide_treino  # noqa: E402,F401  (registra a tarefa)
from mjlab.scripts.train import main  # noqa: E402

if __name__ == "__main__":
    if not any(a.startswith("--log-root") for a in sys.argv):
        sys.argv += ["--log-root", str(Path(__file__).resolve().parent / "saida")]
    main()
