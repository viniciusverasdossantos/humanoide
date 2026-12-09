"""Confere o movimento da cabeça: o giro e a inclinação do pescoço.

Usa o mesmo método de cad/conferir_carenagem.py: cada peça vira uma malha de
triângulos, as malhas são giradas e o teste é se os triângulos de duas peças
se cruzam. Só enxerga superfícies que se cruzam; a folga é medida à parte,
nos sólidos, em algumas poses.

O que se mexe: com o giro, o pescoço, o servo de inclinação e a cabeça; com a
inclinação, só a cabeça (casca, visor, estrutura, câmera e alto-falante) e o
disco de saída do servo. A casca e o visor entram ocos, com a espessura de
parametros.PAREDE_CABECA: na prévia eles são volumes fechados.

Uso (na raiz do repositório), cerca de um minuto:
    .venv\\Scripts\\python cad\\conferir_cabeca.py > cad\\saida\\cabeca-poses.md
"""
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pyvista as pv
import vtk
from build123d import Axis, Pos, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import conferir_carenagem as cc  # noqa: E402
from humanoide import carenagem, esqueleto  # noqa: E402
from humanoide import parametros as P  # noqa: E402

EIXO_GIRO = Axis(Vector(0, 0, 0), Vector(0, 0, 1))
EIXO_INCLINA = Axis(Vector(0, 0, P.Z_INCLINA), Vector(0, 1, 0))
OCAS = ("Casca da cabeça", "Visor")
GIROS = (0.0, P.GIRA_CABECA / 2, P.GIRA_CABECA, -P.GIRA_CABECA / 2, -P.GIRA_CABECA)
INCLINACOES = tuple(float(a) for a in range(-int(P.INCLINA_CABECA), int(P.INCLINA_CABECA) + 1, 10))
BRACOS = [("Braços em repouso", None),
          ("Braços para cima", (-180, esqueleto.REPOUSO_BRACO[1], 0, 0)),
          ("Braços para cima, cotovelos a 90°", (-180, esqueleto.REPOUSO_BRACO[1], 0, 90))]


def pecas():
    """Peças da prévia, com a casca da cabeça e o visor ocos."""
    miolo = Pos(*esqueleto.centro_da_cabeca()) * esqueleto.ovo(P.PAREDE_CABECA)
    saida = []
    for q in carenagem.montar_previa():
        if q.nome in OCAS:
            q = replace(q, forma=q.forma - miolo)
        saida.append(q)
    return saida


def malhas(lista):
    itens = []
    for q in lista:
        if q.cor in cc.SOLIDAS + ("eletronica",):
            vertices, triangulos = q.forma.tessellate(0.4, 0.3)
            pontos = np.array([(v.X, v.Y, v.Z) for v in vertices])
            itens.append((q, pontos, np.array(triangulos)))
    return itens


def corpo(q):
    """0: o que não se mexe aqui; 1: gira com o pescoço; 2: também inclina."""
    return q.elo if q.grupo == "tronco" else 0


def posar(itens, giro, inclina, braco):
    angulos = {"braco_e": braco, "braco_d": braco} if braco else {}
    saida = []
    for (q, _, _), pontos in zip(itens, cc.posar(itens, angulos)):
        if corpo(q) == 2 and inclina:
            pontos = cc.girar(pontos, EIXO_INCLINA, inclina)
        if corpo(q) >= 1 and giro:
            pontos = cc.girar(pontos, EIXO_GIRO, giro)
        saida.append(pontos)
    return saida


def colisoes(itens, giro, inclina, braco=None):
    """Pares que se cruzam, com pelo menos uma peça do pescoço ou da cabeça."""
    pontos = posar(itens, giro, inclina, braco)
    caixas = [(p.min(0), p.max(0)) for p in pontos]
    feitas, achados = {}, set()
    for i, (q1, _, _) in enumerate(itens):
        for j in range(i + 1, len(itens)):
            q2 = itens[j][0]
            if corpo(q1) == corpo(q2):
                continue
            # corpo e disco do mesmo servo encostam sempre
            if q1.nome.split(" (")[0] == q2.nome.split(" (")[0]:
                continue
            if (caixas[i][0] > caixas[j][1]).any() or (caixas[j][0] > caixas[i][1]).any():
                continue
            for k in (i, j):
                if k not in feitas:
                    tri = itens[k][2]
                    faces = np.hstack([np.full((len(tri), 1), 3), tri]).ravel()
                    feitas[k] = pv.PolyData(pontos[k], faces)
            if feitas[i].collision(feitas[j], contact_mode=0, cell_tolerance=0.0)[1]:
                achados.add((q1.nome, q2.nome))
    return achados


def folga(lista, giro, inclina, de, ate):
    """Menor distância entre os sólidos de dois conjuntos de peças, em mm."""
    menor = None
    for q in lista:
        if q.nome not in de:
            continue
        forma = q.forma
        if corpo(q) == 2 and inclina:
            forma = forma.rotate(EIXO_INCLINA, inclina)
        if giro:
            forma = forma.rotate(EIXO_GIRO, giro)
        for o in lista:
            if o.nome in ate:
                d = forma.distance_to(o.forma)
                menor = d if menor is None else min(menor, d)
    return menor


def grau(v):
    return f"{v:+.0f}°".replace("+0°", "0°").replace("-0°", "0°")


def main():
    vtk.vtkObject.GlobalWarningDisplayOff()
    sys.stdout.reconfigure(encoding="utf-8")       # para gravar o relatório num arquivo
    lista = pecas()
    itens = malhas(lista)
    print("# Movimento da cabeça\n")
    print("Gerado por `cad/conferir_cabeca.py`. O pescoço gira "
          f"{P.GIRA_CABECA:.0f}° para cada lado e a cabeça inclina {P.INCLINA_CABECA:.0f}° para "
          "cima e para baixo. Giro positivo: para a esquerda do robô. Inclinação positiva: "
          "olhando para baixo.\n")
    base = colisoes(itens, 0.0, 0.0)
    print(f"Parada, {len(base)} pares de peças já se cruzam, por projeto:\n")
    for a, b in sorted(base):
        print(f"- {a} × {b}")
    total = livres = 0
    for nome, braco in BRACOS:
        print(f"\n## {nome}\n")
        print("| Giro | " + " | ".join(f"Inclinação {grau(i)}" for i in INCLINACOES) + " |")
        print("|---|" + "---|" * len(INCLINACOES))
        for giro in GIROS:
            celulas = []
            for inclina in INCLINACOES:
                novas = sorted(colisoes(itens, giro, inclina, braco) - base)
                total += 1
                livres += not novas
                celulas.append("; ".join(f"{a} × {b}" for a, b in novas) if novas else "livre")
            print(f"| {grau(giro)} | " + " | ".join(celulas) + " |", flush=True)
    print(f"\n{livres} de {total} poses livres.\n")

    print("## Folgas\n")
    print("Menor distância entre os sólidos, com os braços em repouso.\n")
    print("| Pose | Cabeça até o peito e as costas (mm) | Cabeça até o pescoço (mm) |")
    print("|---|---|---|")
    cabeca = ("Casca da cabeça", "Visor")
    tronco = ("Casca do peito", "Casca das costas")
    for giro, inclina in ((0, 0), (0, P.INCLINA_CABECA), (0, -P.INCLINA_CABECA),
                          (P.GIRA_CABECA, P.INCLINA_CABECA), (P.GIRA_CABECA, -P.INCLINA_CABECA)):
        a = folga(lista, giro, inclina, cabeca, tronco)
        b = folga(lista, 0, inclina, cabeca, ("Pescoço",))
        print(f"| giro {grau(giro)}, inclinação {grau(inclina)} | {a:.1f} | {b:.1f} |", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
