"""Confere o modelo do simulador contra o CAD e contra a conta de mão.

Uso (na raiz do repositório), depois de cad\\exportar_mujoco.py:
    .venv\\Scripts\\python sim\\conferir_modelo.py

Lê sim/modelo/cena.xml, o que o CAD calculou (sim/modelo/referencia_cad.json)
e as contas de spec/dimensionamento.py. Escreve sim/saida/relatorio.md e a
imagem docs/imagens/simulador.png, e termina com erro se algum teste falhar.

Para ver o robô e mexer as juntas:
    .venv\\Scripts\\python -m mujoco.viewer --mjcf sim\\modelo\\cena.xml

Testes (docs/05-simulador-e-treino.md, seção 3.8):
  1. Massa total igual à do CAD, com diferença menor que 1 g.
  2. Centro de massa em pé a menos de 1 mm do que o CAD calcula.
  3. Posição e direção das 20 juntas iguais às do CAD.
  4. Nas poses de teste das pernas, o centro de cada sola a menos de 1 mm.
  5. Na pose de partida, com as juntas presas pela rigidez de teste, o robô
     fica em pé por 10 s.
  6. Torques parados dentro de 15% da conta de mão, em três casos.
"""
import json
import math
import sys
from datetime import date
from pathlib import Path

import mujoco
import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "spec"))
import dimensionamento as dim  # noqa: E402

MODELO = AQUI / "modelo"
SAIDA = AQUI / "saida"
G = dim.G

TOLERANCIA_MASSA = 0.001      # kg
TOLERANCIA_POSICAO = 1.0      # mm
TOLERANCIA_EIXO = 0.01        # mm, do ponto do CAD até a linha do eixo no modelo
TOLERANCIA_TORQUE = 0.15      # fração
TEMPO_EM_PE = 10.0            # s
INCLINACAO_MAXIMA = 10.0      # graus
DESCIDA_MAXIMA = 20.0         # mm
# O teste em pé usa a rigidez dos atuadores multiplicada por este fator. Com a
# rigidez de partida (40 e 20 N·m/rad) o joelho cede cerca de 5° sob o peso e o
# robô tomba para trás: ela é pensada para a rede, que corrige a pose o tempo
# todo. 5x dá 200 e 100 N·m/rad, dentro do que os atuadores aceitam.
RIGIDEZ_DE_TESTE = 5
FATORES_DE_RIGIDEZ = (1, 2, 3, 5)


def pose(modelo, dados, nome):
    mujoco.mj_resetDataKeyframe(modelo, dados,
                                mujoco.mj_name2id(modelo, mujoco.mjtObj.mjOBJ_KEY, nome))
    mujoco.mj_forward(modelo, dados)


def por_junta(modelo, dados, angulos_em_graus):
    for nome, graus in angulos_em_graus.items():
        dados.qpos[modelo.joint(nome).qposadr[0]] = math.radians(graus)
    mujoco.mj_forward(modelo, dados)


def corpos_abaixo(modelo, corpo):
    """O corpo e todos os que vêm depois dele na cadeia."""
    raiz = modelo.body(corpo).id
    ids = []
    for i in range(modelo.nbody):
        j = i
        while j != 0 and j != raiz:
            j = modelo.body_parentid[j]
        if j == raiz:
            ids.append(i)
    return ids


def momento_da_gravidade(modelo, dados, junta, corpos, extras=()):
    """Torque que o peso de `corpos` faz em volta do eixo da junta, na pose
    atual (N·m). extras: lista de (massa em kg, posição no mundo em m)."""
    j = modelo.joint(junta).id
    ponto, eixo = dados.xanchor[j], dados.xaxis[j]
    peso = np.array([0.0, 0.0, -G])
    total = np.zeros(3)
    for i in corpos:
        total += np.cross(dados.xipos[i] - ponto, modelo.body_mass[i] * peso)
    for massa, posicao in extras:
        total += np.cross(np.asarray(posicao) - ponto, massa * peso)
    return float(total @ eixo)


def conta_de_mao(junta, comeco):
    for nome, _, postura, estatico, _ in dim.torques():
        if nome == junta and postura.startswith(comeco):
            return estatico, postura
    raise KeyError((junta, comeco))


# ---------------------------------------------------------------------- testes
def teste_massa(modelo, ref):
    massa = float(modelo.body_mass.sum())
    erro = abs(massa - ref["massa_total"])
    return erro < TOLERANCIA_MASSA, [
        ("Massa total", f"{massa:.3f} kg", f"{ref['massa_total']:.3f} kg", f"{erro * 1000:.2f} g")]


def teste_centro_de_massa(modelo, dados, ref):
    linhas, certo = [], True
    for chave, rotulo, quadro in (("centro_de_massa_juntas_em_zero", "Juntas em zero", "zero"),
                                  ("centro_de_massa_em_pe", "Em pé, braços em repouso", "em_pe")):
        pose(modelo, dados, quadro)
        cm = dados.subtree_com[modelo.body("tronco").id] * 1000
        erro = float(np.linalg.norm(cm - np.array(ref[chave])))
        certo &= erro < TOLERANCIA_POSICAO
        linhas.append((rotulo, "(%.1f, %.1f, %.1f) mm" % tuple(cm),
                       "(%.1f, %.1f, %.1f) mm" % tuple(ref[chave]), f"{erro:.3f} mm"))
    return certo, linhas


def teste_eixos(modelo, dados, ref, juntas):
    pose(modelo, dados, "zero")
    pior_ponto, pior_angulo = 0.0, 0.0
    for junta, eixo in zip(juntas, ref["eixos"]):
        j = modelo.joint(junta["nome"]).id
        direcao = np.array(eixo["direcao"], dtype=float)
        direcao /= np.linalg.norm(direcao)
        desvio = math.degrees(math.acos(min(1.0, float(dados.xaxis[j] @ direcao))))
        # distância do ponto do CAD até a linha do eixo no modelo
        d = np.array(eixo["ponto"]) - dados.xanchor[j] * 1000
        fora = float(np.linalg.norm(d - (d @ dados.xaxis[j]) * dados.xaxis[j]))
        pior_ponto, pior_angulo = max(pior_ponto, fora), max(pior_angulo, desvio)
    certo = pior_ponto < TOLERANCIA_EIXO and pior_angulo < 0.001
    return certo, [(f"{len(juntas)} juntas: pior posição e pior direção",
                    f"{pior_ponto:.4f} mm e {pior_angulo:.4f}°", "0", "")]


def teste_poses(modelo, dados, ref, juntas):
    nomes = [j["nome"] for j in juntas if j["membro"] == "perna"]
    esq = [nome for nome in nomes if nome.endswith("_e")]
    dir_ = [nome for nome in nomes if nome.endswith("_d")]
    linhas, certo = [], True
    for p in ref["poses"]:
        pose(modelo, dados, "zero")
        angulos = dict(zip(esq, p["esq"])) | dict(zip(dir_, p["dir"]))
        fora = [nome for nome, graus in angulos.items()
                if not (modelo.joint(nome).range[0] - 1e-6 <= math.radians(graus)
                        <= modelo.joint(nome).range[1] + 1e-6)]
        por_junta(modelo, dados, angulos)
        erro = max(float(np.linalg.norm(dados.site(s).xpos * 1000 - np.array(p[s])))
                   for s in ("sola_e", "sola_d"))
        passou = erro < TOLERANCIA_POSICAO and not fora
        certo &= passou
        nota = "fora do limite: " + ", ".join(fora) if fora else ""
        linhas.append((p["nome"], f"{erro:.3f} mm", "sim" if passou else "NÃO", nota))
    return certo, linhas


def simular_em_pe(fator):
    """Robô na pose de partida, com as juntas presas pela rigidez dos atuadores
    multiplicada por `fator` (o amortecimento vai com a raiz dele). Devolve
    quando caiu (None = não caiu), a maior inclinação, quanto o tronco desceu,
    onde ficou o centro de massa e o torque de cada junta no fim."""
    modelo = mujoco.MjModel.from_xml_path(str(MODELO / "cena.xml"))
    modelo.actuator_gainprm[:, 0] *= fator
    modelo.actuator_biasprm[:, 1] *= fator
    modelo.actuator_biasprm[:, 2] *= math.sqrt(fator)
    dados = mujoco.MjData(modelo)
    pose(modelo, dados, "partida")
    tronco = modelo.body("tronco").id
    z0 = float(dados.xpos[tronco][2])
    sola0 = max(float(dados.site(s).xpos[2]) for s in ("sola_e", "sola_d")) * 1000
    caiu, pior = None, 0.0
    for _ in range(int(round(TEMPO_EM_PE / modelo.opt.timestep))):
        mujoco.mj_step(modelo, dados)
        cima = dados.site("imu").xmat.reshape(3, 3)[2, 2]
        pior = max(pior, math.degrees(math.acos(max(-1.0, min(1.0, cima)))))
        if pior > INCLINACAO_MAXIMA:
            caiu = dados.time
            break
    forca = {modelo.actuator(i).name: float(dados.actuator_force[i]) for i in range(modelo.nu)}
    return {"caiu": caiu, "inclinacao": pior, "sola0": sola0,
            "desce": (z0 - float(dados.xpos[tronco][2])) * 1000,
            "cm_x": float(dados.subtree_com[tronco][0]) * 1000, "forca": forca}


def teste_em_pe():
    """Passa se o robô fica em pé com a rigidez de teste. Com a rigidez de
    partida ele não fica, e isso é esperado: ver a nota no relatório."""
    linhas, teste = [], None
    for fator in FATORES_DE_RIGIDEZ:
        r = simular_em_pe(fator)
        if fator == RIGIDEZ_DE_TESTE:
            teste = r
        linhas.append((f"{fator:g}x" + (" (teste)" if fator == RIGIDEZ_DE_TESTE else "")
                       + (" (partida)" if fator == 1 else ""),
                       f"cai em {r['caiu']:.2f} s" if r["caiu"] else "fica em pé",
                       f"{r['inclinacao']:.1f}°" if not r["caiu"] else "",
                       f"{r['desce']:.1f} mm" if not r["caiu"] else "",
                       f"{r['cm_x']:+.1f} mm" if not r["caiu"] else ""))
    certo = (teste["caiu"] is None and abs(teste["desce"]) < DESCIDA_MAXIMA
             and abs(teste["sola0"] - 1.5) < 0.1)
    return certo, linhas, teste["forca"]


def teste_torques(modelo, dados, forca_em_pe):
    linhas, certo = [], True

    def comparar(rotulo, valor, junta, comeco, nota=""):
        nonlocal certo
        mao, _ = conta_de_mao(junta, comeco)
        desvio = abs(valor) / mao - 1
        passou = abs(desvio) <= TOLERANCIA_TORQUE
        certo &= passou
        linhas.append((rotulo, f"{abs(valor):.2f} N·m", f"{mao:.2f} N·m", f"{desvio * 100:+.0f}%",
                       "sim" if passou else "NÃO", nota))

    # 1. joelho, nas duas pernas, joelhos a 30°: o peso de tudo o que fica
    #    acima dos dois joelhos, metade em cada um
    pose(modelo, dados, "partida")
    abaixo = set(corpos_abaixo(modelo, "canela_e")) | set(corpos_abaixo(modelo, "canela_d"))
    acima = [i for i in range(1, modelo.nbody) if i not in abaixo]
    joelho = momento_da_gravidade(modelo, dados, "joelho_e", acima) / 2
    comparar("Joelho, nas duas pernas, joelhos a 30°", joelho, "Joelho", "em pé nas duas pernas",
             f"no teste em pé, com a pose já cedida: {abs(forca_em_pe['joelho_e']):.2f} N·m")

    # 2. quadril de lado, apoio na perna esquerda, corpo ereto: o peso de tudo
    #    menos a perna de apoio
    pose(modelo, dados, "em_pe")
    apoio = set(corpos_abaixo(modelo, "elo_quadril_e"))
    resto = [i for i in range(1, modelo.nbody) if i not in apoio]
    quadril = momento_da_gravidade(modelo, dados, "quadril_lado_e", resto)
    comparar("Quadril de lado, apoio em uma perna", quadril, "Quadril (lado)", "apoio em uma perna")

    # 3. ombro, braço na horizontal para o lado com a carga útil na mão. A
    #    carga fica 60 mm abaixo do punho, como na conta de mão.
    pose(modelo, dados, "zero")
    antebraco = modelo.body("antebraco_e").id
    ombro = dados.xanchor[modelo.joint("ombro_lado_e").id].copy()
    alcance = dim.L_BRACO + dim.L_ANTEBRACO + 0.06
    local = dados.xmat[antebraco].reshape(3, 3).T @ (ombro + [0, 0, -alcance] - dados.xpos[antebraco])
    por_junta(modelo, dados, {"ombro_lado_e": 90})
    carga = dados.xpos[antebraco] + dados.xmat[antebraco].reshape(3, 3) @ local
    braco = momento_da_gravidade(modelo, dados, "ombro_lado_e", corpos_abaixo(modelo, "braco_e"),
                                 extras=[(dim.CARGA_UTIL, carga)])
    comparar(f"Ombro, braço na horizontal com {dim.CARGA_UTIL * 1000:.0f} g", braco,
             "Ombro", "segurando")
    return certo, linhas


# ----------------------------------------------------------------------- imagem
def imagem(arquivo):
    """Três vistas do modelo na pose de partida: de frente e de lado, como é
    desenhado, e as caixas de colisão das pernas."""
    from PIL import Image
    modelo = mujoco.MjModel.from_xml_path(str(MODELO / "cena.xml"))
    dados = mujoco.MjData(modelo)
    pose(modelo, dados, "partida")
    largura, altura = 620, 760
    modelo.vis.global_.offwidth, modelo.vis.global_.offheight = largura, altura
    desenho = mujoco.Renderer(modelo, height=altura, width=largura)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0, 0, 0.45)
    camera.distance, camera.elevation = 1.45, -8
    opcoes = mujoco.MjvOption()
    vistas = []
    for azimute, colisao in ((145, False), (90, False), (145, True)):
        camera.azimuth = azimute
        opcoes.geomgroup[2], opcoes.geomgroup[3] = (0, 1) if colisao else (1, 0)
        desenho.update_scene(dados, camera=camera, scene_option=opcoes)
        vistas.append(desenho.render())
    desenho.close()
    Image.fromarray(np.concatenate(vistas, axis=1)).save(arquivo)


# -------------------------------------------------------------------- relatório
def tabela(cabecalho, linhas):
    saida = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    saida += ["| " + " | ".join(str(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def main():
    modelo = mujoco.MjModel.from_xml_path(str(MODELO / "cena.xml"))
    dados = mujoco.MjData(modelo)
    ref = json.loads((MODELO / "referencia_cad.json").read_text(encoding="utf-8"))
    juntas = json.loads((MODELO / "juntas.json").read_text(encoding="utf-8"))["juntas"]

    resultados = []
    partes = [
        "# Conferência do modelo do simulador",
        "",
        "Gerado por `sim/conferir_modelo.py`. Não edite à mão.",
        "",
        f"Modelo: {modelo.nbody - 1} corpos, {modelo.nu} juntas com motor, MuJoCo "
        f"{mujoco.__version__}. Referência do CAD de {ref['gerado_em']}; conferência de "
        f"{date.today().isoformat()}.",
    ]

    def secao(titulo, certo, cabecalho, linhas, texto=""):
        resultados.append((titulo, certo))
        partes.extend(["", f"## {titulo}", "", "Passou." if certo else "**Não passou.**", ""])
        if texto:
            partes.extend([texto, ""])
        partes.append(tabela(cabecalho, linhas))

    certo, linhas = teste_massa(modelo, ref)
    secao("1. Massa", certo, ("Medida", "Simulador", "CAD", "Diferença"), linhas)

    certo, linhas = teste_centro_de_massa(modelo, dados, ref)
    secao("2. Centro de massa", certo, ("Pose", "Simulador", "CAD", "Diferença"), linhas)

    certo, linhas = teste_eixos(modelo, dados, ref, juntas)
    secao("3. Eixos das juntas", certo, ("Medida", "Simulador", "CAD", ""), linhas)

    certo, linhas = teste_poses(modelo, dados, ref, juntas)
    secao("4. Poses de teste das pernas", certo, ("Pose", "Maior diferença nas solas", "Passou", "Nota"),
          linhas, "Posição do centro de cada sola no simulador contra a do CAD, com o tronco parado.")

    certo, linhas, forca = teste_em_pe()
    secao(f"5. Em pé por {TEMPO_EM_PE:.0f} s", certo,
          ("Rigidez", "Resultado", "Maior inclinação", "Tronco desceu", "Centro de massa, à frente do tornozelo"),
          linhas,
          "Pose de partida, com cada junta presa na posição pela rigidez do atuador e sem controle "
          f"de equilíbrio. Passa se o robô fica em pé com a rigidez de teste, {RIGIDEZ_DE_TESTE}x a de "
          "partida. Com a rigidez de partida ele cai, e isso é esperado: o joelho cede sob o peso, "
          "o tronco vai para trás e nada corrige. No robô quem corrige é a rede.")

    certo, linhas = teste_torques(modelo, dados, forca)
    secao("6. Torques parados", certo,
          ("Caso", "Simulador", "Conta de mão", "Diferença", "Passou", "Nota"), linhas,
          "Peso das massas do modelo em volta do eixo da junta, contra `spec/dimensionamento.py`. "
          f"Tolerância de {TOLERANCIA_TORQUE * 100:.0f}%.")

    partes.extend(["", f"## Torque de cada junta no fim do teste em pé, com a rigidez de {RIGIDEZ_DE_TESTE}x", "",
                   tabela(("Junta", "Torque (N·m)"),
                          [(nome, f"{valor:+.2f}") for nome, valor in forca.items()])])

    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / "relatorio.md").write_text("\n".join(partes) + "\n", encoding="utf-8")

    figura = RAIZ / "docs" / "imagens" / "simulador.png"
    try:
        imagem(figura)
    except Exception as erro:      # sem placa de vídeo ou sem janela: os testes valem do mesmo jeito
        print(f"Imagem não gerada: {erro}")

    for titulo, certo in resultados:
        print(("passou    " if certo else "NÃO PASSOU") + "  " + titulo)
    print(f"\nRelatório em {(SAIDA / 'relatorio.md').relative_to(RAIZ)}")
    return 0 if all(certo for _, certo in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
