"""Prévia de forma da carenagem: imagens e modelo para abrir em CAD.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\previa.py

Saídas:
    docs/imagens/previa-vistas.png       frente, lado e costas
    docs/imagens/previa-passo.png        andando
    docs/imagens/previa-comparacao.png   imagem de referência ao lado da prévia
    cad/saida/previa-carenagem.step      esqueleto com as cascas
"""
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from gerar import IMAGENS, SAIDA, exportar_montagem  # noqa: E402
from humanoide import carenagem, esqueleto, render  # noqa: E402
from humanoide import parametros as P  # noqa: E402

FOCO = (0, 0, 455)
PASSO = ((0, -28, 0, 22, 4, 0), (0, 18, 0, 10, -6, 0))     # perna esquerda, perna direita
BRACOS_PASSO = ((18, 4, 0, 12), (-18, 4, 0, 25))           # braço esquerdo, braço direito


def lado_a_lado(arquivos, destino, legendas=None):
    imagens = [Image.open(a).convert("RGB") for a in arquivos]
    altura = min(i.height for i in imagens)
    imagens = [i.resize((round(i.width * altura / i.height), altura), Image.LANCZOS)
               for i in imagens]
    faixa = 54 if legendas else 0
    tela = Image.new("RGB", (sum(i.width for i in imagens), altura + faixa), "white")
    x = 0
    for n, i in enumerate(imagens):
        tela.paste(i, (x, 0))
        if legendas:
            try:
                fonte = ImageFont.truetype("arial.ttf", 26)
            except OSError:
                fonte = ImageFont.load_default()
            ImageDraw.Draw(tela).text((x + i.width / 2, altura + faixa / 2), legendas[n],
                                      fill="#222222", font=fonte, anchor="mm")
        x += i.width
    tela.save(destino)


def main():
    t0 = time.time()
    SAIDA.mkdir(exist_ok=True)
    IMAGENS.mkdir(parents=True, exist_ok=True)
    print("Montando a prévia da carenagem...")
    zero = carenagem.montar_previa()
    pecas = esqueleto.posar(zero)          # em pé, braços em repouso
    mn, mx = esqueleto.caixa_total(pecas)
    print(f"Altura {mx.Z - mn.Z:.0f} mm, largura {mx.Y - mn.Y:.0f} mm, "
          f"profundidade {mx.X - mn.X:.0f} mm.")
    exportar_montagem(pecas, SAIDA / "previa-carenagem.step", "humanoide-90cm-previa")

    print("Gerando imagens...")
    temporarios = []

    def foto(nome, lista, posicao, **opcoes):
        arquivo = IMAGENS / f"_{nome}.png"
        render.estudio(lista, arquivo, posicao, FOCO, **opcoes)
        temporarios.append(arquivo)
        return arquivo

    vistas = [foto("frente", pecas, (2350, 1000, 700)),
              foto("lado", pecas, (0, 2600, 560)),
              foto("costas", pecas, (-2350, 1000, 700))]
    lado_a_lado(vistas, IMAGENS / "previa-vistas.png")

    andando = esqueleto.posar(zero, *PASSO, *BRACOS_PASSO)
    render.estudio(andando, IMAGENS / "previa-passo.png", (1500, 2200, 620), FOCO)

    referencia = P.RAIZ / "docs" / "referencia" / "visual-alvo.png"
    comparar = foto("comparar", pecas, (2400, -900, 780), tamanho=(1130, 1500), zoom=0.98)
    lado_a_lado([referencia, comparar], IMAGENS / "previa-comparacao.png",
                ["Referência (arte conceitual)", "Prévia em CAD, com as medidas reais"])
    for arquivo in temporarios:
        arquivo.unlink()
    print(f"Pronto em {time.time() - t0:.0f} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
