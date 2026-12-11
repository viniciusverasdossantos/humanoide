"""Confere o caminho dos cabos do braço e escreve o relatório.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\cabos.py

Saídas:
    cad/saida/cabos.md               comprimentos, sobras, folgas e o que encosta
    docs/imagens/cabos-braco.png     o braço sem as cascas, com os cabos
"""
import sys
from dataclasses import replace
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "spec"))

from build123d import Axis, Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from humanoide import cabos, carenagem, esqueleto, render  # noqa: E402
from humanoide import parametros as P  # noqa: E402
from humanoide.perfil import perfil_antebraco, perfil_braco, perfil_gola_braco  # noqa: E402

SAIDA = AQUI / "saida"
IMAGENS = AQUI.parent / "docs" / "imagens"
MINIMO = 1.0        # mm³ a partir do qual um cruzamento conta
FALHAS = []         # pares que o núcleo de geometria não conseguiu comparar
ELOS = ["peito", "suporte do ombro", "braço", "garfo do cotovelo", "antebraço"]
SOLTOS = {"Solto, lado do ombro": "Ombro, lado", "Solto, giro do braço": "Braço, giro",
          "Solto, cotovelo (esticado)": "Cotovelo"}
# o que gira com a mão. No modelo o punho não é uma junta: aqui a mão é girada à parte
MAO = ("Palma", "Tampa da palma", "Dedos", "Polegar", "Prato do punho", "Servo da garra",
       "Servo da garra (disco)", "Servo da garra (disco de trás)", "Servo da garra (plugue)",
       "Servo do punho (disco)")
EIXO_PUNHO = Axis((0, cabos.YS, 0), (0, 0, 1))


def sem_plugue(nome):
    """Um trecho que acaba num plugue não é conferido contra a reserva do plugue."""
    return ["plugue"] if "Derivação" in nome or "plugue" in nome else []


def num(v, casas=1):
    return f"{v:.{casas}f}".replace(".", ",")


def pecas_do_braco():
    """Braço esquerdo e estrutura do peito, sem furos de parafuso, em zero."""
    esqueleto.FUROS = False
    try:
        lista = esqueleto.braco()
        peito = esqueleto.estrutura_peito()
    finally:
        esqueleto.FUROS = True
    lista.append(esqueleto.Peca("Estrutura do peito", peito, "estrutura", "braco_e", elo=0))
    return lista


def eixo(junta):
    _, ponto, direcao = esqueleto.JUNTAS_BRACO[junta]
    return Axis(ponto, direcao)


def girada(q, junta, graus):
    """A peça com uma junta do braço girada, as outras em zero."""
    if not graus or q.elo <= junta:
        return q.forma
    return q.forma.rotate(eixo(junta), graus)


def cruza(cabo, pecas, junta=None, graus=0.0, fora=()):
    """Peças que o sólido do cabo atravessa, com o volume em mm³."""
    achados = []
    cb = cabo.bounding_box()
    for q in pecas:
        if any(f in q.nome for f in fora):
            continue
        forma = q.forma if junta is None else girada(q, junta, graus)
        b = forma.bounding_box()
        if (b.min.X > cb.max.X or b.max.X < cb.min.X or b.min.Y > cb.max.Y or b.max.Y < cb.min.Y
                or b.min.Z > cb.max.Z or b.max.Z < cb.min.Z):
            continue
        try:
            comum = cabo & forma
        except ValueError:
            # o núcleo de geometria devolve um sólido nulo em alguns casos em que
            # as duas formas só se tocam: tenta na outra ordem antes de desistir
            try:
                comum = forma & cabo
            except ValueError:
                # sem o sólido comum, vale a distância: se as duas formas não
                # se tocam, não se cruzam
                if cabo.distance_to(forma) <= 0.0:
                    FALHAS.append((q.nome, graus))
                continue
        v = comum.volume if comum is not None else 0.0
        if v > MINIMO:
            achados.append((q.nome, v))
    return achados


def amostras(junta):
    a0, a1 = esqueleto.LIMITES_BRACO[junta]
    return [a0 + (a1 - a0) * i / 6 for i in range(7)]


# ------------------------------------------------------------------ estrutura
def conferir(pecas):
    linhas, problemas = [], 0
    linhas += ["## Trechos, com as juntas em zero", "",
               "| Trecho | Vai com | Comprimento | Atravessa alguma peça? |", "|---|---|---|---|"]
    formas = []
    for nome, elo, forma, comp in cabos.trechos():
        fora = sem_plugue(nome)
        achados = cruza(forma, pecas, fora=fora)
        problemas += len(achados)
        texto = "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)
        onde = "mão" if nome.startswith("Mão") else ELOS[elo]
        linhas.append(f"| {nome} | {onde} | {num(comp, 0)} mm | {texto} |")
        formas.append((nome, elo, forma))
    # trechos presos, com cada junta no curso dela: o cabo gira com a peça em
    # que está preso e não pode encostar no que fica do outro lado da junta
    varridos = {}
    for nome, elo, forma in formas:
        if "Solto" in nome or "Espiral" in nome:
            continue
        fora = sem_plugue(nome)
        for junta in range(4):
            for graus in amostras(junta)[::2]:
                cabo = forma.rotate(eixo(junta), graus) if elo > junta else forma
                outras = [q for q in pecas if (q.elo > junta) != (elo > junta)]
                for n, v in cruza(cabo, outras, junta=junta, graus=graus, fora=fora):
                    varridos.setdefault((nome, n, esqueleto.JUNTAS_BRACO[junta][0]), []).append(graus)
    problemas += len(varridos)
    linhas += ["", "## Trechos presos, com as juntas no curso", "",
               "Cada trecho preso foi girado junto com a peça dele, uma junta de cada vez, em "
               "quatro pontos do curso, e conferido contra as peças do outro lado da junta."]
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
        a0, a1 = esqueleto.LIMITES_BRACO[junta]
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


# ---------------------------------------------------------------------- punho
def conferir_punho(pecas):
    """O cabo do servo dos dedos com a mão girando no punho. O trecho solto é
    conferido contra o antebraço e contra a mão girada; o trecho preso na
    mão gira com ela e é conferido contra o antebraço."""
    mao = [q for q in pecas if q.nome in MAO]
    resto = [q for q in pecas if q.nome not in MAO and q.elo == 4]
    c = cabos.cursos_punho()
    presos = [(n, f) for n, _, f, _ in cabos.trechos_punho() if n.startswith("Mão")]
    linhas = ["", "## Punho: o cabo do servo dos dedos", "",
              "No modelo o punho não é uma junta que se mexe: aqui a mão foi girada à parte, de "
              "30 em 30°. Giro positivo: para a esquerda, visto de cima. O trecho solto é conferido "
              "esticado contra o antebraço e contra a mão girada; o trecho preso na mão gira com "
              "ela e é conferido contra o antebraço.", "",
              "| Giro da mão | Trecho solto, esticado | Atravessa alguma peça? |", "|---|---|---|"]
    problemas = 0
    for graus in sorted(c["esticado"])[::2]:
        giradas = [replace(q, forma=q.forma.rotate(EIXO_PUNHO, graus)) for q in mao]
        solto = cabos.solido_punho(graus)
        achados = cruza(solto, resto) + cruza(solto, giradas)
        for nome, forma in presos:
            achados += cruza(forma.rotate(EIXO_PUNHO, graus), resto, fora=sem_plugue(nome))
        problemas += len(achados)
        texto = "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)
        linhas.append(f"| {graus:+.0f}° | {num(c['esticado'][graus])} mm | {texto} |")
    linhas += ["", f"Cortar o trecho solto com {num(c['cortar'], 0)} mm. Com a mão no meio do giro "
               f"sobram {num(c['sobra_no_meio'], 0)} mm, que fazem um laço para cima, no vão entre o "
               "servo do punho e a tampa do antebraço. O modelo não desenha esse laço."]
    return linhas, problemas


# --------------------------------------------------------------------- cascas
def cascas_do_braco():
    """(nome, elo, perfil, sólido da prévia) das três cascas do braço."""
    perfis = {"Casca do braço": perfil_braco(), "Casca do braço, gola": perfil_gola_braco(),
              "Casca do antebraço": perfil_antebraco()}
    return [(q.nome, q.elo, perfis[q.nome], q.forma.solids()[0])
            for q in carenagem.braco() if q.nome in perfis]


def na_parede(forma, casca):
    """Pontos da superfície do cabo que ficam dentro da parede da casca: no
    milímetro de fora do contorno, num lugar em que a casca não é cortada."""
    _, _, perfil, solido = casca
    n = 0
    pontos = forma.tessellate(0.3)[0]
    # as pontas arredondadas do volume da prévia não contam: ali a casca de
    # verdade é aberta para a peça vizinha
    baixo, cima = perfil.z0 + perfil.fecho[0] + 0.5, perfil.z1 - perfil.fecho[1] - 0.5
    for v in pontos[::2]:
        if not baixo <= v.Z <= cima:
            continue
        if (perfil.contem(v.X, v.Y, v.Z) and not perfil.contem(v.X, v.Y, v.Z, folga=P.PELE_COXA)
                and solido.is_inside(Vector(v.X, v.Y, v.Z), 1e-4)):
            n += 1
    return n


def conferir_cascas(formas):
    """Cada trecho contra a parede das cascas, em zero e com a junta que
    separa o trecho da casca no curso dela."""
    cascas = cascas_do_braco()
    achados = {}
    for nome, elo, forma in formas:
        if elo == 0 or "Espiral" in nome:
            continue                      # dentro do peito e do colar, longe das cascas
        solto = cabos.VAOS.get(SOLTOS.get(nome))
        for casca in cascas:
            elo_casca = casca[1]
            if solto and elo_casca == solto[0] + 1:
                # contra a casca da peça que gira: o cabo vai para o referencial dela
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
              "A casca é tratada como uma parede de 1 mm por dentro do contorno de fora. Cada "
              "trecho foi conferido contra a casca da própria peça e contra a da peça vizinha, "
              "esta com a junta em sete pontos do curso. Onde a casca tem uma abertura, não há "
              "parede. As pontas de cada casca ficam de fora: na prévia elas são volumes fechados, "
              "e de verdade são abertas para a peça vizinha. É pela ponta de cima do antebraço que "
              "o cabo dos servos entra nele."]
    if achados:
        linhas += ["", "| Trecho | Casca | Ângulos da junta em que encosta |", "|---|---|---|"]
        linhas += [f"| {t} | {c} | {', '.join(f'{g:.0f}°' for g, _ in l)} |" for (t, c), l in achados.items()]
    else:
        linhas += ["", "Nenhum trecho entra na parede de nenhuma casca."]
    return linhas, len(achados)


def relatorio(pecas):
    e = cabos.espiral_colar()
    linhas, problemas, formas = conferir(pecas)
    linhas_punho, n = conferir_punho(pecas)
    problemas += n
    linhas_cascas, n = conferir_cascas(formas)
    problemas += n
    desc = cabos.folga_descida()
    r = ["# Cabos do braço", "",
         "Gerado por `cad/cabos.py`. Vale para o braço esquerdo; o direito é espelhado. O que "
         "está aqui é o caminho desenhado e conferido no modelo. Nada foi montado: fio de verdade "
         "tem rigidez, e só o teste com as peças impressas mostra se ele se acomoda como no desenho.",
         "", "## Fios", "",
         "- Fios soltos de silicone, e não um cabo com capa: lado a lado eles passam em frestas "
         "em que um cabo redondo não passa.",
         f"- Energia e CAN: {cabos.N_GROSSOS} fios 20 AWG, {num(cabos.FIO_GROSSO)} mm cada (estimativa).",
         f"- Servos do punho e da mão: {cabos.N_FINOS} fios 26 AWG, {num(cabos.FIO_FINO)} mm cada "
         "(estimativa).",
         f"- Os sete lado a lado medem {num(cabos.LARGURA_FITA)} mm; em duas camadas, "
         f"{num(cabos.CHATO[0])} x {num(cabos.CHATO[1])} mm; juntos e redondos, com malha, cerca de "
         f"{num(cabos.D_FEIXE)} mm.",
         "- A bitola de 20 AWG para a energia é uma escolha a conferir com a corrente dos três "
         "atuadores do braço, que os manuais não dão por atuador.", "",
         "## Frente do ombro: espiral no colar", "",
         f"- Caixa: do cubo de {num(2 * e['r_cubo'], 0)} mm até a parede de dentro do anel, de "
         f"{num(2 * e['r_parede'], 0)} mm, com {num(e['fundura'])} mm de fundura para "
         f"{num(e['largura'])} mm de fita.",
         f"- Fita: {num(e['comprimento'], 0)} mm dentro do colar, para {e['curso']:.0f}° de curso. "
         f"Enrolada no cubo ela dá {num(e['voltas_cubo'], 2)} voltas e chega ao raio de "
         f"{num(e['fora_no_cubo'])} mm; encostada na parede dá {num(e['voltas_parede'], 2)} e chega "
         f"ao raio de {num(e['dentro_na_parede'])} mm. Sobram {num(360 * e['folga_voltas'], 0)}° além do curso.",
         f"- Menor raio de curva: {num(e['r_cubo'], 0)} mm, no cubo.",
         "- A fita entra no colar por um rasgo no disco do ombro, vinda de dentro do peito, e sai "
         "por um rasgo na aba, encostada no cubo. Nos dois rasgos ela muda de direção com uma "
         "dobra a 45°, como um cabo chato.", ""]
    r += linhas
    r += linhas_punho
    r += linhas_cascas
    r += ["", "## Pontos apertados", "",
          "- **Descida ao lado do atuador de giro**: do lado do tronco, entre o atuador e a casca "
          "do braço, os fios descem lado a lado. Folga em cada ponto da largura "
          "(posição, folga): "
          + "; ".join(f"{num(x)} mm, {num(f)} mm" for x, f in desc[::2]) + ". O fio grosso tem "
          f"{num(cabos.FIO_GROSSO)} mm e o fino, {num(cabos.FIO_FINO)} mm: os finos vão no meio, "
          "onde a folga é menor.",
          f"- **Giro do braço**: embaixo do cubo do garfo os fios passam deitados, com "
          f"{num(cabos.CHATO[1])} mm de altura, entre o atuador do cotovelo, que chega a "
          f"{num(cabos.ZC + cabos.RAIO)} mm de altura, e o fundo do cubo, a "
          f"{num(cabos.Z_GB - esqueleto.ESP - esqueleto.FOLGA - esqueleto.ESP)} mm. Do lado do tronco eles sobem "
          "até o rasgo do piso por cima da reserva do plugue do cotovelo.",
          f"- **Plugue do cotovelo**: aponta {P.PLUGUE_COTOVELO:.0f}° para trás a partir de cima. "
          "Reto para cima ele ficaria no caminho dos fios do giro; mais para trás, a reserva de "
          "12 mm para o plugue e a curva do cabo sai da cotoveleira. Nesta direção ela cabe "
          "inteira, sem sobra: a medir com o atuador na mão.",
          f"- **Canaleta da cunha**: curva de {num(P.CANALETA_CUNHA[1], 0)} mm de raio no meio, "
          "fixa, para os fios soltos.",
          f"- **Punho**: quando a mão gira para a esquerda, o cabo enrolado no prato passa entre a "
          f"borda dele e a aba do piso do lado do tronco, num vão de {num(folga_aba_punho())} mm, "
          f"para fios de {num(cabos.FIO_FINO)} mm, um em cima do outro. No pescoço da mão o cabo "
          f"fica num rasgo de {num(P.RASGO_CABO_PUNHO[1])} mm de largura, {num(cabos.D_TRES)} mm "
          "para os três fios juntos.", ""]
    return r, problemas, formas


def folga_aba_punho():
    """Vão entre a borda do prato do punho e a parede de dentro da calha, do
    lado do tronco, na altura de baixo do prato, que é onde ele é menor."""
    cx, cy, ax, ay, n = perfil_antebraco().em(cabos.Z_PRATO)
    return (ay - P.PELE_COXA - P.PAREDE_ANTEBRACO) - (cy - cabos.YS) - P.PRATO_PUNHO[0] / 2


def imagem(pecas, formas):
    render.CORES_ESTUDIO["cabo"] = "#e8641a"
    render.CORES_ESTUDIO["peca_clara"] = "#aeb3ba"
    cena = []
    for q in pecas:
        if "plugue" in q.nome or q.nome == "Estrutura do peito":
            continue
        cena.append(replace(q, cor="peca_clara" if q.impressa else q.cor))
    cabo = [esqueleto.Peca(n, f, "cabo", "braco_e", elo=e) for n, e, f in formas]
    laco = cabos.tubo([cabos.PRESO_GARFO, (-33.0, cabos.YS + 12.0, cabos.ZC - 22.0),
                       (-27.0, cabos.YS + 6.0, cabos.ZC - 44.0), (-16.0, cabos.YS + 1.0, cabos.ZC - 52.0),
                       cabos.FURO_ANTEBRACO], cabos.D_SERVOS)
    cabo = [c for c in cabo if "cotovelo (esticado)" not in c.nome]
    cabo.append(esqueleto.Peca("laço do cotovelo", laco, "cabo", "braco_e"))
    ys = cabos.YS
    sem_mao = [q for q in cena + cabo if q.forma.bounding_box().max.Z > 470]
    vistas = [("do lado do tronco", sem_mao, (150, ys - 900, 660), (0, ys, 610), 1.25),
              ("de trás", sem_mao, (-900, ys - 250, 680), (0, ys, 610), 1.25),
              ("colar do ombro, sem o peito", cena + cabo, (330, ys - 420, 800), (0, 105, 712), 1.9),
              ("giro do braço, de baixo", [q for q in cena if q.elo <= 3 and "Cotovelo" not in q.nome]
               + [c for c in cabo if "cotovelo" not in c.nome.lower()],
               (120, ys - 330, 380), (0, ys, 606), 1.9)]
    fonte = ImageFont.truetype("arial.ttf", 30)
    ims = []
    for i, (titulo, lista, pos, foco, zoom) in enumerate(vistas):
        arq = IMAGENS / f"_cabos_{i}.png"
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
    tela.save(IMAGENS / "cabos-braco.png")


def main():
    pecas = pecas_do_braco()
    r, problemas, formas = relatorio(pecas)
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "cabos.md").write_text("\n".join(r) + "\n", encoding="utf-8", newline="\n")
    print(f"Relatório em {SAIDA / 'cabos.md'}; cruzamentos com peças e cascas: {problemas}.")
    if FALHAS:
        print(f"Comparações que falharam: {len(FALHAS)}: {sorted(set(FALHAS))[:12]}")
    if "--sem-imagem" not in sys.argv:
        imagem(pecas, formas)
        print("Imagem em docs/imagens/cabos-braco.png.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
