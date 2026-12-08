"""Gera um 3MF só com as oito peças da bancada de teste, já na posição de
impressão e arrumadas na mesa da Creality K2 Plus (350 x 350 mm).

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\bancada_completa.py

Saída:
    cad/saida/bancada/bancada_completa.3mf

As peças são as mesmas de cad/gerar.py, que continua gravando um arquivo por
peça. Este script não regrava nenhum deles.
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from build123d import Mesher, Pos, Rot  # noqa: E402

from humanoide import bancada  # noqa: E402
from humanoide.atuadores import RS00, RS06  # noqa: E402

MESA = (350.0, 350.0)      # Creality K2 Plus
VAO = 5.0                  # entre uma peça e outra
DESTINO = AQUI / "saida" / "bancada" / "bancada_completa.3mf"


def pecas():
    """Fileiras da mesa, de frente para trás: (nome, peça na posição de impressão)."""
    def jogo(a, sufixo):
        # o suporte imprime deitado sobre a frente da chapa, como em gerar.py,
        # para os furos do atuador saírem redondos
        return {
            "alavanca": (f"alavanca_{sufixo}", bancada.alavanca(a)),
            "espacador": (f"espacador_{sufixo}", bancada.espacador(a)),
            "suporte": (f"suporte_{sufixo}", Rot(90, 0, 0) * bancada.suporte(a)),
            "gabarito": (f"gabarito_{sufixo}", bancada.gabarito(a)),
        }

    g, p = jogo(RS06, "rs06"), jogo(RS00, "rs00")
    return [
        [g["alavanca"], g["espacador"]],
        [p["alavanca"], p["espacador"]],
        [g["suporte"], g["gabarito"]],
        [p["suporte"], p["gabarito"]],
    ]


def arrumar(fileiras):
    """Põe cada peça apoiada em z = 0, lado a lado dentro da fileira, e as
    fileiras uma atrás da outra. Devolve (peças colocadas, largura, fundura)."""
    colocadas, y, largura = [], 0.0, 0.0
    for fileira in fileiras:
        x, fundura = 0.0, 0.0
        for nome, forma in fileira:
            c = forma.bounding_box()
            forma = Pos(x - c.min.X, y - c.min.Y, -c.min.Z) * forma
            forma.label = nome
            colocadas.append((nome, forma))
            x += c.max.X - c.min.X + VAO
            fundura = max(fundura, c.max.Y - c.min.Y)
        largura = max(largura, x - VAO)
        y += fundura + VAO
    return colocadas, largura, y - VAO


def main():
    colocadas, largura, fundura = arrumar(pecas())
    if largura > MESA[0] or fundura > MESA[1]:
        raise SystemExit(f"As peças ocupam {largura:.0f} x {fundura:.0f} mm e não cabem na mesa "
                         f"de {MESA[0]:.0f} x {MESA[1]:.0f} mm.")
    # centraliza o conjunto na mesa, com a origem no canto da frente, à esquerda
    dx, dy = (MESA[0] - largura) / 2, (MESA[1] - fundura) / 2
    m = Mesher()
    print("| Peça | x (mm) | y (mm) | Altura (mm) |")
    print("|---|---|---|---|")
    for nome, forma in colocadas:
        forma = Pos(dx, dy, 0) * forma
        forma.label = nome
        c = forma.bounding_box()
        print(f"| {nome} | {c.min.X:.0f} a {c.max.X:.0f} | {c.min.Y:.0f} a {c.max.Y:.0f} "
              f"| {c.max.Z:.0f} |")
        m.add_shape(forma, linear_deflection=0.01, angular_deflection=0.1)
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    m.write(str(DESTINO))
    print(f"\n{len(colocadas)} peças em {largura:.0f} x {fundura:.0f} mm, com {VAO:.0f} mm entre elas; "
          f"sobram {dx:.0f} mm de cada lado e {dy:.0f} mm na frente e atrás.")
    print(f"Gravado em {DESTINO.relative_to(AQUI.parent)}")


if __name__ == "__main__":
    main()
