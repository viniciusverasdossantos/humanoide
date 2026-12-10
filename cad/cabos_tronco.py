"""Confere o caminho dos cabos dentro do tronco e escreve o relatório.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\cabos_tronco.py [--sem-imagem | --so-imagem]

Saídas:
    cad/saida/cabos-tronco.md        comprimentos, vãos, reservas e o que encosta
    docs/imagens/cabos-tronco.png    o tronco sem as cascas, com os cabos
"""
import sys
from dataclasses import replace
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "spec"))

from build123d import Plane, Vector, mirror  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from humanoide import cabos_tronco as cabos  # noqa: E402
from humanoide import carenagem, esqueleto, render  # noqa: E402
from humanoide import parametros as P  # noqa: E402

SAIDA = AQUI / "saida"
IMAGENS = AQUI.parent / "docs" / "imagens"
MINIMO = 1.0        # mm³ a partir do qual um cruzamento conta
FALHAS = []         # pares que o núcleo de geometria não conseguiu comparar
PAREDE_CASCA = 2.0  # parede suposta para as cascas brancas, que ainda são volumes fechados
RESERVAS = tuple(cabos.RESERVAS)
# volumes fechados da prévia, que envolvem o tronco
VOLUMES = ("Casca do peito", "Cintura", "Casca das costas")
# o que se sabe das placas que vão nas reservas (mm) e de onde veio a medida
PLACAS = [
    ("Adaptador dos servos, Waveshare Bus Servo Adapter (A)", "42 x 33", "página do fabricante; a altura não é dada"),
    ("Placa de separação XT30(2+2) da Seeed", "30 x 20 x 9", "página da loja"),
    ("Adaptador USB para CAN da RobStride", "não informada", "a página da loja dá só o peso, cerca de 10 g"),
    ("Adaptador USB para CAN do tipo CANable", "não informada", "depende do modelo comprado"),
    ("Conversor de 36 V para 12 V", "não escolhido", "decide o que sobra da reserva do centro"),
    ("Concentrador USB", "não escolhido", "ver a nota das portas USB"),
]


def num(v, casas=1):
    return f"{v:.{casas}f}".replace(".", ",")


def pecas_do_tronco():
    """Tronco e ombro esquerdo, sem furos de parafuso, em zero: (peças, volumes
    fechados das cascas, peças do ombro direito, só para a imagem)."""
    esqueleto.FUROS = False
    try:
        todas = carenagem.montar_previa()
    finally:
        esqueleto.FUROS = True
    lista, volumes, direita = [], {}, []
    for q in todas:
        if q.nome in VOLUMES:
            volumes[q.nome] = q
        elif q.cor in ("casca", "borracha", "visor") or q.nome.startswith(("Casca", "Juntas", "Discos")):
            continue
        elif q.grupo == "tronco" or q.grupo == "braco_e" and q.elo <= 1:
            lista.append(q)
        elif q.grupo == "braco_d" and q.elo == 0:
            direita.append(q)
    return lista + cabos.reservas(), volumes, direita


def cruza(cabo, pecas, fora=()):
    """Peças que o sólido atravessa, com o volume em mm³."""
    achados = []
    cb = cabo.bounding_box()
    for q in pecas:
        if q.nome in fora:
            continue
        b = q.forma.bounding_box()
        if (b.min.X > cb.max.X or b.max.X < cb.min.X or b.min.Y > cb.max.Y or b.max.Y < cb.min.Y
                or b.min.Z > cb.max.Z or b.max.Z < cb.min.Z):
            continue
        try:
            comum = cabo & q.forma
        except ValueError:
            try:
                comum = q.forma & cabo
            except ValueError:
                if cabo.distance_to(q.forma) <= 0.0:
                    FALHAS.append(q.nome)
                continue
        v = comum.volume if comum is not None else 0.0
        if v > MINIMO:
            achados.append((q.nome, v))
    return achados


def dentro_das_cascas(forma, volumes, nomes, x_max=None):
    """Quantos pontos da superfície do sólido ficam fora de todos os volumes
    das cascas dadas. Com x_max, só contam os pontos atrás desse plano."""
    solidos = [s for n in nomes for s in volumes[n].forma.solids()]
    caixas = [s.bounding_box() for s in solidos]
    fora = total = 0
    for v in forma.tessellate(0.4)[0]:
        if x_max is not None and v.X > x_max:
            continue
        total += 1
        p = Vector(v.X, v.Y, v.Z)
        if not any(b.min.X <= v.X <= b.max.X and b.min.Y <= v.Y <= b.max.Y and b.min.Z <= v.Z <= b.max.Z
                   and s.is_inside(p, 1e-4) for s, b in zip(solidos, caixas)):
            fora += 1
    return fora, total


def crescida(caixa, folga):
    """A caixa (x, y, z) com a folga somada para todos os lados, como sólido."""
    (x0, x1), (y0, y1), (z0, z1) = caixa
    return esqueleto.caixa((x0 - folga, x1 + folga), (y0 - folga, y1 + folga), (z0 - folga, z1 + folga))


def conferir(pecas, volumes):
    linhas, problemas = [], 0
    duras = [q for q in pecas if q.nome not in RESERVAS]
    # ---- trechos
    linhas += ["## Trechos", "", "| Trecho | Lado | O que passa | Comprimento | Atravessa alguma peça? |",
               "|---|---|---|---|---|"]
    passa = {n: t.replace(".", ",") for n, t in cabos.fios()}
    formas = []
    for nome, lado, forma, comp in cabos.trechos():
        fora = [cabos.PLUGUE[nome]] if nome in cabos.PLUGUE else []
        achados = cruza(forma, pecas, fora=fora)
        problemas += len(achados)
        texto = "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)
        linhas.append(f"| {nome} | {lado} | {passa[nome]} | {num(comp, 0)} mm | {texto} |")
        formas.append((nome, lado, forma))
    linhas += ["", "Cada trecho foi conferido contra a estrutura, os atuadores, a bateria, o mini PC, as "
               "reservas de espaço e as reservas dos plugues. O rabicho do atuador do ombro só não é "
               "conferido contra a reserva do próprio plugue, onde ele começa. Cabo contra cabo não é "
               "conferido: eles se encostam."]
    # ---- cabos dentro da casca das costas
    fora_total = 0
    detalhes = []
    for nome, lado, forma, comp in cabos.trechos(folga=PAREDE_CASCA):
        if nome not in cabos.NAS_COSTAS:
            continue
        fora, total = dentro_das_cascas(forma, volumes, VOLUMES, x_max=P.MINI_PC_X)
        fora_total += fora
        detalhes.append(f"{nome}: {fora} de {total} pontos fora")
    problemas += 1 if fora_total else 0
    linhas += ["", "## Cabos por dentro da casca das costas", "",
               f"As cascas brancas ainda são volumes fechados no modelo. Os trechos que ficam atrás da "
               f"chapa das costas foram engrossados em {num(PAREDE_CASCA, 0)} mm para todos os lados, o "
               "tanto suposto para a parede da casca, e cada ponto da superfície deles foi conferido: "
               "tem de cair dentro do volume da casca das costas, da do peito ou da faixa da cintura.", ""]
    linhas += [("Todos os pontos caem dentro." if not fora_total else "Há pontos fora: ") + ""]
    linhas += [f"- {d}" for d in detalhes]
    # ---- reservas
    linhas += ["", "## Reservas de espaço", "",
               "São caixas que só existem nesta conferência, e não peças do modelo: as placas ainda não "
               "foram escolhidas. Cada reserva é conferida contra a estrutura, os atuadores, a bateria e "
               "o mini PC, e tem de caber dentro da casca com a sobra indicada. Os cabos não passam por "
               "dentro delas.",
               "", "| Reserva | Medida (x, y, z) | Volume | Atravessa alguma peça? | Cabe dentro da casca? |",
               "|---|---|---|---|---|"]
    for nome, (caixa, cascas, folga) in cabos.RESERVAS.items():
        q = next(q for q in pecas if q.nome == nome)
        achados = cruza(q.forma, duras)
        fora, total = dentro_das_cascas(crescida(caixa, folga), volumes, cascas)
        problemas += len(achados) + (1 if fora else 0)
        (x0, x1), (y0, y1), (z0, z1) = caixa
        texto = "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)
        cabe = f"sim, com {num(folga, 0)} mm de sobra" if not fora else f"não: {fora} de {total} pontos fora"
        linhas.append(f"| {nome} | {num(x1 - x0, 0)} x {num(y1 - y0, 0)} x {num(z1 - z0, 0)} mm | "
                      f"{num((x1 - x0) * (y1 - y0) * (z1 - z0) / 1000, 0)} cm³ | {texto} | {cabe} |")
    return linhas, problemas, formas


def relatorio(pecas, volumes):
    linhas, problemas, formas = conferir(pecas, volumes)
    meia, alto = P.JANELA_TAMPA_TRAS
    ya, yb, za, zb = P.JANELA_COSTAS
    (bx0, bx1), (by0, by1), (bz0, bz1) = P.BARRAMENTO
    (fx0, fx1), (fy0, fy1), (fz0, fz1) = P.RESERVA_FUSIVEL
    (cx0, cx1), (cy0, cy1), (cz0, cz1) = P.RESERVA_CHAVE
    r = ["# Cabos do tronco", "",
         "Gerado por `cad/cabos_tronco.py`. Vale para o lado esquerdo; o direito é espelhado, e os cabos "
         "da bateria existem uma vez só. O que está aqui é o caminho desenhado e conferido no modelo. "
         "Nada foi montado, e as placas que entram nas reservas ainda não foram compradas nem medidas.",
         "", "## Onde fica cada coisa", "",
         f"- **Barramento de energia**: embaixo do mini PC, dentro da casca das costas, numa reserva de "
         f"{num(bx1 - bx0, 0)} x {num(by1 - by0, 0)} x {num(bz1 - bz0, 0)} mm. É onde o canal da tampa "
         "de trás da cintura chega: a bateria e as duas pernas ficam a poucos centímetros dele. Com "
         f"{num(bz1 - bz0, 0)} mm de altura, cabem ali duas barras chatas com os fios soldados ou "
         "aparafusados deitados. O fusível e a tomada da chave de laço ficam nas baias ao lado do "
         "mini PC.",
         f"- **Janela da tampa de trás da cintura**: {num(2 * meia, 0)} x {num(alto, 0)} mm, no alto da "
         "tampa. Os cabos das pernas saem do canal para trás por ela, e os da bateria saem ao lado. Sem "
         f"ela o canal acabava fechado, 2 mm abaixo do mini PC, e entre o mini PC e a bateria só há "
         f"{num(P.BATERIA_X[0] - P.MINI_PC_X, 0)} mm: os cabos não tinham por onde subir.",
         f"- **Janelas da chapa das costas**: uma de cada lado, de {num(yb - ya, 0)} x {num(zb - za, 0)} mm, "
         f"a {num(ya - P.MINI_PC[1] / 2, 0)} mm da borda do mini PC. Por elas os cabos passam da casca das "
         "costas para dentro do peito. Um plugue USB-A com capa, de cerca de 16 x 8 mm, passa pela "
         "janela; logo depois dela vem o corredor de 8 mm atrás do atuador do ombro, onde ele passa justo. "
         "Isso não foi conferido no modelo.",
         "- **Adaptadores e conversor**: atrás da tampa da frente do peito, em duas reservas: um bloco no "
         "centro, à frente do servo do pescoço, e uma faixa de um ombro ao outro, à frente dos atuadores. "
         "Tirando a tampa da frente, tudo fica à mão. Para tirar um atuador do ombro, as placas saem "
         "antes.",
         "- **Emenda do braço**: atrás da tampa da frente, na ponta de dentro do atuador do ombro. Ali se "
         "encontram a fita do braço, o rabicho do atuador da frente do ombro e o feixe que vem do "
         "barramento. O par de CAN e os fios dos servos seguem dali para os adaptadores, ao lado.",
         "", "## Fios", "",
         f"- Bateria ao barramento: 2 fios 14 AWG de silicone, {num(cabos.FIO_BATERIA)} mm cada (estimativa).",
         f"- Barramento ao peito, de cada lado: 2 fios 20 AWG para a energia do braço e 2 de 26 AWG para o "
         f"CAN da perna; juntos, cerca de {num(cabos.D_TRONCO)} mm (estimativa).",
         "- Braço e perna: os mesmos fios dos relatórios [`cabos.md`](cabos.md) e "
         "[`cabos-perna.md`](cabos-perna.md).",
         "- Não desenhados: os cabos USB do mini PC até os adaptadores, o cabo de 12 V do conversor até o "
         "mini PC, os dois fios de 36 V do barramento até o conversor e os fios finos dos adaptadores até "
         "a emenda. Vão pelas mesmas janelas, pelo mesmo corredor e pelo mesmo vão, empilhados na altura. "
         "Quantos cabem não foi contado: depende de quantos cabos USB sobem, e isso depende do "
         "concentrador USB (seção das reservas).",
         ""]
    r += linhas
    r += ["", "## Vãos do caminho", "", "| Onde | Vão | O que passa |", "|---|---|---|"]
    for onde, vao, passa in cabos.folgas():
        r.append(f"| {onde} | {num(vao)} mm | {'folga' if passa is None else 'cabo de ' + num(passa) + ' mm'} |")
    r += ["", "## O que cabe nas reservas", "",
          "| Placa | Medida | De onde vem a medida |", "|---|---|---|"]
    r += [f"| {n} | {m} | {f} |" for n, m, f in PLACAS]
    r += ["",
          "- **Portas USB**: o desenho pede nove ligações USB no mini PC (4 adaptadores CAN, o dos servos, a "
          "central inercial, a câmera, o microfone e o alto-falante). Um mini PC deste tamanho não tem "
          "nove portas: entra um concentrador USB, ou um adaptador CAN de mais de um canal. Não está na "
          "lista de materiais.",
          "- **Fusível**: fica de pé na baia do lado esquerdo do mini PC, dentro da casca das costas, numa "
          f"reserva de {num(fx1 - fx0, 0)} x {num(fy1 - fy0, 0)} x {num(fz1 - fz0, 0)} mm. O positivo da "
          "bateria vai do barramento até ele e volta. O desenho pede 40 A; a bateria é de 42 V cheia, e o "
          "fusível tem de ser para essa tensão. Dos que achei: o de lâmina comum é para 32 V; o de lâmina "
          "de 80 V só vai até 30 A; servem o MAXI de 58 V e o MIDI de 70 V, de 40 A. O MIDI de 32 V mede "
          "41 x 12 x 8 mm; a medida dos outros dois não achei.",
          "- **Chave de laço**: é a parada de emergência e a ligação com pré-carga. Uma tomada de painel "
          "XT90 fica presa por fora da casca das costas, do lado direito, num ressalto plano de "
          f"{num(P.CHAVE_FLANGE[1] + 3, 0)} x {num(P.CHAVE_FLANGE[2] + 3, 0)} mm, e nela encaixa uma chave "
          "XT90-S com um laço de fio. O positivo dos motores vai do barramento à tomada e volta: tirar a "
          "chave abre o circuito dos motores, e o computador continua ligado. Ao pôr a chave de volta, o "
          "resistor de dentro do XT90-S faz a pré-carga. O corpo da tomada, do flange para dentro, ocupa "
          f"uma reserva de {num(cx1 - cx0, 0)} x {num(cy1 - cy0, 0)} x {num(cz1 - cz0, 0)} mm na baia do "
          "lado direito do mini PC. A chave encaixada, com a alça, vai até "
          f"{num(-P.CHAVE_LACO[0] + P.CHAVE_FLANGE[0] + P.CHAVE_FORA + P.CHAVE_ALCA[0] + P.CHAVE_ALCA[1] / 2 + P.MINI_PC_X - P.MINI_PC[0] - 7, 0)}"
          " mm para trás do ponto mais saliente da casca das costas.",
          "- **O que a chave de laço não garante**: as medidas da tomada são estimativa. Só achei "
          "42 x 25,3 x 19 mm para a tomada de painel, numa loja, sem dizer qual medida é qual, e não achei "
          "a folha de dados do fabricante. O conector não é feito para abrir com carga: puxar a chave com "
          "os motores puxando corrente faz faísca nos contatos e os gasta. O barramento passa a ter três "
          "barras, o negativo, o positivo que vem do fusível e alimenta o conversor, e o positivo dos "
          "motores, depois da chave; a reserva dele não foi redesenhada.",
          "", "## O que não foi desenhado nem conferido", "",
          "- A fixação do barramento, do mini PC e das placas, e as presilhas dos cabos.",
          "- A saída dos cabos na bateria: o desenho supõe que eles saem pela face de trás, no alto. Pedir "
          "ao fornecedor junto com a medida do pacote.",
          "- O lado em que ficam as portas do mini PC. O feixe sobe rente à chapa das costas, ao lado dele; "
          "se as portas ficarem nesse canto, o feixe muda de lugar dentro da casca.",
          "- Os cabos da cabeça estão em [`cabos-cabeca.md`](cabos-cabeca.md): chegam em cima do mini PC, "
          "pelo meio. Dali até as portas dele o caminho não foi desenhado.",
          "- A central inercial, que o desenho põe na pelve e ainda não tem lugar.",
          "- As cascas brancas: a das costas e a do peito são volumes fechados, e a parede delas entrou "
          f"como {num(PAREDE_CASCA, 0)} mm supostos.", ""]
    return r, problemas, formas


def imagem(pecas, formas, direita):
    render.CORES_ESTUDIO["cabo"] = "#e8641a"
    render.CORES_ESTUDIO["peca_clara"] = "#aeb3ba"
    render.CORES_ESTUDIO["reserva"] = "#7fb2e5"
    g = "tronco"
    cabo = []
    for nome, lado, forma in formas:
        cabo.append(esqueleto.Peca(nome, forma, "cabo", g))
        if lado == "esq.":
            cabo.append(esqueleto.Peca(nome + " (dir.)", mirror(forma, about=Plane.XZ), "cabo", g))
    base = ("Estrutura do peito", "Estrutura da pelve", "Tampa de trás da cintura", "Tampa da bateria",
            "Bateria 10S", "Mini PC", "Servo do pescoço, giro", "Ombro, frente (esq.)", "Ombro, frente (dir.)",
            "Pescoço") + RESERVAS
    cena = []
    for q in pecas + direita:
        if q.nome not in base:
            continue
        cor = "reserva" if q.nome in RESERVAS else ("peca_clara" if q.impressa else q.cor)
        cena.append(replace(q, cor=cor))

    def sem(*nomes):
        return [q for q in cena if not q.nome.startswith(nomes)] + cabo

    vistas = [("de trás, sem a casca das costas", sem("Reserva"), (-900, 260, 830), (-40, 0, 690), 1.25),
              ("de trás, sem o mini PC", sem("Reserva", "Mini PC"), (-900, 260, 830), (-40, 0, 690), 1.25),
              ("de frente, sem a tampa da frente do peito", sem("Tampa da bateria"), (900, 250, 900), (10, 0, 705), 1.35),
              ("de frente, sem as reservas", sem("Reserva", "Tampa da bateria"), (900, 250, 900), (10, 0, 705), 1.35)]
    fonte = ImageFont.truetype("arial.ttf", 30)
    ims = []
    for i, (titulo, lista, pos, foco, zoom) in enumerate(vistas):
        arq = IMAGENS / f"_cabos_tronco_{i}.png"
        render.estudio(lista, arq, pos, foco, tamanho=(1000, 1100), zoom=zoom, chao=False)
        im = Image.open(arq).convert("RGB")
        desenho = ImageDraw.Draw(im)
        desenho.rectangle((0, 0, im.width, 58), fill="white")
        desenho.text((18, 14), titulo, fill="#20242b", font=fonte)
        ims.append(im)
        arq.unlink()
    tela = Image.new("RGB", (sum(i.width for i in ims), ims[0].height), "white")
    x = 0
    for im in ims:
        tela.paste(im, (x, 0))
        x += im.width
    tela.save(IMAGENS / "cabos-tronco.png")


def main():
    pecas, volumes, direita = pecas_do_tronco()
    if "--so-imagem" in sys.argv:
        imagem(pecas, [(n, l, f) for n, l, f, _ in cabos.trechos()], direita)
        print("Imagem em docs/imagens/cabos-tronco.png.")
        return 0
    r, problemas, formas = relatorio(pecas, volumes)
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "cabos-tronco.md").write_text("\n".join(r) + "\n", encoding="utf-8", newline="\n")
    print(f"Relatório em {SAIDA / 'cabos-tronco.md'}; problemas: {problemas}.")
    if FALHAS:
        print(f"Comparações que falharam: {len(FALHAS)}: {sorted(set(FALHAS))[:12]}")
    if "--sem-imagem" not in sys.argv:
        imagem(pecas, formas, direita)
        print("Imagem em docs/imagens/cabos-tronco.png.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
