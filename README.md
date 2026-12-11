# Humanoide de 90 cm

Robô humanoide bípede de 90 cm com estrutura e carenagem impressas em 3D, atuadores comprados prontos e visual de carenagem branca com visor preto. Qualquer peça impressa que quebrar pode ser reimpressa.

Estado: especificação na versão 0.30; modelo 3D de layout do robô inteiro, conferido com as pernas dobradas, prévia de forma da carenagem, bancada de teste dos atuadores e primeira versão do driver dos atuadores em C#, que só rodou com atuadores simulados. Nada foi comprado nem impresso ainda.

![Prévia da carenagem](docs/imagens/previa-vistas.png)

A imagem acima é a prévia de forma da carenagem sobre o esqueleto real. O estilo segue a [imagem de referência](docs/referencia/visual-alvo.png), mas as proporções são mais robustas; a comparação está na seção 9.1 da especificação.

![Esqueleto de layout](docs/imagens/esqueleto-3-4.png)

Por baixo fica o esqueleto de layout: atuadores e chapas de ligação.

## Documentos

- [Especificação técnica](docs/01-especificacao.md): dimensões, juntas, atuadores, torque, eletrônica, software, materiais, riscos e etapas.
- [Lista de materiais](docs/02-lista-de-materiais.md): peças, preços, compras por etapa e opções para cortar custo.
- [Bancada de teste](docs/03-bancada-de-teste.md): peças para imprimir, parafusos, montagem e o que medir na etapa 2.
- [Compras da etapa 2](docs/04-compras-etapa-2.md): o que comprar para a bancada, onde e por quanto.
- [Software do robô](robo/README.md): driver dos atuadores em C# e programa da bancada, ainda sem teste em hardware.
- [Imagem de referência do visual](docs/referencia/visual-alvo.png): arte conceitual, não saiu de CAD.

## Linguagens

- Software do robô e aplicativo de operação: C# com .NET 11 (ainda não começado).
- CAD e contas de dimensionamento: Python.
- Treino da caminhada em simulação: Python, na nuvem.

## Contas de dimensionamento

```
python spec/dimensionamento.py
```

Imprime massa, torque por junta e autonomia. Precisa só de Python 3. No Windows, se os acentos saírem trocados, rode antes `$env:PYTHONIOENCODING = 'utf-8'`.

As massas da estrutura no topo do arquivo são estimativas e as dos atuadores vêm dos manuais; troque pelos valores medidos depois do teste de bancada.

## CAD

O modelo é paramétrico, escrito em Python com [build123d](https://build123d.readthedocs.io). A geometria básica e as massas são lidas de `spec/dimensionamento.py`.

Preparar o ambiente (uma vez):

```
uv venv .venv --python 3.13
uv pip install --python .venv\Scripts\python.exe -r cad\requirements.txt
```

Gerar tudo (cerca de 35 segundos):

```
.venv\Scripts\python cad\gerar.py
```

| Saída | O que é |
|---|---|
| `cad/saida/esqueleto.step` | Robô inteiro, para abrir em qualquer programa de CAD |
| `cad/saida/atuador_rs06.step`, `atuador_rs00.step` | Modelos dos atuadores, com as medidas dos manuais do fabricante |
| `cad/saida/bancada/` | Peças da bancada em STEP, STL e 3MF |
| `cad/saida/relatorio.md` | Medidas, massa, centro de massa e testes de interferência, em pé, com as pernas dobradas e dos braços em repouso |
| `docs/imagens/` | Imagens do modelo |

Gerar a prévia da carenagem (cerca de dois minutos):

```
.venv\Scripts\python cad\previa.py
```

| Saída | O que é |
|---|---|
| `cad/saida/previa-carenagem.step` | Esqueleto com as cascas, para abrir em CAD. Fica fora do repositório por passar de 70 MB; `cad/previa.py` gera de novo |
| `docs/imagens/previa-vistas.png`, `previa-passo.png`, `previa-comparacao.png` | Frente, lado e costas; andando; referência ao lado da prévia |

| Arquivo | Conteúdo |
|---|---|
| `cad/humanoide/parametros.py` | Medidas do robô em milímetros |
| `cad/humanoide/atuadores.py` | Atuadores e suas furações |
| `cad/humanoide/esqueleto.py` | Posição de cada atuador e chapas de ligação |
| `cad/humanoide/cabos.py` | Fios do braço: bitolas, pontos de fixação e trechos |
| `cad/humanoide/cabos_perna.py` | Fios da perna, da pelve e da cintura: bitolas, espirais, pontos de fixação e trechos |
| `cad/humanoide/cabos_tronco.py` | Fios do tronco: do canal da cintura e da bateria ao barramento, e dele à emenda de cada braço |
| `cad/humanoide/cabos_cabeca.py` | Fios da cabeça: do prato da cabeça, por trás do pescoço, até em cima do mini PC |
| `cad/humanoide/carenagem.py` | Cascas da prévia de forma da carenagem |
| `cad/humanoide/perfil.py` | Cascas desenhadas pela silhueta e a forma da canela, que também é estrutura |
| `cad/humanoide/bancada.py` | Peças da bancada de teste |
| `cad/humanoide/render.py` | Geração das imagens |
| `cad/varrer_juntas.py` | Teste extra: varre cada junta da perna de 5 em 5° à procura de colisão (cerca de um minuto) |
| `cad/conferir_carenagem.py` | Teste das cascas da prévia com as juntas dobradas, pernas e braços (cerca de um minuto). O resultado fica em `cad/saida/carenagem-poses.md` |
| `cad/conferir_cabeca.py` | Teste do movimento da cabeça, giro e inclinação, com os braços em repouso e levantados (cerca de um minuto). O resultado fica em `cad/saida/cabeca-poses.md` |
| `cad/cabos.py` | Caminho dos cabos do braço, conferido contra as peças e as cascas no curso das juntas (cerca de dez minutos). O resultado fica em `cad/saida/cabos.md` e em `docs/imagens/cabos-braco.png` |
| `cad/cabos_perna.py` | Caminho dos cabos da perna, da pelve e da cintura, conferido do mesmo jeito (cerca de dez minutos). O resultado fica em `cad/saida/cabos-perna.md` e em `docs/imagens/cabos-perna.png` |
| `cad/cabos_tronco.py` | Caminho dos cabos dentro do tronco, conferido contra as peças, as cascas e as reservas de espaço da eletrônica (cerca de cinco minutos). O resultado fica em `cad/saida/cabos-tronco.md` e em `docs/imagens/cabos-tronco.png` |
| `cad/cabos_cabeca.py` | Caminho dos cabos da cabeça, conferido contra as peças com o pescoço virado e a cabeça inclinada (cerca de cinco minutos). O resultado fica em `cad/saida/cabos-cabeca.md` e em `docs/imagens/cabos-cabeca.png` |
| `cad/resistencia.py` | Conta de resistência das pernas, da pelve, da cintura, do peito, da cabeça e dos braços, peça por peça (segundos). O resultado fica em `cad/saida/resistencia-pernas.md` |
