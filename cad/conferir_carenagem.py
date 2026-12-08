"""Confere se as cascas da prévia batem em alguma coisa com as juntas dobradas.

O teste de cad/gerar.py corta um sólido pelo outro, e com as cascas curvas isso
trava. Aqui cada peça vira uma malha de triângulos, as malhas são giradas junta
por junta e o teste é se os triângulos de duas peças se cruzam. É mais rápido e
aguenta as cascas, mas só enxerga superfícies que se cruzam: não mede folga.

Pernas: as poses de esqueleto.POSES, cada junta nos dois limites e algumas
combinações com o joelho todo dobrado, sem os braços (em repouso eles ficam no
caminho da perna aberta). Braços: do repouso aos limites, mais o cotovelo e o
giro do braço passo a passo, contando também esqueleto contra esqueleto.

Uso (na raiz do repositório), cerca de um minuto:
    .venv\\Scripts\\python cad\\conferir_carenagem.py > cad\\saida\\carenagem-poses.md
"""
import math
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
import vtk
from build123d import Axis, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humanoide import carenagem, esqueleto  # noqa: E402

SOLIDAS = ("atuador", "estrutura", "casca", "borracha", "visor")
CASCAS = ("Casca", "Sapato", "Cintura", "Juntas", "Visor", "Discos", "Tampa")
EIXOS = {
    "perna_e": esqueleto._eixos(esqueleto.JUNTAS_PERNA, 1),
    "perna_d": esqueleto._eixos(esqueleto.JUNTAS_PERNA, -1),
    "braco_e": esqueleto._eixos(esqueleto.JUNTAS_BRACO, 1),
    "braco_d": esqueleto._eixos(esqueleto.JUNTAS_BRACO, -1),
}


def malhas():
    itens = []
    for q in carenagem.montar_previa():
        if q.cor in SOLIDAS:
            vertices, triangulos = q.forma.tessellate(0.4, 0.3)
            pontos = np.array([(v.X, v.Y, v.Z) for v in vertices])
            itens.append((q, pontos, np.array(triangulos)))
    return itens


def girar(pontos, eixo, graus):
    origem = np.array([eixo.position.X, eixo.position.Y, eixo.position.Z])
    k = np.array([eixo.direction.X, eixo.direction.Y, eixo.direction.Z])
    a = math.radians(graus)
    p = pontos - origem
    return (origem + p * math.cos(a) + np.cross(k, p) * math.sin(a)
            + np.outer(p @ k, k) * (1 - math.cos(a)))


def posar(itens, angulos):
    """Pontos de cada peça com as juntas dobradas, como esqueleto.posar()."""
    saida = []
    for q, pontos, _ in itens:
        if q.grupo in EIXOS:
            padrao = (esqueleto.REPOUSO_BRACO if q.grupo.startswith("braco")
                      else esqueleto.PARADA)
            ang = angulos.get(q.grupo) or padrao
            if q.movida and ang[q.movida[0]]:      # manivela e biela do tornozelo
                ponto, direcao, pino = esqueleto.eixo_proprio(q.movida, q.grupo)
                eixo = Axis(Vector(*ponto), Vector(*direcao))
                if pino is None:
                    pontos = girar(pontos, eixo, ang[q.movida[0]])
                else:
                    antes = np.array([pino])
                    pontos = pontos + (girar(antes, eixo, ang[q.movida[0]]) - antes)
            for j in range(q.elo, 0, -1):
                if ang[j - 1]:
                    pontos = girar(pontos, EIXOS[q.grupo][j - 1], ang[j - 1])
        saida.append(pontos)
    return saida


def corpo(q):
    """Peças do mesmo corpo rígido não se testam entre si. As de mecanismo
    (manivela e biela do tornozelo) se mexem dentro do elo: cada uma é um corpo."""
    if q.movida:
        return (q.grupo, q.elo, q.nome)
    return ("tronco", 0) if q.elo == 0 or q.grupo == "tronco" else (q.grupo, q.elo)


def colisoes(itens, angulos, membro, com_esqueleto=False):
    """Pares de peças cujas superfícies se cruzam, com pelo menos uma delas do
    membro dado ("perna" ou "braco"). Sem com_esqueleto, só conta par que tenha
    uma casca."""
    pontos = posar(itens, angulos)
    caixas = [(p.min(0), p.max(0)) for p in pontos]
    feitas, achados = {}, set()
    for i, (q1, _, _) in enumerate(itens):
        for j in range(i + 1, len(itens)):
            q2 = itens[j][0]
            casca = q1.nome.startswith(CASCAS) or q2.nome.startswith(CASCAS)
            if corpo(q1) == corpo(q2) or not (casca or com_esqueleto):
                continue
            if not (q1.grupo.startswith(membro) or q2.grupo.startswith(membro)):
                continue
            if membro == "perna" and (q1.grupo.startswith("braco") or q2.grupo.startswith("braco")):
                continue
            # corpo e flange do mesmo atuador encostam sempre
            if q1.grupo == q2.grupo and q1.nome.split(" (")[0] == q2.nome.split(" (")[0]:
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


def poses_das_pernas():
    for nome, esq, dir in esqueleto.POSES:
        yield nome, {"perna_e": esq, "perna_d": dir}
    for i, limites in enumerate(esqueleto.LIMITES_PERNA):
        for graus in limites:
            if graus:
                pose = [0] * 6
                pose[i] = graus
                # quando a perna fecha, a outra abre junto
                outra = (-graus, 0, 0, 0, 0, 0) if i == 0 and graus < 0 else None
                nome = f"{esqueleto.JUNTAS_PERNA[i][0]} a {graus:+d}°"
                if i == 4 and graus < 0:
                    # a borda de dentro do pé só sobe tanto com a perna aberta
                    pose[0] = -graus
                    nome += f", com a perna aberta {-graus}°"
                yield nome, {"perna_e": tuple(pose), "perna_d": outra}
    yield "Joelho a 60°", {"perna_e": (0, 0, 0, 60, 0, 0)}
    yield "Coxa 50° à frente, joelho a 90°", {"perna_e": (0, -50, 0, 90, 0, 0)}
    yield "Giro 30° para fora, joelho a 120°", {"perna_e": (0, 0, 30, 120, 0, 0)}
    yield ("Aberta 10°, giro 30° para dentro, joelho a 120°",
           {"perna_e": (10, 0, -30, 120, 0, 0)})


def poses_dos_bracos():
    r = esqueleto.REPOUSO_BRACO[1]
    lista = [
        ("Pendurado reto", (0, 0, 0, 0)),
        ("Aberto 30°", (0, 30, 0, 0)), ("Aberto 60°", (0, 60, 0, 0)),
        ("Aberto 90°", (0, 90, 0, 0)), ("Aberto 110°", (0, 110, 0, 0)),
        ("45° para a frente", (-45, r, 0, 0)), ("90° para a frente", (-90, r, 0, 0)),
        ("180° para a frente", (-180, r, 0, 0)), ("60° para trás", (60, r, 0, 0)),
        ("90° para a frente, aberto 45°", (-90, 45, 0, 0)),
        ("90° para a frente, cotovelo a 90°", (-90, r, 0, 90)),
        ("Aberto 20°, giro +90°, cotovelo a 90°", (0, 20, 90, 90)),
    ]
    lista += [(f"Cotovelo a {g}°", (0, r, 0, g)) for g in (60, 90, 100, 105, 110, 115, 120)]
    for abre in (r, 8, 12):
        lista += [(f"Aberto {abre}°, giro +90°", (0, abre, 90, 0)),
                  (f"Aberto {abre}°, giro -90°", (0, abre, -90, 0))]
    for nome, b in lista:
        yield nome, {"braco_e": b, "braco_d": b}


def tabela(titulo, itens, poses, membro, com_esqueleto):
    base = colisoes(itens, {}, membro, com_esqueleto)
    print(f"\n## {titulo}\n")
    print(f"Em repouso, {len(base)} pares de peças já se cruzam, por projeto: pinos e "
          "discos que passam pelo centro de uma junta, dentro da casca vizinha.\n")
    print("| Pose | Resultado |")
    print("|---|---|")
    for nome, angulos in poses:
        novas = sorted(colisoes(itens, angulos, membro, com_esqueleto) - base)
        # o lado direito repete o esquerdo
        novas = [f"{a} × {b}" for a, b in novas if "(dir.)" not in a + b] or \
                [f"{a} × {b}" for a, b in novas]
        print(f"| {nome} | {'; '.join(novas) if novas else 'livre'} |", flush=True)
    return base


def main():
    vtk.vtkObject.GlobalWarningDisplayOff()
    sys.stdout.reconfigure(encoding="utf-8")       # para gravar o relatório num arquivo
    print("# Cascas com as juntas dobradas")
    itens = malhas()
    base = tabela("Pernas", itens, poses_das_pernas(), "perna", False)
    livre = 0
    for graus in range(1, 21):
        if colisoes(itens, {"perna_e": (0, 0, 0, 0, -graus, 0)}, "perna", False) - base:
            break
        livre = graus
    print(f"\nCom a perna na vertical e o outro pé parado no chão, o pé inclina {livre}° com a "
          "borda de dentro para cima antes de o sapato encostar no outro.")
    tabela("Braços", itens, poses_dos_bracos(), "braco", True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
