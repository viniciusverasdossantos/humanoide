"""Confere o caminho dos cabos da perna e do tronco e escreve o relatório.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\cabos_perna.py [--sem-imagem | --so-imagem]

Saídas:
    cad/saida/cabos-perna.md         comprimentos, sobras, folgas e o que encosta
    docs/imagens/cabos-perna.png     a perna sem as cascas, com os cabos
"""
import sys
from dataclasses import replace
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "spec"))

from build123d import Axis, Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from humanoide import cabos_perna as cabos  # noqa: E402
from humanoide import carenagem, esqueleto, render  # noqa: E402
from humanoide import parametros as P  # noqa: E402
from humanoide.atuadores import RS00, RS06  # noqa: E402
from humanoide.perfil import perfil_canela, perfil_coxa  # noqa: E402

SAIDA = AQUI / "saida"
IMAGENS = AQUI.parent / "docs" / "imagens"
MINIMO = 1.0        # mm³ a partir do qual um cruzamento conta
FALHAS = []         # pares que o núcleo de geometria não conseguiu comparar
ELOS = ["pelve", "elo do quadril", "suporte do giro", "coxa", "canela", "berço do tornozelo", "pé"]
JUNTAS = esqueleto.JUNTAS_PERNA
LIMITES = esqueleto.LIMITES_PERNA
SOLTOS = {"Solto, giro da coxa": "Quadril, giro", "Solto, lado do tornozelo": "Tornozelo, lado"}
# volumes fechados da prévia: a parede deles é conferida à parte, ou não é
VOLUMES = ("Casca do peito", "Cintura", "Casca das costas", "Casca da pelve", "Juntas da pelve",
           "Casca da cabeça", "Visor", "Discos da cabeça", "Casca do quadril", "Casca da coxa, em cima",
           "Casca da coxa, embaixo", "Casca da canela", "Tampa da panturrilha")


CANELA = perfil_canela()


def num(v, casas=1):
    return f"{v:.{casas}f}".replace(".", ",")


def pecas_da_perna():
    """Perna esquerda, pelve e tronco, sem furos de parafuso, em zero, com as
    cascas que são peças de verdade (as luvas das juntas e o sapato). O elo
    das peças do tronco passa a zero: aqui só contam as juntas da perna."""
    esqueleto.FUROS = False
    try:
        todas = carenagem.montar_previa()
    finally:
        esqueleto.FUROS = True
    lista, cascas = [], {}
    for q in todas:
        if q.grupo not in ("perna_e", "tronco"):
            continue
        if q.nome in VOLUMES:
            cascas[q.nome] = q
            continue
        lista.append(replace(q, elo=0) if q.grupo == "tronco" else q)
    return lista, cascas


def eixo(junta):
    _, ponto, direcao = JUNTAS[junta]
    return Axis(ponto, direcao)


def girada(q, junta, graus):
    """A peça com uma junta da perna girada, as outras em zero."""
    if not graus or q.elo <= junta:
        return q.forma
    return q.forma.rotate(eixo(junta), graus)


def cruza(cabo, pecas, junta=None, graus=0.0, fora=()):
    """Peças que o sólido do cabo atravessa, com o volume em mm³."""
    achados = []
    cb = cabo.bounding_box()
    for q in pecas:
        if q.nome in fora:
            continue
        forma = q.forma if junta is None else girada(q, junta, graus)
        b = forma.bounding_box()
        if (b.min.X > cb.max.X or b.max.X < cb.min.X or b.min.Y > cb.max.Y or b.max.Y < cb.min.Y
                or b.min.Z > cb.max.Z or b.max.Z < cb.min.Z):
            continue
        try:
            comum = cabo & forma
        except ValueError:
            try:
                comum = forma & cabo
            except ValueError:
                if cabo.distance_to(forma) <= 0.0:
                    FALHAS.append((q.nome, graus))
                continue
        v = comum.volume if comum is not None else 0.0
        if v > MINIMO:
            achados.append((q.nome, v))
    return achados


def amostras(junta, n=6):
    a0, a1 = LIMITES[junta]
    return [a0 + (a1 - a0) * i / n for i in range(n + 1)]


def fora_de(nome):
    return [cabos.PLUGUE[nome]] if nome in cabos.PLUGUE else []


# ------------------------------------------------------------------ estrutura
def conferir(pecas):
    linhas, problemas = [], 0
    linhas += ["## Trechos, com as juntas em zero", "",
               "| Trecho | Vai com | Comprimento | Atravessa alguma peça? |", "|---|---|---|---|"]
    formas, total = [], 0.0
    for nome, elo, forma, comp in cabos.trechos():
        achados = cruza(forma, pecas, fora=fora_de(nome))
        problemas += len(achados)
        texto = "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)
        linhas.append(f"| {nome} | {ELOS[elo]} | {num(comp, 0)} mm | {texto} |")
        formas.append((nome, elo, forma))
        if "Derivação" not in nome:
            total += comp
    linhas += ["", f"Do alto do canal da cintura ao último atuador, sem as derivações: "
               f"{num(total / 1000, 2)} m por perna, mais a sobra dos dois trechos soltos. Do canal ao "
               "barramento de energia, embaixo do mini PC, o caminho está em "
               "[`cabos-tronco.md`](cabos-tronco.md)."]
    # trechos presos, com cada junta no curso dela
    varridos = {}
    for nome, elo, forma in formas:
        if "Solto" in nome or "Espiral" in nome:
            continue
        for junta in range(len(JUNTAS)):
            for graus in amostras(junta)[::2]:
                cabo = forma.rotate(eixo(junta), graus) if elo > junta else forma
                outras = [q for q in pecas if (q.elo > junta) != (elo > junta)]
                for n, v in cruza(cabo, outras, junta=junta, graus=graus, fora=fora_de(nome)):
                    varridos.setdefault((nome, n, JUNTAS[junta][0]), []).append(graus)
    problemas += len(varridos)
    linhas += ["", "## Trechos presos, com as juntas no curso", "",
               "Cada trecho preso foi girado junto com a peça dele, uma junta de cada vez, em "
               "quatro pontos do curso, e conferido contra as peças do outro lado da junta. A "
               "manivela e a biela do tornozelo ficam do lado de fora da perna, longe dos cabos, e "
               "entram paradas nesta conferência."]
    if varridos:
        linhas += ["", "| Trecho | Peça | Junta | Ângulos |", "|---|---|---|---|"]
        linhas += [f"| {t} | {n} | {j} | {', '.join(f'{g:.0f}°' for g in sorted(set(gs)))} |"
                   for (t, n, j), gs in varridos.items()]
    else:
        linhas += ["", "Nenhum encosta em peça nenhuma."]
    # trechos soltos ao longo do curso
    linhas += ["", "## Trechos soltos, ao longo do curso da junta", "",
               "O trecho é conferido esticado, que é como ele fica nas pontas do curso. No meio "
               "do curso ele sobra e faz uma barriga, que o modelo não desenha.", "",
               "| Junta | Curso | Esticado: menor e maior | Cortar com | Sobra no repouso | "
               "Sobra máxima | Atravessa alguma peça? |", "|---|---|---|---|---|---|---|"]
    for nome, c in cabos.cursos().items():
        junta, _, solido, _ = cabos.VAOS[nome]
        a0, a1 = LIMITES[junta]
        achados = {}
        for graus in amostras(junta):
            for n, v in cruza(solido(graus), pecas, junta=junta, graus=graus):
                achados.setdefault(n, []).append((graus, v))
        problemas += len(achados)
        texto = "não" if not achados else "; ".join(
            f"{n} (de {min(g for g, _ in l):.0f}° a {max(g for g, _ in l):.0f}°, até "
            f"{num(max(v for _, v in l))} mm³)" for n, l in achados.items())
        linhas.append(f"| {nome} | {a0:.0f}° a {a1:.0f}° | {num(min(c['esticado'].values()), 0)} e "
                      f"{num(max(c['esticado'].values()), 0)} mm | {num(c['cortar'], 0)} mm | "
                      f"{num(c['sobra_repouso'], 0)} mm | {num(c['sobra_maxima'], 0)} mm | {texto} |")
    return linhas, problemas, formas


# --------------------------------------------------------------------- cascas
def cascas_da_perna(volumes):
    """(nome, elo, perfil, sólido da prévia, parede) das cascas da perna."""
    coxa, canela = perfil_coxa(), CANELA
    dados = [("Casca da coxa, em cima", coxa, P.PELE_COXA), ("Casca da coxa, embaixo", coxa, P.PELE_COXA),
             ("Casca da canela", canela, P.PAREDE_CANELA), ("Tampa da panturrilha", canela, P.PAREDE_CANELA)]
    return [(n, volumes[n].elo, perfil, volumes[n].forma.solids(), parede) for n, perfil, parede in dados]


def na_parede(forma, casca):
    """Pontos da superfície do cabo que ficam dentro da parede da casca, num
    lugar em que a casca não é cortada."""
    _, _, perfil, solidos, parede = casca
    n = 0
    pontos = forma.tessellate(0.3)[0]
    baixo, cima = perfil.z0 + perfil.fecho[0] + 0.5, perfil.z1 - perfil.fecho[1] - 0.5
    for v in pontos[::2]:
        if not baixo <= v.Z <= cima:
            continue
        # no rebaixo dos fios a parede da canela é mais fina
        fina = cabos.no_relevo(v.X, v.Z) if perfil is CANELA and v.Y < P.Y_QUADRIL else 0.0
        if (perfil.contem(v.X, v.Y, v.Z) and not perfil.contem(v.X, v.Y, v.Z, folga=parede - fina)
                and any(s.is_inside(Vector(v.X, v.Y, v.Z), 1e-4) for s in solidos)):
            n += 1
    return n


def conferir_cascas(formas, volumes):
    """Cada trecho contra a parede das cascas, em zero e com a junta que
    separa o trecho da casca no curso dela."""
    cascas = cascas_da_perna(volumes)
    achados = {}
    for nome, elo, forma in formas:
        if elo == 0 or "Espiral" in nome:
            continue                      # dentro da pelve e dos discos, longe das cascas
        solto = cabos.VAOS.get(SOLTOS.get(nome))
        for casca in cascas:
            elo_casca = casca[1]
            if solto and elo_casca == solto[0] + 1:
                poses = [(g, solto[2](g).rotate(eixo(solto[0]), -g)) for g in amostras(solto[0])]
            elif solto and elo_casca == solto[0]:
                poses = [(g, solto[2](g)) for g in amostras(solto[0])]
            elif solto:
                continue
            elif elo_casca == elo:
                poses = [(0.0, forma)]
            elif elo_casca == elo + 1:
                poses = [(g, forma.rotate(eixo(elo), -g)) for g in amostras(elo)]
            elif elo_casca == elo - 1:
                poses = [(g, forma.rotate(eixo(elo - 1), g)) for g in amostras(elo - 1)]
            else:
                continue
            for graus, cabo in poses:
                n = na_parede(cabo, casca)
                if n:
                    achados.setdefault((nome, casca[0]), []).append((graus, n))
    linhas = ["", "## Cabos e cascas", "",
              f"A casca da coxa é tratada como uma parede de {num(P.PELE_COXA, 0)} mm por dentro do "
              f"contorno de fora, e a da canela, de {num(P.PAREDE_CANELA)} mm. Cada trecho foi "
              "conferido contra a casca da própria peça e contra a da peça vizinha, esta com a junta "
              "em sete pontos do curso. Onde a casca tem uma abertura, não há parede. As pontas de "
              "cada casca ficam de fora: na prévia elas são volumes fechados, e de verdade são "
              "abertas para a peça vizinha. As luvas brancas das juntas e o sapato são peças de "
              "verdade no modelo e entram nas tabelas de cima. A almofada do quadril e a casca da "
              "pelve são volumes fechados na prévia e não foram conferidas."]
    if achados:
        linhas += ["", "| Trecho | Casca | Ângulos da junta em que encosta |", "|---|---|---|"]
        linhas += [f"| {t} | {c} | {', '.join(f'{g:.0f}°' for g, _ in l)} |" for (t, c), l in achados.items()]
    else:
        linhas += ["", "Nenhum trecho entra na parede de nenhuma casca."]
    return linhas, len(achados)


def relatorio(pecas, volumes):
    linhas, problemas, formas = conferir(pecas)
    linhas_cascas, n = conferir_cascas(formas, volumes)
    problemas += n
    r = ["# Cabos da perna e do tronco", "",
         "Gerado por `cad/cabos_perna.py`. Vale para a perna esquerda; a direita é espelhada. O que "
         "está aqui é o caminho desenhado e conferido no modelo. Nada foi montado: fio de verdade "
         "tem rigidez, e só o teste com as peças impressas mostra se ele se acomoda como no desenho.",
         "", "## Fios", "",
         "- Fios soltos de silicone, e não um cabo com capa: lado a lado eles passam em frestas "
         "em que um cabo redondo não passa.",
         f"- Energia: 2 fios 18 AWG, {num(cabos.FIO_ENERGIA)} mm cada. CAN: 2 fios 26 AWG, "
         f"{num(cabos.FIO_CAN)} mm cada. As duas medidas são estimativas.",
         f"- Os quatro lado a lado medem {num(cabos.LARGURA_FITA)} x {num(cabos.ESP_FITA)} mm; em duas "
         f"camadas, {num(cabos.CHATO[0])} x {num(cabos.CHATO[1])} mm; juntos e redondos, com malha, "
         f"cerca de {num(cabos.D_FEIXE)} mm.",
         "- A bitola de 18 AWG é uma escolha a conferir com a corrente dos seis atuadores da perna, "
         "que passa toda pelo trecho de cima.",
         "- Cada atuador tem um conector só. O cabo passa de atuador em atuador, e ao lado de cada "
         "plugue ele tem uma derivação: uma emenda em Y, a fazer e isolar na montagem.", "",
         "## Espirais", "",
         "Nas três juntas de eixo deitado com mais curso, a fita fica enrolada em volta do cubo da "
         f"peça movida ({num(2 * cabos.R_CUBO, 0)} mm), dentro do furo central da chapa em que o "
         "atuador é preso, como uma mola de relógio. É o arranjo do colar do ombro. O comprimento é "
         "o que deixa a mesma sobra nas duas pontas do curso.", "",
         "| Junta | Curso | Parede | Fundura | Fita | Voltas, toda no cubo | Voltas, toda na parede | "
         "Voltas em uso | Sobra em cada ponta |", "|---|---|---|---|---|---|---|---|---|"]
    for nome in cabos.ESPIRAIS:
        e = cabos.espiral(nome)
        w = sorted(abs(v) / 360.0 for v in e["enrolamento"])
        r.append(f"| {nome} | {e['curso']:.0f}° | {num(2 * e['r_parede'])} mm | {num(e['fundura'])} mm | "
                 f"{num(e['comprimento'], 0)} mm | {num(e['voltas_cubo'], 2)} | {num(e['voltas_parede'], 2)} | "
                 f"{num(w[0], 2)} a {num(w[1], 2)} | {num(e['sobra'], 0)}° |")
    r += ["", f"A fita tem {num(cabos.LARGURA_FITA)} mm de largura e o passo de uma volta para a seguinte "
          f"foi tomado como {num(cabos.PASSO_ESPIRAL)} mm. O menor raio de curva é o do cubo, "
          f"{num(cabos.R_CUBO, 0)} mm. Com o furo central aumentado para a espiral, os discos do elo do "
          f"quadril e da canela deixam de centrar no ressalto de {num(RS06.d_ressalto, 0)} mm do atuador: "
          "quem posiciona o atuador são os 8 parafusos da carcaça.", ""]
    r += linhas
    r += linhas_cascas
    r += ["", "## Pontos apertados e o que fica à vista", "",
          f"- **Atrás do atuador da frente do quadril**: a fita passa deitada entre o corpo do atuador e "
          f"a chapa de trás do elo. Entre as orelhas do atuador ({num(RS06.d_orelhas / 2, 0)} mm do eixo) e a "
          f"chapa ({num(-(P.PELVE_X[0] - esqueleto.FOLGA), 0)} mm) sobram {num(-(P.PELVE_X[0] - esqueleto.FOLGA) - RS06.d_orelhas / 2, 0)} mm "
          f"para {num(cabos.ESP_FITA)} mm de fio.",
          "- **Atuador lateral do tornozelo**: ele enche a canela. Pela frente dele sobram 2,2 mm até a "
          "parede e, do lado de dentro da perna, 2,5 mm. Os fios descem lado a lado por esse lado, "
          f"deitados na parede, que ali tem um rebaixo de {num(P.RELEVO_CANELA[4])} mm de fundura, "
          f"{num(P.RELEVO_CANELA[1] - P.RELEVO_CANELA[0], 0)} mm de largura e "
          f"{num(P.RELEVO_CANELA[3] - P.RELEVO_CANELA[2], 0)} mm de altura: o vão passa a "
          f"{num(2.5 + P.RELEVO_CANELA[4])} mm para {num(cabos.ESP_FITA)} mm de fio, e a parede fica com "
          f"{num(P.PAREDE_CANELA - P.RELEVO_CANELA[4])} mm nesse trecho. O rebaixo é um parâmetro: a casca "
          "da canela ainda é um volume fechado no modelo, e ele só entra no sólido quando a casca de "
          "verdade for desenhada.",
          f"- **Atuador da frente do tornozelo**: o sapato deixa {num(32.0 - RS00.d_corpo / 2)} mm livres em "
          f"volta dele. Os fios descem lado a lado, deitados no corpo, com {num(cabos.ESP_FITA)} mm.",
          "- **À vista**: o plugue do joelho, embaixo da tampa do atuador, do lado de dentro do joelho; os "
          "fios entre a gola da canela e o sapato, do lado de dentro do tornozelo; e a fita no corpo dos "
          "atuadores do quadril e do joelho, atrás e embaixo, onde a luva branca é aberta.",
          "- **Não conferido**: a resistência da parede da canela no rebaixo; a dobra dos fios na entrada e na "
          "saída de cada rasgo; e as presilhas que seguram os trechos presos.", ""]
    return r, problemas, formas


def imagem(pecas, formas):
    render.CORES_ESTUDIO["cabo"] = "#e8641a"
    render.CORES_ESTUDIO["peca_clara"] = "#aeb3ba"
    cena = []
    for q in pecas:
        if "plugue" in q.nome or q.grupo == "tronco" and q.nome not in ("Estrutura da pelve",):
            continue
        if q.nome.startswith(("Sapato", "Casca")):
            continue
        cena.append(replace(q, cor="peca_clara" if q.impressa else q.cor))
    cabo = [esqueleto.Peca(n, f, "cabo", "perna_e", elo=e) for n, e, f in formas]
    yq = P.Y_QUADRIL
    sem_pelve = [q for q in cena if q.nome != "Estrutura da pelve"]
    sem_atuadores = [q for q in sem_pelve if q.cor != "atuador"]
    so_pelve = [q for q in cena if q.nome == "Estrutura da pelve" or q.nome.startswith("Quadril, lado")]
    vistas = [("do lado de dentro", cena + cabo, (150, yq - 1800, 340), (0, yq, 325), 1.0),
              ("de trás", cena + cabo, (-1800, yq - 420, 400), (0, yq, 325), 1.0),
              ("pelve, de trás, sem o elo do quadril", so_pelve + [c for c in cabo if c.elo <= 1],
               (-620, -40, 640), (-46, 22, 562), 1.5),
              ("quadril, de dentro e de trás, sem a pelve", sem_pelve + cabo, (-380, yq - 560, 570), (-10, yq - 5, 478), 0.82),
              ("joelho e canela, de dentro, sem os atuadores", sem_atuadores + cabo, (200, yq - 620, 250), (0, yq, 172), 1.5)]
    fonte = ImageFont.truetype("arial.ttf", 30)
    ims = []
    for i, (titulo, lista, pos, foco, zoom) in enumerate(vistas):
        arq = IMAGENS / f"_cabos_perna_{i}.png"
        render.estudio(lista, arq, pos, foco, tamanho=(820, 1100), zoom=zoom, chao=False)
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
    tela.save(IMAGENS / "cabos-perna.png")


def main():
    pecas, volumes = pecas_da_perna()
    if "--so-imagem" in sys.argv:
        imagem(pecas, [(n, e, f) for n, e, f, _ in cabos.trechos()])
        print("Imagem em docs/imagens/cabos-perna.png.")
        return 0
    r, problemas, formas = relatorio(pecas, volumes)
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "cabos-perna.md").write_text("\n".join(r) + "\n", encoding="utf-8", newline="\n")
    print(f"Relatório em {SAIDA / 'cabos-perna.md'}; cruzamentos com peças e cascas: {problemas}.")
    if FALHAS:
        print(f"Comparações que falharam: {len(FALHAS)}: {sorted(set(FALHAS))[:12]}")
    if "--sem-imagem" not in sys.argv:
        imagem(pecas, formas)
        print("Imagem em docs/imagens/cabos-perna.png.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
