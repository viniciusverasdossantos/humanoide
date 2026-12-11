"""Gera tudo a partir dos parâmetros: modelos, arquivos de impressão, imagens e
relatório de conferência.

Uso (na raiz do repositório):
    .venv\\Scripts\\python cad\\gerar.py              tudo
    .venv\\Scripts\\python cad\\gerar.py --sem-imagens

Saídas:
    cad/saida/esqueleto.step            robô inteiro, para abrir em qualquer CAD
    cad/saida/atuador_rs06.step, ...    modelos dos atuadores
    cad/saida/bancada/*.step|stl|3mf    peças da bancada de teste, para imprimir
    cad/saida/relatorio.md              medidas, massa, interferências
    docs/imagens/*.png                  imagens
"""
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from build123d import Color, Compound, Mesher, Rot, export_step, export_stl  # noqa: E402

from humanoide import bancada, esqueleto  # noqa: E402
from humanoide import parametros as P  # noqa: E402
from humanoide.atuadores import RS00, RS06, modelo  # noqa: E402

SAIDA = AQUI / "saida"
IMAGENS = P.RAIZ / "docs" / "imagens"
MATERIAL_BANCADA = "PETG"


def exportar_peca(forma, pasta, nome):
    """STEP como a peça é montada; STL e 3MF já na posição de impressão."""
    export_step(forma, str(pasta / f"{nome}.step"))
    if nome.startswith("suporte"):
        # deitado sobre a frente da chapa, para os furos do atuador saírem redondos
        forma = Rot(90, 0, 0) * forma
    export_stl(forma, str(pasta / f"{nome}.stl"), tolerance=0.01, angular_tolerance=0.1)
    try:
        m = Mesher()
        m.add_shape(forma, linear_deflection=0.01, angular_deflection=0.1)
        m.write(str(pasta / f"{nome}.3mf"))
    except Exception as erro:  # 3MF é opcional; STEP e STL bastam para fatiar
        print(f"  3MF de {nome} não gerado: {erro}")


def exportar_montagem(pecas, arquivo, rotulo):
    from humanoide.render import CORES
    filhos = []
    for q in pecas:
        q.forma.label = q.nome
        q.forma.color = Color(CORES[q.cor])
        filhos.append(q.forma)
    export_step(Compound(children=filhos, label=rotulo), str(arquivo))


def tabela(cabecalho, linhas):
    saida = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    saida += ["| " + " | ".join(str(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def relatorio_esqueleto(zero):
    """zero: peças com as juntas em zero, como saem de esqueleto.montar()."""
    dim = P.dim
    pecas = esqueleto.posar(zero)          # em pé, braços em repouso
    mn, mx = esqueleto.caixa_total(pecas)
    cm, total = esqueleto.centro_de_massa(pecas)
    r = ["## Robô inteiro (esqueleto de layout)\n"]
    r.append(tabela(["Medida", "Modelo", "Especificação"], [
        ["Altura total (mm)", f"{mx.Z - mn.Z:.0f}", f"{P.ALTURA:.0f}"],
        ["Largura total, braços em repouso (mm)", f"{mx.Y - mn.Y:.0f}", "—"],
        ["Profundidade total (mm)", f"{mx.X - mn.X:.0f}", "—"],
        ["Mais para trás / mais para a frente (mm)", f"{mn.X:.0f} / {mx.X:.0f}", "—"],
        ["Massa total (kg)", f"{total:.2f}", f"{dim.massa_total():.2f}"],
    ]))

    xp = (-P.PE_CALCANHAR, P.PE_COMPRIMENTO - P.PE_CALCANHAR)
    r.append("\n### Centro de massa, em pé\n")
    r.append(tabela(["Eixo", "Posição (mm)", "Referência"], [
        ["X (frente)", f"{cm.X:+.0f}",
         f"apoio dos pés vai de {xp[0]:.0f} a {xp[1]:+.0f}; centro em {sum(xp) / 2:+.0f}"],
        ["Y (lado)", f"{cm.Y:+.0f}", "0 = simétrico"],
        ["Z (altura)", f"{cm.Z:.0f}", f"{100 * cm.Z / P.ALTURA:.0f}% da altura"],
    ]))

    r.append("\n### Interferência entre atuadores, bateria e computador\n")
    achados = esqueleto.interferencias(pecas)
    if achados:
        r.append(tabela(["Peça 1", "Peça 2", "Volume em comum (cm³)"],
                        [[a, b, f"{v:.1f}"] for a, b, v in achados]))
    else:
        n = sum(1 for q in pecas if q.envelope is not None)
        r.append(f"Nenhuma, entre {n} componentes testados par a par, em pé.")

    r.append("\n### Espaço para os plugues dos atuadores\n")
    plugues = esqueleto.interferencias_plugues(pecas)
    achados = achados + plugues
    n_servos = sum(1 for q in pecas if "(plugue)" in q.nome and q.nome.startswith("Servo"))
    n = sum(1 for q in pecas if "(plugue)" in q.nome) - n_servos
    if plugues:
        r.append(tabela(["Plugue", "Peça", "Volume em comum (cm³)"],
                        [[a, b, f"{v:.2f}"] for a, b, v in plugues]))
    else:
        r.append(f"Livre para os {n} plugues, em pé. O conector do RobStride 00 fica na "
                 "lateral, perto do fundo, e o do RobStride 06, na parede da tampa de trás: "
                 "nos dois o plugue entra de lado. O modelo reserva 12 mm para o plugue e a "
                 "curva do cabo (estimativa, a medir com o cabo na mão).")
        sv = esqueleto.STS3215
        reserva = f"{sv.reserva_plugue:.1f}".replace(".", ",")
        r.append(f"\nLivre também para os plugues dos {n_servos} servos pequenos. Os dois conectores "
                 "do STS3215 ficam lado a lado na tampa de baixo; pelo modelo do fabricante a face "
                 f"deles fica {sv.altura - sv.face_conector:.0f} mm para dentro do ressalto da tampa. "
                 f"O modelo reserva {reserva} mm além do ressalto para o plugue e a "
                 "curva dos fios (estimativa, a medir com o cabo na mão): nos dois conectores dos "
                 "servos do punho e do giro do pescoço, e em um só dos servos dos dedos e da "
                 "inclinação da cabeça, que são os últimos da linha.")

    r.append("\n### Interferência entre chapas de estrutura e atuadores\n")
    chapas = esqueleto.interferencias_chapas(pecas)
    achados = achados + chapas
    if chapas:
        r.append(tabela(["Chapa", "Atuador", "Volume em comum (cm³)"],
                        [[a, b, f"{v:.2f}"] for a, b, v in chapas]))
    else:
        r.append("Nenhuma, na pose neutra. O teste não cobre os servos pequenos.")

    r.append("\n### Pernas com as juntas dobradas\n")
    r.append("Colisão entre peças de elos diferentes da perna, e da perna com a pelve, "
             "o tronco e a outra perna. Onde a pose não fala da outra perna, ela está "
             "parada, em pé. Os braços ficam de fora.\n")
    linhas = []
    for nome, colisoes in esqueleto.conferir_poses(zero):
        if colisoes:
            achados = achados + colisoes
            situacao = "; ".join(f"{a} × {b} ({v:.1f} cm³)" for a, b, v in colisoes)
        else:
            situacao = "livre"
        linhas.append([nome, situacao])
    r.append(tabela(["Pose", "Resultado"], linhas))
    r.append(f"\nCom a outra perna parada em pé, uma perna fecha "
             f"{esqueleto.fechamento_maximo(zero)}° antes de encostar nela. Com os dois pés "
             f"no chão, lado a lado, uma perna gira {esqueleto.giro_para_dentro_maximo(zero)}° "
             "para dentro antes de a ponta do pé encostar no outro pé. Com a perna na "
             "vertical, a borda de dentro do pé sobe menos que o limite da junta, porque "
             "a sola vai para cima do outro pé: o ângulo livre, com os sapatos, está em "
             "carenagem-poses.md.")

    r.append("\n### Braços\n")
    repouso = esqueleto.REPOUSO_BRACO[1]
    minimo = esqueleto.abertura_minima_braco(zero)
    colisoes = esqueleto.colisoes_bracos(zero)
    achados = achados + colisoes
    if minimo == 0:
        r.append("Pendurado reto, o braço não encosta em nada do esqueleto; o repouso do "
                 f"modelo é {repouso}° de abertura do ombro, como na imagem de referência.")
    else:
        r.append(f"Pendurado reto, o braço entra na pelve. Esticado para baixo, ele fica livre "
                 f"a partir de {minimo}° de abertura do ombro; o repouso do modelo é {repouso}°.")
    if colisoes:
        r.append("\nEm repouso: " + "; ".join(f"{a} × {b} ({v:.1f} cm³)" for a, b, v in colisoes))
    else:
        r.append("\nEm repouso, nenhuma colisão dos braços com o tronco, a pelve e as pernas.")

    r.append("\n### Chapas de estrutura de um lado do corpo\n")
    r.append("Massa se impressas maciças em PA-CF. A estimativa da especificação "
             "inclui também a carenagem, que ainda não foi modelada.\n")
    linhas = []
    for chave, rotulo in (("coxa", "Quadril e coxa"), ("canela", "Canela e tornozelo"),
                          ("pe", "Pé"), ("braco", "Ombro e braço"),
                          ("antebraco", "Antebraço"), ("garra", "Garra")):
        lote = [q for q in pecas if q.chave_massa == chave and q.grupo.endswith("_e")]
        gramas = sum(q.forma.volume for q in lote) / 1000 * P.DENSIDADE["PA-CF"]
        linhas.append([rotulo, len(lote), f"{gramas:.0f}", f"{1000 * dim.MASSA[chave]:.0f}"])
    r.append(tabela(["Conjunto", "Peças", "Chapas maciças (g)", "Estimativa da especificação (g)"],
                    linhas))
    return "\n".join(r), achados


def relatorio_bancada(pecas_bancada):
    r = ["\n## Bancada de teste\n"]
    vx, vy, vz = P.VOLUME_IMPRESSORA
    linhas = []
    for nome, forma in pecas_bancada.items():
        t = forma.bounding_box().size
        gramas = forma.volume / 1000 * P.DENSIDADE[MATERIAL_BANCADA]
        cabe = "sim" if (t.X <= vx and t.Y <= vy and t.Z <= vz) else "NÃO"
        linhas.append([nome, f"{t.X:.0f} × {t.Y:.0f} × {t.Z:.0f}", f"{gramas:.0f}", cabe])
    r.append(tabela(["Peça", "Tamanho (mm)", f"Massa maciça em {MATERIAL_BANCADA} (g)",
                     "Cabe na K2 Plus"], linhas))
    r.append("\n### Parafusos e cargas\n")
    linhas = []
    for a in (RS06, RS00):
        c = bancada.conferir(a)
        linhas.append([
            a.nome, f"{c['chapa']:.0f}",
            f"M3 × {c['m3']}: {c['rosca_m3']:.1f} de {c['prof_m3']:.1f}",
            f"{c['flange']} × {c['m4']}: {c['rosca_m4']:.1f} de {c['prof_m4']:.1f}",
            f"{c['peso_nominal_kg']:.1f}", f"{c['peso_pico_kg']:.1f}", f"{c['tensao_mpa']:.0f}"])
    r.append(tabela(
        ["Atuador", "Chapa (mm)", "Rosca usada na carcaça (mm)", "Rosca usada no flange (mm)",
         "Peso a 250 mm, torque nominal (kg)", "Peso a 250 mm, torque de pico (kg)",
         "Tensão na alavanca no pico (MPa)"], linhas))
    return "\n".join(r)


def imagens(zero, montagem_bancada):
    from PIL import Image

    pecas = esqueleto.posar(zero)          # em pé, braços em repouso

    from humanoide import render
    IMAGENS.mkdir(parents=True, exist_ok=True)
    chao = (0, 0, -0.5, 1400)
    foco = (0, 0, 440)

    pl = render.cena(pecas, chao=chao)
    render.foto(pl, IMAGENS / "esqueleto-3-4.png", (2300, 1500, 1050), foco, zoom=1.25)
    pl = render.cena(pecas, chao=chao)
    render.foto(pl, IMAGENS / "esqueleto-costas.png", (-2300, 1500, 1050), foco, zoom=1.25)

    # frente e lado, sem perspectiva, com as cascas transparentes
    vistas = []
    for nome, posicao in (("frente", (3000, 0, 450)), ("lado", (0, 3000, 450))):
        pl = render.cena(pecas, tamanho=(1000, 1700), transparentes=("casca",))
        arquivo = IMAGENS / f"_{nome}.png"
        render.foto(pl, arquivo, posicao, (0, 0, 450), paralela=True, escala=480)
        vistas.append(Image.open(arquivo))
    juntas = Image.new("RGB", (sum(v.width for v in vistas), vistas[0].height), "white")
    x = 0
    for v in vistas:
        juntas.paste(v, (x, 0))
        x += v.width
    juntas.save(IMAGENS / "esqueleto-frente-lado.png")
    for nome in ("frente", "lado"):
        (IMAGENS / f"_{nome}.png").unlink()

    # quadril de perto, por trás, com as cascas transparentes
    sem_bracos = [q for q in pecas if not q.grupo.startswith("braco")]
    pl = render.cena(sem_bracos, tamanho=(1500, 1200), transparentes=("casca",), opacidade=0.25)
    render.foto(pl, IMAGENS / "quadril.png", (-1500, 1250, 900), (0, 0, 470), zoom=2.0)

    # duas poses, para ver as juntas dobradas
    poses = (("_passo", (0, -40, 0, 30, 0, 0), (0, 30, 0, 0, -30, 0)),
             ("_agachado", (0, -75, 0, 120, -45, 0), (0, -75, 0, 120, -45, 0)))
    vistas = []
    for nome, esq, dir in poses:
        pl = render.cena(esqueleto.posar(zero, esq, dir), tamanho=(1100, 1500))
        arquivo = IMAGENS / f"{nome}.png"
        render.foto(pl, arquivo, (1900, 2300, 900), (0, 0, 520), zoom=1.15)
        vistas.append(Image.open(arquivo))
    juntas = Image.new("RGB", (sum(v.width for v in vistas), vistas[0].height), "white")
    x = 0
    for v in vistas:
        juntas.paste(v, (x, 0))
        x += v.width
    juntas.save(IMAGENS / "pernas-dobradas.png")
    for nome, _, _ in poses:
        (IMAGENS / f"{nome}.png").unlink()

    pl = render.cena(montagem_bancada, tamanho=(1600, 1100), chao=(0, 130, -18.5, 900))
    render.foto(pl, IMAGENS / "bancada.png", (520, -620, 330), (60, 40, 45), zoom=1.1)
    pl = render.cena(montagem_bancada, tamanho=(1600, 1100), chao=(0, 130, -18.5, 900))
    render.foto(pl, IMAGENS / "bancada-tras.png", (-430, 560, 300), (30, 40, 45), zoom=1.1)


def main():
    t0 = time.time()
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "bancada").mkdir(exist_ok=True)

    print("Montando o esqueleto...")
    pecas = esqueleto.montar()
    texto, achados = relatorio_esqueleto(pecas)

    print("Modelando a bancada...")
    pecas_bancada = {
        "gabarito_rs06": bancada.gabarito(RS06),
        "espacador_rs06": bancada.espacador(RS06),
        "alavanca_rs06": bancada.alavanca(RS06),
        "suporte_rs06": bancada.suporte(RS06),
        "gabarito_rs00": bancada.gabarito(RS00),
        "espacador_rs00": bancada.espacador(RS00),
        "alavanca_rs00": bancada.alavanca(RS00),
        "suporte_rs00": bancada.suporte(RS00),
    }
    texto = ("# Relatório de conferência do CAD\n\nGerado por `cad/gerar.py`. "
             "Não edite à mão.\n\n" + texto + "\n" + relatorio_bancada(pecas_bancada) + "\n")
    (SAIDA / "relatorio.md").write_text(texto, encoding="utf-8")
    print(texto)

    print("Exportando...")
    exportar_montagem(esqueleto.posar(pecas), SAIDA / "esqueleto.step", "humanoide-90cm")
    for a, nome in ((RS06, "atuador_rs06"), (RS00, "atuador_rs00")):
        corpo, flange = modelo(a)
        export_step(Compound(children=[corpo, flange], label=a.nome), str(SAIDA / f"{nome}.step"))
    for nome, forma in pecas_bancada.items():
        exportar_peca(forma, SAIDA / "bancada", nome)

    if "--sem-imagens" not in sys.argv:
        print("Gerando imagens...")
        imagens(pecas, bancada.montagem(RS06))

    print(f"Pronto em {time.time() - t0:.0f} s.")
    return 1 if achados else 0


if __name__ == "__main__":
    sys.exit(main())
