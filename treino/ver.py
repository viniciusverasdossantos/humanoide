r"""Abre a tarefa no visualizador do mjlab, com uma rede treinada ou sem rede.

Uso (na pasta treino, com o ambiente dela):
    python ver.py Humanoide-Caminhada-Plano --agent zero
    python ver.py Humanoide-Caminhada-Plano --checkpoint-file saida\...\model_1500.pt

"--agent zero" mostra o robô com a rede devolvendo zero: ele cai em pouco mais
de 1 s, e isso é esperado (docs/05, seção 3.9).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import humanoide_treino  # noqa: E402,F401  (registra a tarefa)
from mjlab.scripts.play import main  # noqa: E402

if __name__ == "__main__":
    main()
