"""Varre as juntas da perna à procura de colisão, além das poses fixas do
relatório de cad/gerar.py.

1. Cada junta sozinha, de 5 em 5 graus, até 15 graus além do limite da
   especificação: mostra até onde ela vai livre e o que encosta primeiro.
2. Combinações de quadril e joelho, e de joelho e tornozelo, dentro dos limites.

Leva cerca de um minuto.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\varrer_juntas.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humanoide import esqueleto  # noqa: E402

PASSO = 5
ALEM = 15


def colisoes(pecas, pose):
    # quando a perna fecha, a outra abre junto: mede o quadril, não o encontro dos pés
    outra = (-pose[0], 0, 0, 0, 0, 0) if pose[0] < 0 else None
    return esqueleto.colisoes_na_pose(pecas, tuple(pose), outra)


def maior(achados):
    a, b, volume = max(achados, key=lambda c: c[2])
    return f"{a} × {b}"


def varrer_junta(pecas, indice, sentido, limite):
    """Devolve (último ângulo livre, primeira colisão ou None)."""
    livre = 0
    for ang in range(PASSO, abs(limite) + ALEM + 1, PASSO):
        pose = [0] * 6
        pose[indice] = sentido * ang
        achados = colisoes(pecas, pose)
        if achados:
            return sentido * livre, f"{sentido * ang:+d}°: {maior(achados)}"
        livre = ang
    return sentido * livre, None


def main():
    pecas = esqueleto.montar()

    print("## Cada junta sozinha\n")
    print("| Junta | Limite | Livre no modelo | Primeira colisão |")
    print("|---|---|---|---|")
    for i, ((nome, _, _), (lo, hi)) in enumerate(zip(esqueleto.JUNTAS_PERNA,
                                                     esqueleto.LIMITES_PERNA)):
        livre_lo, col_lo = varrer_junta(pecas, i, -1, lo)
        livre_hi, col_hi = varrer_junta(pecas, i, 1, hi)
        primeira = "; ".join(c for c in (col_lo, col_hi) if c) or f"nenhuma até {ALEM}° além"
        print(f"| {nome} | {lo:+d}° a {hi:+d}° | {livre_lo:+d}° a {livre_hi:+d}° | {primeira} |")

    print("\n## Combinações dentro dos limites\n")
    grades = (
        ("Quadril e joelho (lado, frente, giro, joelho)",
         itertools.product((-20, 0, 30), (-100, -50, 0, 30), (-30, 0, 30), (0, 60, 120)),
         lambda c: list(c) + [0, 0]),
        ("Joelho e tornozelo (joelho, pé para cima ou para baixo, pé inclinado)",
         itertools.product((0, 60, 120), (-45, -30, -15, 0, 15, 35), (-20, -10, 0, 10, 20)),
         lambda c: [0, 0, 0, c[0], c[2], c[1]]),
    )
    for titulo, grade, montar_pose in grades:
        total, ruins = 0, []
        for combinacao in grade:
            total += 1
            achados = colisoes(pecas, montar_pose(combinacao))
            if achados:
                ruins.append(f"  - {combinacao}: {maior(achados)}")
        print(f"{titulo}: {len(ruins)} de {total} com colisão.")
        print("\n".join(ruins))
    return 0


if __name__ == "__main__":
    sys.exit(main())
