# Resistência das pernas, da pelve, da cintura, do peito e da cabeça

Gerado por `cad/resistencia.py`. É conta de mão, com fórmulas de viga e de junta aparafusada, peça por peça. Serve para achar o que está fraco antes de imprimir. Não substitui o ensaio da perna impressa, na etapa 3.

## Cargas

O robô pesa 16,35 kg (160 N). A conta usa dois casos:

- **Passo normal**: o peso todo numa perna, vezes 2 pelo impacto do passo, com o apoio no meio do pé; tornozelo da frente com 40% do torque que tomba o robô na ponta do pé; joelho dobrado 30°. Peso na perna: 321 N; força de lado: 0 N; biela: 104 N; tornozelo da frente: 7,1 N·m; joelho: 14,7 N·m; giro: 0,0 N·m.
- **Caso extremo**: o mesmo peso apoiado na borda de dentro do pé, com força de lado de 15% dele, e os atuadores do tornozelo, do joelho e do giro da perna todos no torque de pico ao mesmo tempo. Peso na perna: 321 N; força de lado: 48 N; biela: 700 N; tornozelo da frente: 14,0 N·m; joelho: 36,0 N·m; giro: 14,0 N·m.

Força do pino em cada orelha do berço: 169 N atrás e 321 N na frente no passo normal; 1257 N atrás e 566 N na frente no caso extremo. A orelha de trás leva mais porque a biela fica 36 mm atrás do meio da perna.

O caso extremo soma coisas que quase nunca acontecem juntas. Ele existe para mostrar o que quebra primeiro numa queda ou num tranco.

Para a cintura a carga é outra: o que fica do piso da bateria para cima, que pesa 7,5 kg com os dois braços. No passo normal: um braço esticado para a frente e o outro para o lado, cada um segurando 300 g, vezes 2 pelo tranco (5,8 N·m em cada sentido). No caso extremo: os quatro atuadores dos ombros no torque de pico ao mesmo tempo (dois empurrando para a frente e dois para o lado), força de lado de 15% do peso de cima, na altura dos ombros, e os dois atuadores de giro das pernas no pico (28,0 N·m para a frente, 28,0 N·m para o lado, 28,0 N·m de giro e 22 N de lado).

## Material e tensões admissíveis

Peças impressas em PA-CF, secas. As folhas de dados consultadas dão de 63 a 88 MPa de tração no plano das camadas e de 47 a 64 MPa entre camadas, conforme a marca. A conta parte de 70 e de 40 MPa e divide por 2:

| Esforço | Admissível |
|---|---|
| Tração, compressão e flexão no plano das camadas | 35 MPa |
| Tração entre camadas | 20 MPa |
| Corte entre camadas | 10 MPa |
| Pressão de parafuso ou pino no furo | 35 MPa |
| Parafuso de aço 8.8 (escoamento de 640 MPa dividido por 1,5) | 427 MPa |
| Parafuso de aço 10.9 (940 MPa dividido por 1,5) | 627 MPa |
| Bucha de bronze sinterizado (carga estática de catálogo) | 50 MPa |

Terminal rotular M5: 5168 N, a menor carga estática radial entre os modelos consultados.

Para a conta valer, cada peça tem de ser impressa com as camadas no sentido do esforço:

| Peça | Como imprimir | Por quê |
|---|---|---|
| Canela (casca, chapa do joelho e haste numa peça só) | com a frente da canela na mesa e a abertura de trás para cima | o esforço ao longo da perna fica no plano das camadas; o furo do pino sai de pé, redondo |
| Antepara da panturrilha | deitada | é uma chapa |
| Manivela | deitada | é uma chapa |
| Berço do tornozelo | com a orelha de trás na mesa, e suporte sob a orelha da frente | as duas orelhas e a flexão da chapa ficam no plano das camadas |
| Suporte do pé | de lado, com o perfil em L na mesa | a dobra do L não fica entre camadas |
| Chapa do pé | deitada | é uma chapa |
| Coxa e suporte do giro (chapa de fora, prateleira e disco numa peça só) | de lado, com o perfil em L na mesa | a dobra do L e a flexão da chapa de fora ficam no plano das camadas |
| Estrutura da pelve, com a caixa da bateria | com a chapa de trás na mesa, os furos dos atuadores de pé e a caixa da bateria aberta para cima | a flexão da chapa de trás e a das paredes da caixa ficam no plano das camadas, os furos saem redondos e nada precisa de suporte por baixo |
| Tampa da bateria e tampa de trás da cintura | de pé, como ficam no robô | não levam carga na conta; a face de fora sai lisa |
| Pescoço | de cabeça para baixo, com o alto da bola na mesa | a bola e a garganta sobem sem suporte, e o fundo do bolso do servo sai em ponte de 26 mm. A flexão e a torção da garganta ficam entre camadas, e a conta usa os valores mais baixos |
| Estrutura da cabeça | de cabeça para baixo, com o prato na mesa | as duas chapas sobem de pé, e a flexão delas com o torque de inclinar fica no plano das camadas |
| Estrutura do peito | com a chapa das costas na mesa e a frente aberta para cima | a flexão da chapa das costas fica no plano das camadas e os furos dos discos dos ombros saem de pé. Foi desenhada para sair sem suporte; falta conferir no fatiador o alto do furo de cada disco e a borda de baixo dos discos. A flexão dos discos fica entre camadas, e a conta usa o valor mais baixo para ela |
| Elo do quadril | deitado sobre a chapa de lado, com o disco na mesa | a torção da chapa de lado e a flexão da chapa de trás ficam no plano das camadas |

## Verificações

Folga é o admissível dividido pelo valor calculado. Abaixo de 1,0x não passa.

| Peça | Verificação | Passo normal | Folga | Caso extremo | Folga | Admissível |
|---|---|---|---|---|---|---|
| Biela | terminal rotular M5: carga radial | 104 N | mais de 20x | 700 N | 7,4x | 5168 N |
| Biela | haste roscada M5: tração | 7,3 MPa | mais de 20x | 49,3 MPa | 8,7x | 427 MPa |
| Biela | flambagem da biela inteira (carga crítica dividida por 3) | 104 N | mais de 20x | 700 N | 3,2x | 2231 N |
| Biela | parafuso M5 10.9 de cada rótula: flexão, com a força a 4 mm da peça | 65,4 MPa | 9,6x | 439 MPa | 1,4x | 627 MPa |
| Manivela | furos dos 6 parafusos M3 do flange: pressão | 2,1 MPa | 17,1x | 13,79 MPa | 2,5x | 35,0 MPa |
| Manivela | braço, na borda do flange: flexão no plano mais flexão pela biela estar 4 mm atrás | 4,4 MPa | 7,9x | 29,7 MPa | 1,2x | 35,0 MPa |
| Manivela | furo do pivô da biela (parafuso de cabeça chata): pressão | 2,7 MPa | 13,0x | 18,13 MPa | 1,9x | 35,0 MPa |
| Manivela | plástico sob a arruela de 15 mm da rótula, com 2 kN de aperto | 14,36 MPa | 2,4x | 21,7 MPa | 1,6x | 35,0 MPa |
| Berço | orelha de trás (11 mm): flexão na raiz | 3,4 MPa | 10,4x | 24,9 MPa | 1,4x | 35,0 MPa |
| Berço | orelha da frente (8 mm): flexão na raiz | 8,8 MPa | 4,0x | 15,42 MPa | 2,3x | 35,0 MPa |
| Berço | furo do pino na orelha de trás: pressão | 1,9 MPa | 18,2x | 14,28 MPa | 2,5x | 35,0 MPa |
| Berço | furo do pivô da biela na orelha de trás: pressão | 1,8 MPa | 19,7x | 11,94 MPa | 2,9x | 35,0 MPa |
| Berço | chapa de 10 mm entre as orelhas e os parafusos do atuador: flexão | 7,1 MPa | 4,9x | 22,9 MPa | 1,5x | 35,0 MPa |
| Berço | parafuso M3 da carcaça mais puxado: plástico sob arruela de 7 mm | 1,9 MPa | 18,0x | 6,3 MPa | 5,6x | 35,0 MPa |
| Pino | parafuso M8 10.9: flexão entre a orelha de trás e a bucha | 45,5 MPa | 13,8x | 338 MPa | 1,9x | 627 MPa |
| Pino | parafuso M8: corte | 3,4 MPa | mais de 20x | 25,0 MPa | 14,5x | 363 MPa |
| Pino | bucha de bronze 8 x 12 x 12: pressão | 4,2 MPa | 11,8x | 22,6 MPa | 2,2x | 50,0 MPa |
| Canela | olhal, em volta da bucha: pressão | 2,8 MPa | 12,4x | 15,07 MPa | 2,3x | 35,0 MPa |
| Canela | haste de 32 x 24 mm acima do pino: flexão (a biela fica 36 mm atrás) mais compressão | 3,2 MPa | 11,0x | 10,9 MPa | 3,2x | 35,0 MPa |
| Canela | haste: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 3,5 MPa | 2,9x | 10,0 MPa |
| Canela | antepara: furos dos 4 parafusos M3 do atuador lateral: pressão | 2,0 MPa | 17,9x | 13,12 MPa | 2,7x | 35,0 MPa |
| Canela | casca de 2,5 mm na panturrilha: flexão nos dois sentidos mais compressão, somadas | 2,2 MPa | 15,6x | 7,1 MPa | 4,9x | 35,0 MPa |
| Canela | casca na panturrilha: torção, com a antepara fechando a seção | 0,0 MPa | mais de 20x | 0,9 MPa | 11,2x | 10,0 MPa |
| Canela | pescoço da chapa de fora, abaixo do joelho, com o reforço (15 mm): flexão | 3,3 MPa | 10,5x | 15,9 MPa | 2,2x | 35,0 MPa |
| Canela | disco de 13 mm preso ao atuador do joelho, na linha dos 2 parafusos de baixo, descontados os furos e os rebaixos das cabeças: flexão | 4,3 MPa | 8,2x | 23,4 MPa | 1,5x | 35,0 MPa |
| Canela | 2 parafusos M3 de baixo do disco do joelho: plástico sob arruela de 7 mm | 4,4 MPa | 7,9x | 24,3 MPa | 1,4x | 35,0 MPa |
| Canela | os mesmos parafusos M3, classe 8.8: tração | 25,9 MPa | 16,5x | 142 MPa | 3,0x | 427 MPa |
| Coxa | chapa de fora, do joelho à prateleira do giro, no pior ponto: flexão | 7,1 MPa | 4,9x | 27,2 MPa | 1,3x | 35,0 MPa |
| Coxa | chapa de fora: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 5,0 MPa | 2,0x | 10,0 MPa |
| Coxa | prateleira de 14 mm sob o atuador de giro, no canto com a chapa de fora: flexão | 4,5 MPa | 7,8x | 20,9 MPa | 1,7x | 35,0 MPa |
| Coxa | 6 parafusos M3 8.8 do flange do atuador de giro: tração no mais puxado | 72,7 MPa | 5,9x | 226 MPa | 1,9x | 427 MPa |
| Suporte do giro | prateleira de 14 mm, na linha dos 2 parafusos M3 mais perto da chapa de fora, descontados furos e rebaixos: flexão | 3,3 MPa | 10,7x | 23,6 MPa | 1,5x | 35,0 MPa |
| Suporte do giro | 2 parafusos M3 mais puxados da carcaça do atuador de giro: plástico sob arruela de 7 mm | 5,8 MPa | 6,0x | 18,06 MPa | 1,9x | 35,0 MPa |
| Suporte do giro | chapa de fora, do atuador de giro ao quadril, no pior ponto: flexão | 5,6 MPa | 6,2x | 25,3 MPa | 1,4x | 35,0 MPa |
| Suporte do giro | 6 parafusos M4 8.8 do flange do atuador da frente do quadril: tração no mais puxado | 11,16 MPa | mais de 20x | 124 MPa | 3,5x | 427 MPa |
| Elo do quadril | chapa de lado de 13 mm, entre o atuador e a chapa de trás: torção com o momento de lado | 1,9 MPa | 10,9x | 14,78 MPa | 1,4x | 20,3 MPa |
| Elo do quadril | 2 parafusos M3 mais puxados do disco, na carcaça do atuador da frente: plástico sob arruela de 7 mm | 3,9 MPa | 8,9x | 31,2 MPa | 1,1x | 35,0 MPa |
| Elo do quadril | chapa de trás de 12 mm: flexão, com o peso descendo à frente dela | 17,58 MPa | 2,0x | 22,7 MPa | 1,5x | 35,0 MPa |
| Elo do quadril | chapa de trás: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 5,9 MPa | 1,7x | 10,0 MPa |
| Elo do quadril | 6 parafusos M4 8.8 do flange do atuador lateral do quadril: tração no mais puxado | 60,4 MPa | 7,1x | 82,3 MPa | 5,2x | 427 MPa |
| Pelve | parafuso M3 8.8 mais puxado da carcaça do atuador lateral do quadril, contando só os 4 que têm o bloco logo à frente: tração | 66,5 MPa | 6,4x | 126 MPa | 3,4x | 427 MPa |
| Pelve | o mesmo parafuso: plástico sob arruela de 7 mm | 11,37 MPa | 3,1x | 21,6 MPa | 1,6x | 35,0 MPa |
| Pelve | chapa de trás de 10 mm, do parafuso mais puxado até o bloco (4 mm), descontado o rebaixo da cabeça: flexão | 8,8 MPa | 4,0x | 16,68 MPa | 2,1x | 35,0 MPa |
| Pelve | furos dos 8 parafusos M3 na chapa de trás: pressão, com o torque de abrir a perna e o peso | 2,0 MPa | 17,6x | 6,4 MPa | 5,4x | 35,0 MPa |
| Cintura | as duas paredes de lado da caixa da bateria, na base: flexão nos dois sentidos mais compressão, somadas | 0,4 MPa | mais de 20x | 1,7 MPa | mais de 20x | 35,0 MPa |
| Cintura | uma parede de lado sozinha, dobrando para o lado com a força de lado, sem a ajuda do teto nem das tampas: flexão | 0,0 MPa | mais de 20x | 0,9 MPa | mais de 20x | 35,0 MPa |
| Cintura | paredes de lado: corte com o giro do tronco (entre camadas) | 0,0 MPa | mais de 20x | 0,6 MPa | 15,9x | 10,0 MPa |
| Cintura | piso de 4 mm sob a bateria, apoiado nas duas paredes: flexão com o peso dela | 0,8 MPa | mais de 20x | 0,8 MPa | mais de 20x | 35,0 MPa |
| Peito | parafuso M3 8.8 mais puxado da carcaça do atuador da frente do ombro, com o braço abrindo para o lado: tração | 10,82 MPa | mais de 20x | 36,4 MPa | 11,7x | 427 MPa |
| Peito | o mesmo parafuso: plástico sob arruela de 7 mm | 1,9 MPa | 18,9x | 6,2 MPa | 5,6x | 35,0 MPa |
| Peito | disco do ombro de 8 mm, do parafuso mais puxado até a borda (6 mm), descontado o rebaixo da cabeça: flexão (entre camadas) | 3,1 MPa | 6,5x | 10,3 MPa | 1,9x | 20,0 MPa |
| Peito | furos dos 6 parafusos M3 no disco do ombro: pressão, com o torque de levantar o braço e o peso dele | 1,5 MPa | mais de 20x | 5,8 MPa | 6,1x | 35,0 MPa |
| Peito | chapa das costas de 5 mm, no meio do peito, com os dois braços abrindo para o lado ao mesmo tempo: flexão | 1,4 MPa | mais de 20x | 4,6 MPa | 7,7x | 35,0 MPa |
| Peito | parafuso M4 8.8 mais carregado entre o berço e a parede da caixa da bateria (4 de cada lado): corte | 7,3 MPa | mais de 20x | 37,7 MPa | 6,6x | 247 MPa |
| Peito | o mesmo parafuso: pressão no furo da parede da caixa, na espessura média dela, descontada a cabeça escareada | 3,0 MPa | 11,6x | 15,5 MPa | 2,3x | 35,0 MPa |
| Pescoço | garganta, de 29 mm da frente para trás: flexão nos dois sentidos mais compressão, somadas (entre camadas) | 0,1 MPa | mais de 20x | 1,1 MPa | 18,0x | 20,0 MPa |
| Pescoço | garganta: torção com o servo de giro, no círculo que cabe dentro da seção (entre camadas) | 0,0 MPa | mais de 20x | 1,2 MPa | 8,4x | 10,0 MPa |
| Cabeça | chapa de 3 x 20 mm presa ao disco do servo de inclinação: flexão no plano, com o torque de inclinar, mais a força de lado e o peso | 1,7 MPa | mais de 20x | 15,41 MPa | 2,3x | 35,0 MPa |
| Suporte do pé | chapa em pé de 10 x 56 mm: flexão | 11,51 MPa | 3,0x | 26,1 MPa | 1,3x | 35,0 MPa |
| Suporte do pé | 4 parafusos M4 da aba, com porca: plástico sob arruela de 9 mm | 3,9 MPa | 9,0x | 8,9 MPa | 3,9x | 35,0 MPa |
| Suporte do pé | parafuso M3 do flange mais puxado: plástico sob arruela de 7 mm | 9,0 MPa | 3,9x | 20,5 MPa | 1,7x | 35,0 MPa |

### O que ficou com menos de 1,3x no caso extremo

- Manivela, braço, na borda do flange: flexão no plano mais flexão pela biela estar 4 mm atrás: 1,2x no caso extremo e 7,9x no passo normal.
- Coxa, chapa de fora, do joelho à prateleira do giro, no pior ponto: flexão: 1,3x no caso extremo e 4,9x no passo normal.
- Elo do quadril, 2 parafusos M3 mais puxados do disco, na carcaça do atuador da frente: plástico sob arruela de 7 mm: 1,1x no caso extremo e 8,9x no passo normal.

## Casca da canela como estrutura

Da panturrilha para baixo a casca é a estrutura, com parede de 2,5 mm, impressa numa peça só com a chapa do joelho e a haste do tornozelo. A antepara de 8 mm, com o contorno de dentro da casca, segura o atuador lateral pela face e fecha a seção. A parte de trás da antepara é uma tampa aparafusada, que a conta não considera. Seções, sem a tampa:

| Altura (mm) | Largura x fundo (mm) | Área (mm²) | Módulo de flexão, frente-trás (mm³) | Módulo de flexão, lado (mm³) | Tensão no caso extremo (MPa) | Torção com a seção fechada (MPa) | Torção se a antepara não fechasse (MPa) |
|---|---|---|---|---|---|---|---|
| 140 | 59 x 70 | 850 | 10383 | 12504 | 6,6 | 0,9 | 40,2 |
| 150 | 66 x 80 | 613 | 11039 | 11075 | 7,1 | 0,7 | 37,4 |
| 166 | 70 x 83 | 592 | 10767 | 13136 | 6,9 | 0,7 | 36,2 |
| 185 | 71 x 83 | 1004 | 13117 | 17614 | 5,1 | 0,7 | 36,2 |
| 200 | 71 x 82 | 995 | 12951 | 17195 | 5,2 | 0,7 | 36,3 |

A casca com parede de 2,5 mm, do tornozelo até abaixo do joelho, pesa perto de 71 g em PA-CF.

O que essa conta supõe: a seção inteira trabalha junta (a chapa do joelho entra só de um lado, e a carga leva alguns centímetros para se espalhar); a antepara, aparafusada em volta, fecha a seção para a torção, apesar da abertura da manivela. A última coluna mostra quanto a torção sobe se ela não fechar.

## Joelho, coxa e quadril

As chapas da perna ficam só do lado de fora, e o peso desce pelo meio. No caso extremo isso dá de 31 a 44 N·m de momento de lado, do joelho ao quadril. Com as chapas de 8 mm da versão 0.15, o disco do joelho ficava em 0,7x, a chapa da coxa em 0,6x e a do suporte do giro em 0,5x. O que mudou:

- **Atuadores recuados**: o do joelho foi 6 mm para dentro e o da frente do quadril, 8 mm. A espessura a mais das chapas cresce para dentro, e a perna não alarga por fora.
- **Discos presos às carcaças** (o da canela, no joelho, e o do elo, no quadril): 13 mm. A conta desconta os furos e os rebaixos de 7,5 mm das cabeças, com arruela.
- **Chapas de fora da coxa**: enchem a casca, de dentro até 1 mm da superfície. Ficam com 13 mm de espessura média abaixo do atuador de giro e 15 mm acima dele, mais grossas no meio que nas bordas. Por fora a peça tem a forma da casca e é pintada de branco, como a canela.
- **Prateleiras do atuador de giro**: 14 mm cada, no lugar de 8. A emenda da coxa desceu 6 mm.
- **Elo do quadril**: a chapa de lado tem 13 mm e a de trás, 12 mm, engrossada para trás, por baixo da almofada branca. Com 8 mm, a de trás já ficava no limite no passo normal, porque o peso desce 7 cm à frente dela.

## Pelve

Os dois atuadores laterais do quadril ficam lado a lado, a 16 mm um do outro, com a saída para trás. Uma peça só segura os dois e leva o peso do tronco até eles:

- **Chapa de trás** de 10 mm, onde cada atuador é aparafusado pela face, com 8 parafusos M3. Para ela ter essa espessura, os dois atuadores foram 2 mm para a frente.
- **Bloco** à frente da chapa, com um furo de 90 mm para cada atuador, que entra pela frente. Entre os dois furos sobra a espinha do meio, com 10 mm no ponto mais estreito; ela continua 24 mm abaixo do eixo, como quilha. Do eixo para cima o bloco enche a bacia branca até 1 mm da superfície.
- **Piso da bateria**, de 4 mm, em cima. Ele é o fundo da caixa da bateria, que sai na mesma peça (ver a seção da cintura).
- **Rasgo do conector**: o conector de cada atuador aponta 45° para cima e para o meio do robô. O rasgo vai da frente do bloco até ele e serve de canal para o cabo.

O peso desce à frente da chapa de trás e tenta arrancar o atuador dela. A conta supõe que só seguram os 4 parafusos que têm o bloco logo à frente. Entre a espinha e o bloco de cima os esforços são baixos, porque ali a peça é maciça. Por baixo de cada atuador fica só o anel da chapa de trás, que a conta não aproveita.

## Cintura

A cintura é a caixa da bateria, que sai na mesma peça da estrutura da pelve: o piso, duas paredes de lado e um teto de 3,5 mm. É um tubo aberto na frente e atrás. A bateria entra pela frente, como uma gaveta, e as duas aberturas são fechadas por tampas aparafusadas. Por fora as paredes são a faixa preta da cintura:

- **Paredes de lado**: 8,5 mm de espessura no meio e 2,7 mm nas pontas, onde a faixa faz a curva (7,6 mm em média), por 108 mm de comprimento e 86 mm de altura livre. Elas nascem do bloco da pelve e da chapa de trás, sem emenda.
- **Seção da faixa**: os cantos ficaram um pouco mais cheios (expoente 5 no lugar de 4, cerca de 2 mm a mais na diagonal). Com a forma antiga, os cantos da bateria furavam a faixa. A largura e a profundidade da cintura são as mesmas.
- **Tampa da frente**: a frente da faixa, presa por 4 parafusos M3 em dois batentes de 8 mm, um sob o piso e outro sobre o teto. O batente de baixo é estreito, porque dos lados dele passam os dois atuadores do quadril na montagem.
- **Tampa de trás**: as costas da faixa, da pelve até 2 mm abaixo do mini PC, com um canal de 16 x 6 mm por dentro.
- **Caminho dos cabos**: um duto de 16 x 8 mm por cima da espinha da pelve e por baixo do piso, da frente do bloco (onde saem os cabos dos dois atuadores) até as costas; dali os cabos sobem pelo canal da tampa de trás e entram no peito por baixo do mini PC.

A conta só usa as duas paredes de lado, e supõe que o peito é preso nas duas: assim o momento de lado vira compressão numa parede e tração na outra. Os esforços são baixos, porque as paredes são largas e ficam longe uma da outra. O que manda na cintura não é a resistência das paredes, e sim o que ainda não foi desenhado: os parafusos das tampas e a fixação da bateria. A fixação do peito está na seção seguinte. A medida da bateria no modelo é a das células; com fitas, isolamento e a placa de proteção o pacote real pode ser alguns milímetros maior, e cada milímetro a mais de largura sai da espessura das paredes.

## Peito

O peito é uma peça só, como uma banheira aberta na frente. Ela fica por dentro da casca branca, a 1 mm da superfície, e segura os dois atuadores da frente dos ombros, o servo de giro do pescoço e o mini PC:

- **Chapa das costas** de 5 mm, do teto da caixa da bateria até o alto do peito. O mini PC encosta nela por trás.
- **Disco do ombro**, de 8 mm, de cada lado: fecha a ponta da banheira. O atuador é aparafusado nele pela face, com 6 parafusos M3, e a saída passa pelo furo do meio, para o braço.
- **Berço** por baixo de cada atuador: enche o espaço entre o arco de baixo do peito e o corpo do atuador, e desce por fora da parede da caixa da bateria. Atrás do eixo do ombro ele sobe 15 mm acima dele; à frente fica abaixo do atuador, que entra reto pela frente.
- **Parede** de 4 mm que acompanha a casca por dentro, dos discos à chapa das costas e de um ombro ao outro por cima, com o furo do pescoço.
- **Prateleira e duas nervuras** de 4 mm para o servo de giro do pescoço, presas na chapa das costas. O servo entra por cima.
- **Fixação na cintura**: 4 parafusos M4 de cada lado, de dentro da caixa da bateria para o berço, a 24 mm à frente e atrás do eixo dos ombros, nas alturas de 660 e 678 mm. Só dá para apertar com a bateria fora.

A conta supõe que o torque de cada ombro desce pelo berço do lado dele até a parede da caixa, sem passar pelo meio do peito: a peça é aberta na frente e torce com facilidade de um ombro para o outro. Quando os dois braços abrem para o lado ao mesmo tempo, os dois momentos se anulam pela chapa das costas, e é essa a linha da chapa na tabela. Nos parafusos da cintura a conta soma o pior de cada esforço no mesmo parafuso. Os furos dos parafusos, os insertos de rosca e a fixação do mini PC e do servo do pescoço não estão no modelo.

## Pescoço e cabeça

A carga aqui é pequena. No passo normal: o peso da cabeça (450 g) vezes 2, com ela inclinada 30° (0,3 N·m no eixo de inclinação). No caso extremo: o mesmo peso, com força de lado de 15% dele, e os dois servos do pescoço travados no torque máximo (2,9 N·m cada). São duas peças:

- **Pescoço**: gira com o servo de giro, que fica dentro do peito. Embaixo é uma coluna de 38 mm, aparafusada no disco desse servo. Em cima é uma bola de 54 mm, centrada no eixo de inclinação, com um bolso onde o servo de inclinação entra por cima. Entre as duas fica a garganta: a metade da frente da coluna afina em cone, até 29 mm da frente para trás, para a borda da cabeça passar quando ela olha para baixo. Atrás, um canal de 10 mm de largura leva os cabos da cabeça para baixo.
- **Estrutura da cabeça**: duas chapas de 3 mm descem até o eixo de inclinação, uma de cada lado do pescoço. A da esquerda é aparafusada no disco de saída do servo; a da direita gira num pino M4 preso na bola. Em cima elas são unidas pelo prato de 4 mm, que passa por cima do servo e vai até a casca. A casca, a câmera e o alto-falante são presos nele.
- **Soquete**: por baixo, a casca da cabeça tem um furo redondo em volta da bola, com 1 mm de folga. Como a bola é centrada no eixo, o furo continua fechado por ela quando a cabeça inclina.

O pescoço e a cabeça sobram em todas as linhas da tabela. O que essa conta não cobre é a queda do robô sobre a cabeça, que só se resolve com ensaio. Os furos dos parafusos dos discos dos servos e os da carcaça do servo de inclinação não estão no modelo: não achei a posição deles nas folhas de dados do servo.

## O que a conta não fecha: os rolamentos dos atuadores

Nos atuadores abaixo, a peça presa ao flange puxa de lado, e esse esforço passa pelo rolamento de saída. Os manuais não dizem quanto ele aguenta de lado. Reforçar as chapas não muda esses números.

| Atuador | Passo normal: força (N) | Momento de lado (N·m) | Caso extremo: força (N) | Momento de lado (N·m) |
|---|---|---|---|---|
| Tornozelo, lado (RobStride 00) | 104 | 1,1 | 700 | 7,7 |
| Tornozelo, frente (RobStride 00) | 321 | 10,74 | 321 | 24,4 |
| Joelho (RobStride 06) | 321 | 6,9 | 321 | 32,8 |
| Giro do quadril (RobStride 00); a força é ao longo do eixo | 321 | 14,8 | 321 | 46,0 |
| Quadril, frente (RobStride 06) | 321 | 3,5 | 321 | 39,0 |
| Quadril, lado (RobStride 06) | 321 | 19,08 | 321 | 26,0 |
| Ombro, frente (RobStride 00) | 41 | 4,7 | 41 | 15,84 |
| Ombro, lado (RobStride 00) | 41 | 2,9 | 41 | 14,0 |
| Pescoço, giro (STS3215); a força é ao longo do eixo | 9 | 0,3 | 9 | 3,0 |

É para medir na bancada (etapa 2) e perguntar ao fabricante. Regra para o tornozelo lateral: se o rolamento do RobStride 00 não aguentar a força da biela, entram duas bielas, uma de cada lado do eixo, que dão torque puro e metade da força em cada uma.

