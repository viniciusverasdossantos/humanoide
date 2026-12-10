# Cabos da perna e do tronco

Gerado por `cad/cabos_perna.py`. Vale para a perna esquerda; a direita é espelhada. O que está aqui é o caminho desenhado e conferido no modelo. Nada foi montado: fio de verdade tem rigidez, e só o teste com as peças impressas mostra se ele se acomoda como no desenho.

## Fios

- Fios soltos de silicone, e não um cabo com capa: lado a lado eles passam em frestas em que um cabo redondo não passa.
- Energia: 2 fios 18 AWG, 2,3 mm cada. CAN: 2 fios 26 AWG, 1,3 mm cada. As duas medidas são estimativas.
- Os quatro lado a lado medem 7,2 x 2,3 mm; em duas camadas, 4,6 x 3,6 mm; juntos e redondos, com malha, cerca de 5,0 mm.
- A bitola de 18 AWG é uma escolha a conferir com a corrente dos seis atuadores da perna, que passa toda pelo trecho de cima.
- Cada atuador tem um conector só. O cabo passa de atuador em atuador, e ao lado de cada plugue ele tem uma derivação: uma emenda em Y, a fazer e isolar na montagem.

## Espirais

Nas três juntas de eixo deitado com mais curso, a fita fica enrolada em volta do cubo da peça movida (36 mm), dentro do furo central da chapa em que o atuador é preso, como uma mola de relógio. É o arranjo do colar do ombro. O comprimento é o que deixa a mesma sobra nas duas pontas do curso.

| Junta | Curso | Parede | Fundura | Fita | Voltas, toda no cubo | Voltas, toda na parede | Voltas em uso | Sobra em cada ponta |
|---|---|---|---|---|---|---|---|---|
| Quadril, lado | 50° | 52,4 mm | 8,5 mm | 192 mm | 1,53 | 1,24 | 1,32 a 1,46 | 25° |
| Quadril, frente | 130° | 62,0 mm | 11,5 mm | 301 mm | 2,28 | 1,66 | 1,79 a 2,15 | 47° |
| Joelho | 120° | 62,0 mm | 11,5 mm | 272 mm | 2,09 | 1,49 | 1,62 a 1,96 | 47° |

A fita tem 7,2 mm de largura e o passo de uma volta para a seguinte foi tomado como 2,6 mm. O menor raio de curva é o do cubo, 18 mm. Com o furo central aumentado para a espiral, os discos do elo do quadril e da canela deixam de centrar no ressalto de 52 mm do atuador: quem posiciona o atuador são os 8 parafusos da carcaça.

## Trechos, com as juntas em zero

| Trecho | Vai com | Comprimento | Atravessa alguma peça? |
|---|---|---|---|
| Cintura: boca do duto | pelve | 13 mm | não |
| Cintura: canal da tampa de trás, até a janela | pelve | 51 mm | não |
| Derivação do atuador lateral do quadril (pelo duto) | pelve | 91 mm | não |
| Pelve: rasgo de saída da espiral | pelve | 7 mm | não |
| Pelve: canaleta da chapa de trás, até o duto | pelve | 24 mm | não |
| Espiral do lado do quadril (fita) | elo do quadril | 192 mm | não |
| Elo do quadril: canaleta da chapa de trás | elo do quadril | 30 mm | não |
| Elo do quadril: da canaleta ao atuador da frente | elo do quadril | 25 mm | não |
| Elo do quadril: por trás do corpo do atuador da frente (fita) | elo do quadril | 57 mm | não |
| Derivação do atuador da frente do quadril | elo do quadril | 7 mm | não |
| Elo do quadril: deitado no corpo do atuador, até o rasgo do disco | elo do quadril | 41 mm | não |
| Elo do quadril: rasgo do disco | elo do quadril | 13 mm | não |
| Espiral da frente do quadril (fita) | suporte do giro | 301 mm | não |
| Suporte do giro: canaleta, do cubo para trás | suporte do giro | 12 mm | não |
| Suporte do giro: por trás da chapa, até o atuador de giro | suporte do giro | 65 mm | não |
| Derivação do atuador de giro | suporte do giro | 8 mm | não |
| Suporte do giro: do atuador de giro ao trecho solto | suporte do giro | 17 mm | não |
| Solto, giro da coxa | coxa | 57 mm | não |
| Coxa: do giro à canaleta do joelho | coxa | 55 mm | não |
| Coxa: canaleta, até o cubo do joelho | coxa | 36 mm | não |
| Espiral do joelho (fita) | canela | 272 mm | não |
| Canela: rasgo do disco | canela | 13 mm | não |
| Canela: deitado no corpo do atuador do joelho | canela | 42 mm | não |
| Canela: em volta da tampa do atuador do joelho, até embaixo do plugue | canela | 45 mm | não |
| Derivação do atuador do joelho | canela | 11 mm | não |
| Derivação do atuador lateral do tornozelo | canela | 35 mm | não |
| Canela: do joelho à parede de dentro | canela | 17 mm | não |
| Canela: deitado na parede, ao lado do atuador lateral do tornozelo (fita) | canela | 41 mm | não |
| Canela: pelo canto de baixo, até o furo do piso | canela | 18 mm | não |
| Canela: ao lado da haste do tornozelo | canela | 31 mm | não |
| Solto, lado do tornozelo | berço do tornozelo | 34 mm | não |
| Berço: deitado no atuador da frente do tornozelo, até o plugue (fita) | berço do tornozelo | 59 mm | não |
| Derivação do atuador da frente do tornozelo | berço do tornozelo | 9 mm | não |

Do alto do canal da cintura ao último atuador, sem as derivações: 1,57 m por perna, mais a sobra dos dois trechos soltos. Do canal ao barramento de energia, embaixo do mini PC, o caminho está em [`cabos-tronco.md`](cabos-tronco.md).

## Trechos presos, com as juntas no curso

Cada trecho preso foi girado junto com a peça dele, uma junta de cada vez, em quatro pontos do curso, e conferido contra as peças do outro lado da junta. A manivela e a biela do tornozelo ficam do lado de fora da perna, longe dos cabos, e entram paradas nesta conferência.

Nenhum encosta em peça nenhuma.

## Trechos soltos, ao longo do curso da junta

O trecho é conferido esticado, que é como ele fica nas pontas do curso. No meio do curso ele sobra e faz uma barriga, que o modelo não desenha.

| Junta | Curso | Esticado: menor e maior | Cortar com | Sobra no repouso | Sobra máxima | Atravessa alguma peça? |
|---|---|---|---|---|---|---|
| Quadril, giro | -30° a 30° | 57 e 61 mm | 64 mm | 7 mm | 7 mm | não |
| Tornozelo, lado | -20° a 20° | 34 e 37 mm | 39 mm | 4 mm | 5 mm | não |

## Cabos e cascas

A casca da coxa é tratada como uma parede de 1 mm por dentro do contorno de fora, e a da canela, de 2,5 mm. Cada trecho foi conferido contra a casca da própria peça e contra a da peça vizinha, esta com a junta em sete pontos do curso. Onde a casca tem uma abertura, não há parede. As pontas de cada casca ficam de fora: na prévia elas são volumes fechados, e de verdade são abertas para a peça vizinha. As luvas brancas das juntas e o sapato são peças de verdade no modelo e entram nas tabelas de cima. A almofada do quadril e a casca da pelve são volumes fechados na prévia e não foram conferidas.

Nenhum trecho entra na parede de nenhuma casca.

## Pontos apertados e o que fica à vista

- **Atrás do atuador da frente do quadril**: a fita passa deitada entre o corpo do atuador e a chapa de trás do elo. Entre as orelhas do atuador (44 mm do eixo) e a chapa (47 mm) sobram 3 mm para 2,3 mm de fio.
- **Atuador lateral do tornozelo**: ele enche a canela. Pela frente dele sobram 2,2 mm até a parede e, do lado de dentro da perna, 2,5 mm. Os fios descem lado a lado por esse lado, deitados na parede, que ali tem um rebaixo de 1,0 mm de fundura, 12 mm de largura e 25 mm de altura: o vão passa a 3,5 mm para 2,3 mm de fio, e a parede fica com 1,5 mm nesse trecho. O rebaixo é um parâmetro: a casca da canela ainda é um volume fechado no modelo, e ele só entra no sólido quando a casca de verdade for desenhada.
- **Atuador da frente do tornozelo**: o sapato deixa 3,5 mm livres em volta dele. Os fios descem lado a lado, deitados no corpo, com 2,3 mm.
- **À vista**: o plugue do joelho, embaixo da tampa do atuador, do lado de dentro do joelho; os fios entre a gola da canela e o sapato, do lado de dentro do tornozelo; e a fita no corpo dos atuadores do quadril e do joelho, atrás e embaixo, onde a luva branca é aberta.
- **Não conferido**: a resistência da parede da canela no rebaixo; a dobra dos fios na entrada e na saída de cada rasgo; e as presilhas que seguram os trechos presos.

