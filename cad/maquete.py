r"""Gera a maquete do robô para imprimir: o robô inteiro em pé, numa peça só,
em escala, separado em duas cores.

Uso (na raiz do repositório):
    .venv\Scripts\python cad\maquete.py
    .venv\Scripts\python cad\maquete.py --escala 4 --cad C:\outra\copia\do\repositorio

Lê o mesmo CAD da prévia da carenagem (esqueleto com as cascas por cima), põe o
robô em pé com os braços em repouso e une tudo num sólido só, sem vazios por
dentro. O que é casca branca fica numa malha e todo o resto na outra, sem uma
entrar na outra. Uma base fina por baixo dos sapatos segura a peça na mesa.

Escreve em cad/saida/maquete:
    maquete_branco.stl e maquete_preto.stl   as duas cores, no mesmo lugar
    maquete.3mf                              as duas juntas, cada uma com a cor
    maquete.png                              imagem para conferir

A maquete é para ver a forma. Não tem junta que mexe nem furo de parafuso.

Além do que o CAD e o simulador já usam (build123d, numpy, scipy, mujoco e
pillow), precisa do manifold3d:
    uv pip install --python .venv\Scripts\python.exe manifold3d
"""
import argparse
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import manifold3d as m3

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "saida" / "maquete"

ESCALA = 3.0                 # o robô real dividido por este número
TOLERANCIA = 0.15            # mm no robô real, ao trocar as curvas por triângulos
TOLERANCIA_ANGULO = 0.3      # rad
CORES_BRANCAS = ("casca",)   # chaves de render.CORES que saem em branco; o resto sai em preto
BRANCO, PRETO = "#F2F2F2", "#1A1A1A"

# base, em mm na maquete
BASE_FOLGA = 8.0             # quanto ela passa dos sapatos para cada lado
BASE_ESPESSURA = 2.0
BASE_RAIO = 10.0
BASE_ENTRA = 0.2             # quanto os sapatos entram na base, para as duas se fundirem

# No robô real as peças que se mexem têm folga entre si (0,1 a 0,5 mm). Na
# maquete essas folgas são fechadas, para a cabeça e as mãos não saírem soltas.
FOLGA_FECHADA = 1.0          # mm no robô real: fecha folgas de até quase o dobro disto


# ------------------------------------------------------------------ do CAD
def pecas_do_cad(raiz):
    """As peças com a carenagem, em pé e com os braços em repouso."""
    sys.path.insert(0, str(raiz / "cad"))
    sys.path.insert(0, str(raiz / "spec"))
    from humanoide import carenagem, esqueleto
    return [q for q in esqueleto.posar(carenagem.montar_previa()) if "(plugue)" not in q.nome]


def malha_fechada(solido, tolerancia):
    """Malha de triângulos de um sólido do CAD, com os vértices soldados."""
    vertices, triangulos = solido.tessellate(tolerancia, TOLERANCIA_ANGULO)
    v = np.round(np.array([(p.X, p.Y, p.Z) for p in vertices], dtype=np.float64), 4)
    unicos, indice = np.unique(v, axis=0, return_inverse=True)
    t = indice.reshape(-1)[np.array(triangulos, dtype=np.int64)].astype(np.uint32)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return unicos.astype(np.float32), t


def solidos_da_peca(peca, avisos):
    """Cada sólido da peça como um corpo fechado. Se a malha de um sólido sair
    aberta, tenta outra tolerância; se nem assim, usa o envoltório convexo dele
    e avisa."""
    corpos = []
    for solido in peca.forma.solids():
        corpo = None
        for tolerancia in (TOLERANCIA, TOLERANCIA / 3, TOLERANCIA * 3):
            v, t = malha_fechada(solido, tolerancia)
            try:
                corpo = m3.Manifold(m3.Mesh(vert_properties=v, tri_verts=t))
            except Exception:
                corpo = None
            if corpo is not None and corpo.volume() > 0:
                break
            corpo = None
        if corpo is None:
            v, _ = malha_fechada(solido, TOLERANCIA)
            corpo = m3.Manifold.hull_points(v.astype(np.float64))
            avisos.append(f"{peca.nome}: malha aberta, entrou o envoltório convexo")
        corpos.append(corpo)
    return corpos


# ---------------------------------------------------------------- sólidos
def unir(corpos):
    return m3.Manifold.batch_boolean(corpos, m3.OpType.Add) if corpos else m3.Manifold()


def triangulos_de(corpo):
    malha = corpo.to_mesh()
    return (np.asarray(malha.vert_properties, dtype=np.float64)[:, :3],
            np.asarray(malha.tri_verts, dtype=np.int64))


def sem_vazios(corpo):
    """O mesmo sólido sem os vazios fechados por dentro. Devolve também quantos
    vazios tirou e o volume deles."""
    v, t = triangulos_de(corpo)
    arestas = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]])
    grafo = coo_matrix((np.ones(len(arestas)), (arestas[:, 0], arestas[:, 1])),
                       shape=(len(v), len(v)))
    _, casca_do_vertice = connected_components(grafo, directed=False)
    casca = casca_do_vertice[t[:, 0]]
    volume = np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])) / 6.0
    por_casca = np.bincount(casca, weights=volume)
    de_fora = por_casca[casca] > 0
    if de_fora.all():
        return corpo, 0, 0.0
    t = t[de_fora]
    usados, novo = np.unique(t, return_inverse=True)
    cheio = m3.Manifold(m3.Mesh(vert_properties=v[usados].astype(np.float32),
                                tri_verts=novo.reshape(-1, 3).astype(np.uint32)))
    return cheio, int((por_casca < 0).sum()), float(-por_casca[por_casca < 0].sum())


def engordar(corpo, quanto):
    """O sólido crescido de 'quanto' para todos os lados (cópias deslocadas em
    14 direções, unidas)."""
    d = quanto / 3 ** 0.5
    direcoes = [(quanto, 0, 0), (-quanto, 0, 0), (0, quanto, 0), (0, -quanto, 0),
                (0, 0, quanto), (0, 0, -quanto)]
    direcoes += [(x, y, z) for x in (d, -d) for y in (d, -d) for z in (d, -d)]
    return unir([corpo] + [corpo.translate(v) for v in direcoes])


def fechar_folgas(corpo):
    """Junta ao pedaço maior os pedaços soltos que estão a menos de umas duas
    vezes FOLGA_FECHADA dele, enchendo só a folga entre os dois. Devolve o
    sólido e quantos pedaços juntou. Fragmentos de menos de 0,1 cm³ saem."""
    pedacos = sorted(corpo.decompose(), key=lambda c: -c.volume())
    principal, juntou = pedacos[0], 0
    soltos = [c for c in pedacos[1:] if c.volume() >= 100]
    volta = 0
    while soltos:
        # em cada volta as pontes são feitas contra o mesmo corpo, e a medida
        # muda um pouco de uma volta para outra: uma ponte feita com as faces
        # de outra ponte daria faces iguais no mesmo lugar, que travam a união
        quanto = FOLGA_FECHADA * 1.07 ** volta
        margem = 3 * quanto
        juntar, restam = [], []
        for solto in soltos:
            x0, y0, z0, x1, y1, z1 = solto.bounding_box()
            caixa = m3.Manifold.cube((x1 - x0 + 2 * margem, y1 - y0 + 2 * margem,
                                      z1 - z0 + 2 * margem)).translate(
                (x0 - margem, y0 - margem, z0 - margem))
            vizinho = principal ^ caixa
            if vizinho.is_empty():
                restam.append(solto)
                continue
            ponte = engordar(solto, quanto) ^ engordar(vizinho, quanto)
            if ponte.is_empty() or ponte.volume() <= 0:
                restam.append(solto)
                continue
            juntar += [solto, ponte]
            juntou += 1
        if not juntar:
            break
        principal = unir([principal] + juntar)
        principal.num_tri()             # faz a conta agora, e não acumulada
        soltos, volta = restam, volta + 1
    return unir([principal] + soltos), juntou


def base_para(corpo):
    """Chapa de cantos redondos por baixo do sólido, que passa da pegada dele
    (o que está a menos de 5 mm do chão) BASE_FOLGA para cada lado."""
    v, _ = triangulos_de(corpo)
    chao = v[v[:, 2] < v[:, 2].min() + 5.0]
    (x0, y0), (x1, y1) = chao[:, :2].min(0) - BASE_FOLGA, chao[:, :2].max(0) + BASE_FOLGA
    miolo = m3.CrossSection.square((x1 - x0 - 2 * BASE_RAIO, y1 - y0 - 2 * BASE_RAIO))
    contorno = miolo.translate((x0 + BASE_RAIO, y0 + BASE_RAIO)).offset(
        BASE_RAIO, m3.JoinType.Round, 2.0, 64)
    return m3.Manifold.extrude(contorno, BASE_ESPESSURA)


# ---------------------------------------------------------------- arquivos
def gravar_stl(arquivo, corpo):
    v, t = triangulos_de(corpo)
    cantos = v[t].astype(np.float32)
    normais = np.cross(cantos[:, 1] - cantos[:, 0], cantos[:, 2] - cantos[:, 0])
    comprimento = np.linalg.norm(normais, axis=1, keepdims=True)
    normais = np.divide(normais, comprimento, out=np.zeros_like(normais), where=comprimento > 0)
    registro = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    registro["n"], registro["v"] = normais, cantos
    with open(arquivo, "wb") as f:
        f.write(b"maquete do humanoide".ljust(80, b" "))
        f.write(np.uint32(len(t)).tobytes())
        f.write(registro.tobytes())


def gravar_3mf(arquivo, partes):
    """partes: lista de (nome, cor em #RRGGBB, sólido). Um objeto só, com uma
    parte por cor e a cor como material. Sendo um objeto só, o fatiador não
    separa as partes nem assenta cada uma na mesa por conta própria."""
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<model unit="millimeter" xml:lang="pt-BR" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
              ' <resources>', '  <basematerials id="1">']
    linhas += [f'   <base name="{nome}" displaycolor="{cor}"/>' for nome, cor, _ in partes]
    linhas.append('  </basematerials>')
    for i, (nome, _, corpo) in enumerate(partes):
        v, t = triangulos_de(corpo)
        linhas.append(f'  <object id="{i + 2}" name="{nome}" type="model" pid="1" pindex="{i}">')
        linhas.append('   <mesh><vertices>')
        linhas += [f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in v]
        linhas.append('   </vertices><triangles>')
        linhas += [f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in t]
        linhas.append('   </triangles></mesh>')
        linhas.append('  </object>')
    inteiro = len(partes) + 2
    linhas.append(f'  <object id="{inteiro}" name="Maquete" type="model">')
    linhas.append('   <components>')
    linhas += [f'    <component objectid="{i + 2}"/>' for i in range(len(partes))]
    linhas += ['   </components>', '  </object>']
    linhas += [' </resources>', ' <build>', f'  <item objectid="{inteiro}"/>', ' </build>', '</model>']
    with zipfile.ZipFile(arquivo, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                   '</Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                   '</Relationships>')
        z.writestr("3D/3dmodel.model", "\n".join(linhas))


def gravar_imagem(arquivo, branco, preto):
    """Quatro vistas da maquete, desenhadas com o MuJoCo. Só para conferir."""
    import mujoco
    from PIL import Image
    v, _ = triangulos_de(branco + preto)
    centro = (v.min(0) + v.max(0)) / 2000.0
    altura = (v[:, 2].max() - v[:, 2].min()) / 1000.0
    xml = f"""<mujoco><compiler meshdir="{SAIDA.as_posix()}"/>
      <visual><global offwidth="2400" offheight="1000"/><headlight ambient="0.45 0.45 0.45" diffuse="0.7 0.7 0.7"/></visual>
      <asset><mesh name="b" file="maquete_branco.stl" scale="0.001 0.001 0.001"/>
             <mesh name="p" file="maquete_preto.stl" scale="0.001 0.001 0.001"/>
             <texture type="skybox" builtin="flat" rgb1="0.80 0.83 0.87" rgb2="0.80 0.83 0.87" width="8" height="8"/></asset>
      <worldbody><geom type="mesh" mesh="b" rgba="0.95 0.95 0.95 1" contype="0" conaffinity="0"/>
                 <geom type="mesh" mesh="p" rgba="0.12 0.12 0.13 1" contype="0" conaffinity="0"/></worldbody></mujoco>"""
    modelo = mujoco.MjModel.from_xml_string(xml)
    dados = mujoco.MjData(modelo)
    mujoco.mj_forward(modelo, dados)
    desenho = mujoco.Renderer(modelo, height=1000, width=600)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = centro
    camera.distance, camera.elevation = 1.5 * altura, -8
    vistas = []
    for azimute in (180, 135, 90, 0):          # frente, três quartos, lado, costas
        camera.azimuth = azimute
        desenho.update_scene(dados, camera=camera)
        vistas.append(desenho.render())
    desenho.close()
    Image.fromarray(np.concatenate(vistas, axis=1)).save(arquivo)


# -------------------------------------------------------------------- tudo
def main():
    opcoes = argparse.ArgumentParser(description="Gera a maquete do robô para imprimir.")
    opcoes.add_argument("--escala", type=float, default=ESCALA,
                        help="o robô real dividido por este número (padrão: 3, maquete de 30 cm)")
    opcoes.add_argument("--cad", type=Path, default=AQUI.parent,
                        help="pasta de uma cópia do repositório, para usar o CAD dela")
    opcoes = opcoes.parse_args()
    inicio = time.time()

    pecas = pecas_do_cad(opcoes.cad.resolve())
    print(f"{len(pecas)} peças do CAD, {time.time() - inicio:.0f} s")
    avisos, brancos, pretos = [], [], []
    for q in pecas:
        (brancos if q.cor in CORES_BRANCAS else pretos).extend(solidos_da_peca(q, avisos))

    branco = unir(brancos)
    tudo, juntou = fechar_folgas(branco + unir(pretos))
    tudo, vazios, volume_dos_vazios = sem_vazios(tudo)
    soltos = sorted(tudo.decompose(), key=lambda c: -c.volume())
    for c in soltos[1:]:
        if c.volume() < 1000 or (c ^ soltos[0]).volume() > 0.99 * c.volume():
            continue        # sobra de ponte (menos de 1 cm³) ou peça dentro de um vazio já cheio
        x0, y0, z0, x1, y1, z1 = c.bounding_box()
        avisos.append(f"pedaço solto de {c.volume() / 1000:.2f} cm³ no robô real, entre "
                      f"({x0:.0f}, {y0:.0f}, {z0:.0f}) e ({x1:.0f}, {y1:.0f}, {z1:.0f}) mm: ficou de fora")
    tudo = soltos[0]

    fator = 1.0 / opcoes.escala
    sobe = BASE_ESPESSURA - BASE_ENTRA
    branco = branco.scale((fator, fator, fator)).translate((0, 0, sobe))
    tudo = tudo.scale((fator, fator, fator)).translate((0, 0, sobe))
    tudo = tudo + base_para(tudo)
    branco = branco ^ tudo          # só o que sobrou do branco depois de tirar os soltos
    preto = tudo - branco

    SAIDA.mkdir(parents=True, exist_ok=True)
    gravar_stl(SAIDA / "maquete_branco.stl", branco)
    gravar_stl(SAIDA / "maquete_preto.stl", preto)
    gravar_3mf(SAIDA / "maquete.3mf", [("Branco", BRANCO, branco), ("Preto", PRETO, preto)])
    try:
        gravar_imagem(SAIDA / "maquete.png", branco, preto)
    except Exception as erro:
        print(f"Imagem não gerada: {erro}")

    x0, y0, z0, x1, y1, z1 = tudo.bounding_box()
    print(f"\nMaquete 1:{opcoes.escala:g}: {x1 - x0:.0f} × {y1 - y0:.0f} × {z1 - z0:.0f} mm "
          "(frente a costas × largura × altura)")
    print(f"Branco: {branco.volume() / 1000:.0f} cm³, {branco.num_tri()} triângulos, "
          f"{len(branco.decompose())} pedaços")
    print(f"Preto:  {preto.volume() / 1000:.0f} cm³, {preto.num_tri()} triângulos, "
          f"{len(preto.decompose())} pedaços")
    print(f"Sólido inteiro: {tudo.volume() / 1000:.0f} cm³ numa peça só; "
          f"{vazios} vazios internos fechados ({volume_dos_vazios * fator ** 3 / 1000:.1f} cm³); "
          f"{juntou} pedaços soltos juntados pela folga")
    print(f"As duas cores se sobrepõem em {(branco ^ preto).volume():.3f} mm³")
    for aviso in avisos:
        print("Aviso: " + aviso)
    print(f"\nArquivos em {SAIDA.relative_to(AQUI.parent)}. {time.time() - inicio:.0f} s.")


if __name__ == "__main__":
    main()
