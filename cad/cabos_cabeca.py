"""Confere o caminho dos cabos da cabeça e escreve o relatório.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\cabos_cabeca.py [--sem-imagem | --so-imagem]

Saídas:
    cad/saida/cabos-cabeca.md        comprimentos, sobras e o que encosta
    docs/imagens/cabos-cabeca.png    o pescoço e a cabeça sem as cascas, com os cabos
"""
import sys
from dataclasses import replace
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "spec"))

from build123d import Pos, Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from humanoide import cabos_cabeca as cabos  # noqa: E402
from humanoide import carenagem, esqueleto, render  # noqa: E402
from humanoide import parametros as P  # noqa: E402
from humanoide.cabos import comprimento  # noqa: E402
from humanoide.cabos_perna import tubo  # noqa: E402

SAIDA = AQUI / "saida"
IMAGENS = AQUI.parent / "docs" / "imagens"
MINIMO = 1.0        # mm³ a partir do qual um cruzamento conta
FALHAS = []         # pares que o núcleo de geometria não conseguiu comparar
PAREDE_CASCA = 2.0  # parede suposta para as cascas brancas, que ainda são volumes fechados
SOBRA = 3.0         # o trecho solto é cortado este tanto mais comprido que o maior caminho
VOLUMES = ("Casca do peito", "Cintura", "Casca das costas")     # volumes fechados da prévia
OCAS = ("Casca da cabeça", "Visor")                             # entram ocas, com a parede


def num(v, casas=1):
    return f"{v:.{casas}f}".replace(".", ",")


def grau(v):
    return f"{v:+.0f}°".replace("+0°", "0°").replace("-0°", "0°")


def pecas_do_tronco():
    """Tronco, pescoço e cabeça, sem furos de parafuso, em zero: (peças, volumes
    fechados das cascas). A casca da cabeça e o visor entram ocos."""
    esqueleto.FUROS = False
    try:
        todas = carenagem.montar_previa()
    finally:
        esqueleto.FUROS = True
    miolo = Pos(*esqueleto.centro_da_cabeca()) * esqueleto.ovo(P.PAREDE_CABECA)
    lista, volumes = [], {}
    for q in todas:
        if q.grupo != "tronco":
            continue
        if q.nome in VOLUMES:
            volumes[q.nome] = q
        elif q.nome in OCAS:
            lista.append(replace(q, forma=q.forma - miolo))
        elif q.nome.startswith(("Casca", "Juntas", "Pelve", "Tronco")):
            continue
        else:
            lista.append(q)
    return lista, volumes


_POSTAS = {}


def peca_posta(q, giro, inclina):
    """A peça nessa pose; guarda o resultado, que é pedido muitas vezes."""
    chave = (q.nome, giro if q.elo >= 1 else 0.0, inclina if q.elo == 2 else 0.0)
    if chave not in _POSTAS:
        _POSTAS[chave] = posta(q.forma, q.elo, giro, inclina)
    return _POSTAS[chave]


def posta(forma, corpo, giro, inclina):
    """A forma de um corpo com o pescoço virado e a cabeça inclinada."""
    if corpo == 2 and inclina:
        forma = forma.rotate(cabos.EIXO_INCLINA, inclina)
    if corpo >= 1 and giro:
        forma = forma.rotate(cabos.EIXO_GIRO, giro)
    return forma


def cruza(cabo, pecas, giro=0.0, inclina=0.0, corpos=(0, 1, 2)):
    """Peças que o cabo atravessa nessa pose, com o volume em mm³."""
    achados = []
    cb = cabo.bounding_box()
    for q in pecas:
        if q.elo not in corpos:
            continue
        forma = peca_posta(q, giro, inclina)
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
                    FALHAS.append(q.nome)
                continue
        v = comum.volume if comum is not None else 0.0
        if v > MINIMO:
            achados.append((q.nome, v))
    return achados


def dentro_das_cascas(forma, volumes, x_max):
    """Quantos pontos da superfície do sólido, atrás do plano x_max, ficam
    fora de todos os volumes das cascas."""
    solidos = [s for n in VOLUMES for s in volumes[n].forma.solids()]
    caixas = [s.bounding_box() for s in solidos]
    fora = total = 0
    for v in forma.tessellate(0.4)[0]:
        if v.X > x_max:
            continue
        total += 1
        p = Vector(v.X, v.Y, v.Z)
        if not any(b.min.X <= v.X <= b.max.X and b.min.Y <= v.Y <= b.max.Y and b.min.Z <= v.Z <= b.max.Z
                   and s.is_inside(p, 1e-4) for s, b in zip(solidos, caixas)):
            fora += 1
    return fora, total


def texto(achados):
    return "não" if not achados else "; ".join(f"{n} ({num(v)} mm³)" for n, v in achados)


def conferir(pecas, volumes):
    linhas, problemas, formas = [], 0, []
    # ---- trechos presos
    linhas += ["## Trechos presos", "", "| Trecho | Preso em | Comprimento | Atravessa alguma peça? |",
               "|---|---|---|---|"]
    onde = {0: "tronco", 1: "pescoço", 2: "cabeça"}
    for nome, corpo, forma, comp in cabos.presos():
        # um trecho preso não muda de lugar em relação ao corpo dele: basta a
        # pose reta contra o próprio corpo, e as poses extremas contra os outros
        # um trecho que acaba num plugue não é conferido contra a reserva do plugue
        alvo = [q for q in pecas if "(plugue)" not in q.nome] if "plugue" in nome else pecas
        achados = cruza(forma, alvo, corpos=(corpo,))
        for giro in cabos.GIROS:
            for inclina in cabos.INCLINACOES:
                cabo = posta(forma, corpo, giro, inclina)
                for n, v in cruza(cabo, alvo, giro, inclina, corpos=tuple({0, 1, 2} - {corpo})):
                    achados.append((f"{n}, com giro de {grau(giro)} e inclinação de {grau(inclina)}", v))
        problemas += len(achados)
        linhas.append(f"| {nome} | {onde[corpo]} | {num(comp, 0)} mm | {texto(achados)} |")
        formas.append((nome, corpo, forma))
    linhas += ["", "Cada trecho preso foi conferido contra as peças do corpo em que está preso e, com o "
               "pescoço virado 70° para cada lado e a cabeça inclinada 30° para cima e para baixo, contra "
               "as dos outros dois corpos. A casca da cabeça e o visor entram ocos, com 2 mm de parede."]
    # ---- trechos soltos
    linhas += ["", "## Trechos soltos", "",
               "| Trecho | Junta | Ângulo | Caminho | Atravessa alguma peça? |", "|---|---|---|---|---|"]
    resumo = []
    for nome, junta, pontos, d, angulos in cabos.soltos():
        comps = {}
        for a in angulos:
            pts = pontos(a)
            comps[a] = comprimento(pts)
            cabo = tubo(pts, d)
            if junta == "inclina":
                # as duas pontas giram juntas com o pescoço: o giro não muda nada aqui
                achados = cruza(cabo, pecas, 0.0, a, corpos=(1, 2))
                outras = [(0.0, a)]
            else:
                achados, outras = [], [(a, i) for i in cabos.INCLINACOES]
                for i in cabos.INCLINACOES:
                    for n, v in cruza(cabo, pecas, a, i):
                        achados.append((n + (f", com a cabeça inclinada {grau(i)}" if i else ""), v))
            problemas += len(achados)
            linhas.append(f"| {nome} | {'inclinação' if junta == 'inclina' else 'giro'} | {grau(a)} | "
                          f"{num(comps[a])} mm | {texto(achados)} |")
            if a == 0.0 or a == max(angulos):
                formas.append((f"{nome}, {grau(a)}", (junta, a), cabo))
        resumo.append((nome, min(comps.values()), max(comps.values()), comps[0.0]))
    linhas += ["", "O caminho é uma linha quebrada, de ponto a ponto: com o pescoço virado, o cabo dá a volta "
               "na coluna a 0,5 mm dela. O cabo de verdade faz curvas, e fica um pouco mais curto que isso.",
               "", "| Trecho | Menor caminho | Maior caminho | Cortar com | Sobra com tudo reto |",
               "|---|---|---|---|---|"]
    for nome, menor, maior, reto in resumo:
        linhas.append(f"| {nome} | {num(menor)} mm | {num(maior)} mm | {num(maior + SOBRA, 0)} mm | "
                      f"{num(maior + SOBRA - reto)} mm |")
    # ---- a fita por dentro das cascas
    fora, total = dentro_das_cascas(cabos.fita(PAREDE_CASCA), volumes, P.RASGO_NUCA[0])
    problemas += 1 if fora else 0
    linhas += ["", "## Por dentro das cascas", "",
               f"As cascas brancas ainda são volumes fechados no modelo. O trecho de dentro do peito foi "
               f"engrossado em {num(PAREDE_CASCA, 0)} mm para todos os lados, o tanto suposto para a parede "
               "da casca, e cada ponto da superfície dele, do rasgo da parede de cima para trás, tem de cair "
               "dentro do volume da casca do peito ou da casca das costas: "
               + ("todos caem." if not fora else f"{fora} de {total} pontos caem fora.")]
    return linhas, problemas, formas


def folgas():
    """Vãos apertados do caminho, calculados das medidas: (onde, vão, o que passa)."""
    largura, espessura = cabos.FITA
    z_fita = cabos.PRESILHA[2]
    meia_canal = P.CANAL_PESCOCO[0]
    fundo = (P.RAIO_PESCOCO + 1.0) - esqueleto.STS3215.largura / 2
    r_guia = P.GUIA_CABECA[0]
    z_servo = esqueleto.servo_inclinacao()[2][1] - P.Z_INCLINA
    varre = (esqueleto.STS3215.largura ** 2 / 4 + z_servo ** 2) ** 0.5
    return [
        ("Canal e túnel atrás do pescoço: largura", meia_canal, cabos.D_PESCOCO),
        ("Canal e túnel atrás do pescoço: fundura", fundo, cabos.D_PESCOCO),
        ("Do canto do servo de inclinação, quando a cabeça inclina, ao cabo deitado na guia",
         r_guia - cabos.D_CABECA - varre, None),
        ("Abertura da casca do peito atrás do pescoço: largura", 2 * P.ABERTURA_NUCA[2], cabos.D_PESCOCO),
        ("Entre o servo de giro e a face de fora da casca do peito, onde a fita passa",
         esqueleto.Z_ALTO_PEITO - cabos.Z_SERVO, espessura),
        ("Rasgo da parede de cima do peito: largura", 2 * P.RASGO_NUCA[2], largura),
        ("Da fita ao alto do mini PC", cabos.FITA_XZ[-1][1] - espessura / 2 - (P.MINI_PC_Z + P.MINI_PC[2]), None),
        ("Da fita ao servo de giro", z_fita - espessura / 2 - cabos.Z_SERVO, None),
        ("Da reserva do plugue do servo de inclinação à chapa da direita da cabeça",
         cabos.folga_plugue_inclinacao(), None),
    ]


def relatorio(pecas, volumes):
    linhas, problemas, formas = conferir(pecas, volumes)
    xa, xb, meia = P.ABERTURA_NUCA
    ra, rb, meia_r = P.RASGO_NUCA
    r, esp, meia_g, fim = P.GUIA_CABECA
    largura, espessura = cabos.FITA
    desenhado = (sum(c for _, _, _, c in cabos.presos())
                 + sum(max(comprimento(pontos(a)) for a in angulos) + SOBRA
                       for _, _, pontos, _, angulos in cabos.soltos()))
    t = ["# Cabos da cabeça", "",
         "Gerado por `cad/cabos_cabeca.py`. É o caminho desenhado e conferido no modelo, da passagem do "
         "prato da cabeça até em cima do mini PC. Nada foi montado, e a câmera, o microfone e o "
         "alto-falante ainda não foram escolhidos.",
         "", "## Fios", ""]
    t += [f"- {f}" for f in cabos.fios()]
    t += [f"- Os {cabos.N_CABECA} da cabeça, juntos e redondos, com malha: cerca de {num(cabos.D_CABECA)} mm. "
          f"Os {cabos.N_CABECA + cabos.N_SERVO} do pescoço: cerca de {num(cabos.D_PESCOCO)} mm. Deitados em "
          f"duas camadas, como passam dentro do peito: {num(largura)} x {num(espessura)} mm. São estimativas.",
          "- Fios soltos, e não cabos USB prontos: um cabo USB comum é duro demais para torcer junto com "
          "o pescoço neste comprimento. O par de dados de cada USB vai trançado. O caminho desenhado tem "
          f"cerca de {num(desenhado / 10, 0)} cm, fora as duas pontas que faltam. A câmera a 480 Mbps em fio "
          "solto, sem blindagem, é para testar na bancada antes de montar; se não funcionar, a saída é um "
          "cabo USB fino e blindado, de 3 mm, e dois deles cabem lado a lado no canal do pescoço.",
          "", "## Por onde passa", "",
          "- **Dentro da cabeça**: os cabos descem do prato por uma guia nova, uma lingueta curva de "
          f"{num(2 * meia_g, 0)} mm de largura e {num(esp, 0)} mm de espessura, pendurada no prato, com o "
          f"centro no eixo de inclinação e {num(r)} mm de raio por dentro. O servo de inclinação passa por "
          "dentro dela quando a cabeça inclina. Da ponta da guia os cabos vão soltos até a boca do túnel "
          "da bola do pescoço.",
          "- **Pescoço**: descem pelo túnel da bola e saem atrás do pescoço, no canal que já existia.",
          "- **Atrás do pescoço**: vão soltos até uma presilha em cima do servo de giro, dentro do peito. "
          f"A casca do peito ganha ali uma abertura de {num(xb - xa, 0)} x {num(2 * meia, 0)} mm, "
          "encostada no furo do pescoço. Com o pescoço virado o trecho enrola na coluna; com o pescoço "
          "reto ele sobra e faz um laço atrás do pescoço, que fica à vista de quem olha por trás.",
          "- **Dentro do peito**: seguem deitados por cima do servo de giro, por baixo da casca, e passam "
          f"para as costas por um rasgo novo de {num(rb - ra, 0)} x {num(2 * meia_r, 0)} mm na parede de "
          "cima do peito, atrás do bolso do servo. Passam por cima da chapa das costas e acabam em cima "
          "do mini PC, no meio.",
          "- **Fios do servo de inclinação**: o conector fica na tampa de baixo do servo, virada para a "
          "direita do robô, e o plugue entra no de trás dos dois. Os fios saem para trás, rentes à tampa, "
          "dão a volta pelo canto de trás do servo, por cima da bola, e entram na boca do túnel com os "
          "outros. Descem com eles até a presilha do peito e ali se separam, para o servo de giro, que "
          "fica logo embaixo. O trecho da presilha ao servo de giro não foi desenhado.",
          f"- **Plugue do servo de inclinação**: pelo modelo do fabricante, a face do conector fica "
          f"{num(esqueleto.STS3215.altura - esqueleto.STS3215.face_conector, 0)} mm para dentro do "
          "ressalto da tampa, e o plugue deve ficar mais ou menos rente a ela. O modelo reserva "
          f"{num(esqueleto.STS3215.reserva_plugue)} mm além do ressalto para o plugue e a curva dos "
          "fios; dali à chapa da direita da cabeça, que passa na frente, sobram "
          f"{num(cabos.folga_plugue_inclinacao())} mm. O tamanho do plugue é estimativa: a medir com "
          "o cabo na mão.",
          ""]
    t += linhas
    t += ["", "## Vãos do caminho", "", "| Onde | Vão | O que passa |", "|---|---|---|"]
    for onde, vao, passa in folgas():
        t.append(f"| {onde} | {num(vao)} mm | {'folga' if passa is None else 'cabo de ' + num(passa) + ' mm'} |")
    t += ["", "## O que não foi desenhado nem conferido", "",
          "- Do alto do prato até a câmera, o microfone e o alto-falante, que não foram escolhidos.",
          "- De cima do mini PC até as portas dele: não sei de que lado elas ficam.",
          "- As presilhas: a da ponta da guia, a de cima do servo de giro e a que segura os cabos no túnel.",
          "- A casca do peito por dentro: ela é um volume fechado, e por cima do servo de giro os cabos "
          f"passam num vão de {num(esqueleto.Z_ALTO_PEITO - cabos.Z_SERVO)} mm contados até a face de fora "
          f"da casca. Com a fita de {num(espessura)} mm e "
          f"{num(cabos.PRESILHA[2] - espessura / 2 - cabos.Z_SERVO)} mm de folga embaixo, sobram "
          f"{num(esqueleto.Z_ALTO_PEITO - cabos.PRESILHA[2] - espessura / 2)} mm para a parede.",
          "- O trecho solto do pescoço com fio de verdade: a conta é de comprimento, não de rigidez. Só "
          "o pescoço montado mostra para onde o laço vai com a cabeça reta, e se ele volta sozinho.",
          "- A resistência do prato com a guia e a passagem maior, e a da parede de cima do peito com o "
          "rasgo: não entraram na conta.", ""]
    return t, problemas, formas


def imagem(pecas, formas):
    render.CORES_ESTUDIO["cabo"] = "#e8641a"
    render.CORES_ESTUDIO["peca_clara"] = "#aeb3ba"
    g = "tronco"

    def cena(giro, inclina, fora=()):
        lista = []
        for q in pecas:
            if q.nome in OCAS or q.nome.startswith(fora) or q.nome in ("Tampa da bateria", "Bateria 10S",
                                                                         "Estrutura da pelve"):
                continue
            cor = "peca_clara" if q.impressa else q.cor
            lista.append(replace(q, forma=peca_posta(q, giro, inclina), cor=cor))
        for nome, corpo, forma in formas:
            if isinstance(corpo, tuple):
                junta, a = corpo
                if (junta == "giro" and a != giro) or (junta == "inclina" and a != inclina):
                    continue
                # o solto da cabeça foi traçado com o pescoço reto: gira junto
                if junta == "inclina":
                    forma = posta(forma, 1, giro, 0.0)
            else:
                forma = posta(forma, corpo, giro, inclina)
            lista.append(esqueleto.Peca(nome, forma, "cabo", g))
        return lista

    maior = max(cabos.GIROS)
    baixo = max(cabos.INCLINACOES)
    vistas = [("de trás, com tudo reto", cena(0.0, 0.0), (-560, 250, 930), (-15, 0, 778), 1.7),
              (f"de trás, com o pescoço virado {maior:.0f}°", cena(maior, 0.0), (-560, 250, 930), (-15, 0, 778), 1.7),
              ("de lado, sem a estrutura do peito", cena(0.0, 0.0, fora=("Estrutura do peito",)),
               (-60, 700, 800), (-20, 0, 778), 1.7),
              (f"de lado, olhando {baixo:.0f}° para baixo", cena(0.0, baixo, fora=("Estrutura do peito",)),
               (-60, 700, 800), (-20, 0, 778), 1.7)]
    fonte = ImageFont.truetype("arial.ttf", 30)
    ims = []
    for i, (titulo, lista, pos, foco, zoom) in enumerate(vistas):
        arq = IMAGENS / f"_cabos_cabeca_{i}.png"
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
    tela.save(IMAGENS / "cabos-cabeca.png")


def main():
    pecas, volumes = pecas_do_tronco()
    r, problemas, formas = relatorio(pecas, volumes)
    if "--so-imagem" not in sys.argv:
        SAIDA.mkdir(exist_ok=True)
        (SAIDA / "cabos-cabeca.md").write_text("\n".join(r) + "\n", encoding="utf-8", newline="\n")
        print(f"Relatório em {SAIDA / 'cabos-cabeca.md'}; problemas: {problemas}.")
        if FALHAS:
            print(f"Comparações que falharam: {len(FALHAS)}: {sorted(set(FALHAS))[:12]}")
    if "--sem-imagem" not in sys.argv:
        imagem(pecas, formas)
        print("Imagem em docs/imagens/cabos-cabeca.png.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
