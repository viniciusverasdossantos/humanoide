"""Imagens do modelo, geradas fora da tela com pyvista."""
import numpy as np
import pyvista as pv

CORES = {
    "atuador": "#1d1e21",
    "flange": "#b9bec6",
    "estrutura": "#4a4e57",
    "casca": "#f1f2f4",
    "visor": "#0b0c0f",
    "borracha": "#2a2b2e",
    "bateria": "#2f6fd0",
    "eletronica": "#2f9e62",
    "amarelo": "#e3b505",
    "vermelho": "#c8201f",
    "madeira": "#c9a26b",
    "impresso": "#e9eaec",
    "impresso2": "#e0762b",
}
BRILHO = {"visor": 0.9, "atuador": 0.5, "flange": 0.7, "casca": 0.35}


def malha(forma, tolerancia=0.12, angulo=0.25):
    """Malha de triângulos da forma. Os pontos repetidos na emenda de duas
    faces são unidos, para o sombreamento não marcar a emenda."""
    vertices, triangulos = forma.tessellate(tolerancia, angulo)
    pontos = np.array([(v.X, v.Y, v.Z) for v in vertices], dtype=float)
    faces = np.hstack([np.full((len(triangulos), 1), 3), np.array(triangulos)]).ravel()
    return pv.PolyData(pontos, faces).clean(tolerance=1e-4, absolute=True)


def cena(pecas, tamanho=(1400, 1800), transparentes=(), chao=None, opacidade=0.22):
    pl = pv.Plotter(off_screen=True, window_size=list(tamanho), lighting="three lights")
    pl.set_background("#dfe3e8", top="#ffffff")
    for q in pecas:
        translucida = q.cor in transparentes
        pl.add_mesh(
            malha(q.forma), color=CORES[q.cor], smooth_shading=True,
            split_sharp_edges=True, feature_angle=35,
            specular=BRILHO.get(q.cor, 0.2), specular_power=30,
            ambient=0.25, diffuse=0.8,
            opacity=opacidade if translucida else 1.0)
    if chao is not None:
        pl.add_mesh(pv.Plane(center=(chao[0], chao[1], chao[2]), direction=(0, 0, 1),
                             i_size=chao[3], j_size=chao[3]),
                    color="#cfd4da", ambient=0.4, diffuse=0.7)
    pl.enable_anti_aliasing("ssaa")
    return pl


def foto(pl, arquivo, posicao, foco, paralela=False, escala=None, zoom=1.0):
    pl.camera_position = [posicao, foco, (0, 0, 1)]
    if paralela:
        pl.camera.parallel_projection = True
        if escala:
            pl.camera.parallel_scale = escala
    else:
        pl.camera.view_angle = 24
    pl.camera.zoom(zoom)
    pl.screenshot(str(arquivo))
    pl.close()


# ------------------------------------------------------------ render de estúdio
# Usado na prévia da carenagem: materiais com reflexo, luz de ambiente gerada
# aqui mesmo (sem baixar nada) e sombreamento de contato.
CORES_ESTUDIO = dict(CORES, estrutura="#0d0e10", atuador="#070809", flange="#0d0e10",
                     casca="#f4f5f7", borracha="#0a0b0c", visor="#020203")
ASPEREZA = {"casca": 0.38, "atuador": 0.38, "estrutura": 0.45, "visor": 0.05, "borracha": 0.55}


def _ambiente(n=256):
    """Cubo de ambiente: teto claro como uma caixa de luz, paredes em degradê."""
    def face(fn):
        v, u = np.mgrid[0:n, 0:n] / (n - 1.0) * 2 - 1
        rgb = np.clip(np.dstack([fn(u, v)] * 3) * 255, 0, 255).astype(np.uint8)
        return pv.Texture(rgb)

    def lado(u, v):
        return (0.16 + 0.34 * np.clip(-v, 0, 1) ** 1.3
                + 0.5 * np.exp(-(u ** 2 * 3 + (v + 0.45) ** 2 * 9)))

    def teto(u, v):
        return 0.55 + 0.45 * np.exp(-(u ** 2 + v ** 2) * 2.5)

    def piso(u, v):
        return 0.10 + 0 * u

    cubo = pv.Texture()
    cubo.cube_map = True
    for i, fn in enumerate((lado, lado, teto, piso, lado, lado)):
        cubo.SetInputDataObject(i, face(fn).to_image())
    cubo.mipmap = True
    cubo.interpolate = True
    return cubo


def estudio(pecas, arquivo, posicao, foco, tamanho=(1100, 1500), zoom=0.92, chao=True):
    pl = pv.Plotter(off_screen=True, window_size=list(tamanho), lighting=None)
    pl.set_background("#e4e7eb", top="#fafafb")
    pl.set_environment_texture(_ambiente(), is_srgb=True)
    for q in pecas:
        curva = q.cor in ("casca", "borracha", "visor")
        pl.add_mesh(malha(q.forma, 0.06, 0.1 if curva else 0.25),
                    color=CORES_ESTUDIO[q.cor], smooth_shading=True,
                    split_sharp_edges=True, feature_angle=32, pbr=True,
                    roughness=ASPEREZA.get(q.cor, 0.5), metallic=0.0)
    if chao:
        n = 512
        yy, xx = np.mgrid[0:n, 0:n] / (n - 1.0) * 2 - 1
        sombra = (1 - 0.30 * np.exp(-((xx * 7.0) ** 2 + (yy * 5.0) ** 2))
                  - 0.12 * np.exp(-((xx * 3.0) ** 2 + (yy * 2.6) ** 2)))
        # o chão some na cor do fundo antes da borda, para não aparecer horizonte
        raio = np.clip((np.hypot(xx, yy) - 0.30) / 0.65, 0, 1)
        some = (raio * raio * (3 - 2 * raio))[..., None]
        cinza = (np.clip(sombra, 0, 1)[..., None] * np.array([222, 225, 229]) * (1 - some)
                 + np.array([240, 242, 244]) * some)
        plano = pv.Plane(center=(20, 0, -0.5), direction=(0, 0, 1), i_size=2600, j_size=2600)
        pl.add_mesh(plano, texture=pv.Texture(cinza.astype(np.uint8)), lighting=False)
    for pos, forca in (((1400, 900, 2100), 1.9), ((1700, -1500, 800), 0.55),
                       ((-1700, 900, 1300), 0.8)):
        pl.add_light(pv.Light(position=pos, focal_point=(0, 0, 450), intensity=forca,
                              light_type="scene light"))
    pl.enable_ssao(radius=18, bias=3.0, kernel_size=160, blur=True)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [posicao, foco, (0, 0, 1)]
    pl.camera.view_angle = 22
    pl.camera.zoom(zoom)
    pl.screenshot(str(arquivo))
    pl.close()
