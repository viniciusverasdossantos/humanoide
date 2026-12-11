# Resistência das pernas, da pelve, da cintura, do peito, da cabeça e dos braços

Gerado por `cad/resistencia.py`. É conta de mão, com fórmulas de viga e de junta aparafusada, peça por peça. Serve para achar o que está fraco antes de imprimir. Não substitui o ensaio da perna impressa, na etapa 3.

## Cargas

O robô pesa 16,77 kg (164 N). A conta usa dois casos:

- **Passo normal**: o peso todo numa perna, vezes 2 pelo impacto do passo, com o apoio no meio do pé; tornozelo da frente com 40% do torque que tomba o robô na ponta do pé; joelho dobrado 30°. Peso na perna: 329 N; força de lado: 0 N; biela: 107 N; tornozelo da frente: 7,2 N·m; joelho: 15,1 N·m; giro: 0,0 N·m.
- **Caso extremo**: o mesmo peso apoiado na borda de dentro do pé, com força de lado de 15% dele, e os atuadores do tornozelo, do joelho e do giro da perna todos no torque de pico ao mesmo tempo. Peso na perna: 329 N; força de lado: 49 N; biela: 700 N; tornozelo da frente: 14,0 N·m; joelho: 36,0 N·m; giro: 14,0 N·m.

Força do pino em cada orelha do berço: 174 N atrás e 330 N na frente no passo normal; 1261 N atrás e 570 N na frente no caso extremo. A orelha de trás leva mais porque a biela fica 36 mm atrás do meio da perna.

O caso extremo soma coisas que quase nunca acontecem juntas. Ele existe para mostrar o que quebra primeiro numa queda ou num tranco.

Para a cintura a carga é outra: o que fica do piso da bateria para cima, que pesa 7,9 kg com os dois braços. No passo normal: um braço esticado para a frente e o outro para o lado, cada um segurando 300 g, vezes 2 pelo tranco (6,0 N·m em cada sentido). No caso extremo: os quatro atuadores dos ombros no torque de pico ao mesmo tempo (dois empurrando para a frente e dois para o lado), força de lado de 15% do peso de cima, na altura dos ombros, e os dois atuadores de giro das pernas no pico (28,0 N·m para a frente, 28,0 N·m para o lado, 28,0 N·m de giro e 23 N de lado).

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
| Suporte do ombro | com o disco de trás na mesa e a luva de pé, com suporte sob o cubo | a luva trabalha como cinta e o disco como chapa, os dois no plano das camadas. A flexão e a torção do conjunto ficam entre camadas, e a conta usa os valores mais baixos |
| Braço | com o piso na mesa e a coluna de pé, com suporte sob o cubo | a flexão e a torção do piso ficam no plano das camadas, e o encosto sobe sem suporte. As da coluna ficam entre camadas, e a conta usa os valores mais baixos |
| Garfo do cotovelo | com a chapa de lado na mesa e o teto de pé | a flexão e a torção da chapa de lado ficam no plano das camadas. As do teto ficam entre camadas; por isso a cunha |
| Antebraço | com a chapa de fora na mesa e a calha aberta para cima, com suporte sob a parede de fora da calha | a flexão e a torção da chapa e a flexão das paredes da calha ficam no plano das camadas. O bolso do servo, os colares, o piso e o teto sobem de pé, sem suporte por dentro. A torção da calha fica entre camadas, e a conta usa o valor mais baixo |
| Tampa do antebraço | com a face de fora para baixo | não leva carga na conta |
| Prato do punho | deitado | é um disco |
| Palma, com o polegar | de cabeça para baixo, com o pescoço na mesa | as paredes, o polegar e o bolso do servo sobem de pé, sem suporte por dentro, e a flexão do teto fica no plano das camadas. A flexão do polegar e a tração do pescoço ficam entre camadas, e a conta usa os valores mais baixos |
| Tampa da palma | deitada | a flexão fica no plano das camadas |
| Dedos | deitados, com as costas dos dedos na mesa e os dois braços de pé | a flexão dos dedos, da barra e dos braços fica no plano das camadas. A torção da barra fica entre camadas, e a conta usa o valor mais baixo |
| Estrutura do peito | com a chapa das costas na mesa e a frente aberta para cima | a flexão da chapa das costas fica no plano das camadas e os furos dos discos dos ombros saem de pé. Foi desenhada para sair sem suporte; falta conferir no fatiador o alto do furo de cada disco e a borda de baixo dos discos. A flexão dos discos fica entre camadas, e a conta usa o valor mais baixo para ela |
| Elo do quadril | deitado sobre a chapa de lado, com o disco na mesa | a torção da chapa de lado e a flexão da chapa de trás ficam no plano das camadas |

## Verificações

Folga é o admissível dividido pelo valor calculado. Abaixo de 1,0x não passa.

| Peça | Verificação | Passo normal | Folga | Caso extremo | Folga | Admissível |
|---|---|---|---|---|---|---|
| Biela | terminal rotular M5: carga radial | 107 N | mais de 20x | 700 N | 7,4x | 5168 N |
| Biela | haste roscada M5: tração | 7,5 MPa | mais de 20x | 49,3 MPa | 8,7x | 427 MPa |
| Biela | flambagem da biela inteira (carga crítica dividida por 3) | 107 N | mais de 20x | 700 N | 3,2x | 2231 N |
| Biela | parafuso M5 10.9 de cada rótula: flexão, com a força a 4 mm da peça | 67,0 MPa | 9,3x | 439 MPa | 1,4x | 627 MPa |
| Manivela | furos dos 6 parafusos M3 do flange, nos 4,0 mm que ficam sob a cabeça: pressão | 3,7 MPa | 9,5x | 24,1 MPa | 1,5x | 35,0 MPa |
| Manivela | parafuso M3 do flange mais puxado, sem arruela: plástico sob a cabeça de 5,5 mm | 2,0 MPa | 17,7x | 12,95 MPa | 2,7x | 35,0 MPa |
| Manivela | o mesmo parafuso: a cabeça furando os 4,0 mm de plástico sob ela: corte | 0,4 MPa | mais de 20x | 2,8 MPa | 3,6x | 10,0 MPa |
| Manivela | braço, na borda do flange: flexão no plano mais flexão pela biela estar 4 mm atrás | 4,5 MPa | 7,7x | 29,7 MPa | 1,2x | 35,0 MPa |
| Manivela | furo do pivô da biela (parafuso de cabeça chata): pressão | 2,8 MPa | 12,6x | 18,13 MPa | 1,9x | 35,0 MPa |
| Manivela | plástico sob a arruela de 15 mm da rótula, com 2 kN de aperto | 14,39 MPa | 2,4x | 21,7 MPa | 1,6x | 35,0 MPa |
| Berço | orelha de trás (11 mm): flexão na raiz | 3,4 MPa | 10,2x | 25,0 MPa | 1,4x | 35,0 MPa |
| Berço | orelha da frente (8 mm): flexão na raiz | 9,0 MPa | 3,9x | 15,54 MPa | 2,3x | 35,0 MPa |
| Berço | furo do pino na orelha de trás: pressão | 2,0 MPa | 17,7x | 14,33 MPa | 2,4x | 35,0 MPa |
| Berço | furo do pivô da biela na orelha de trás: pressão | 1,8 MPa | 19,2x | 11,94 MPa | 2,9x | 35,0 MPa |
| Berço | chapa de 10 mm entre as orelhas e os parafusos do atuador: flexão | 7,3 MPa | 4,8x | 23,2 MPa | 1,5x | 35,0 MPa |
| Berço | parafuso M3 da carcaça mais puxado: plástico sob arruela de 7 mm | 2,0 MPa | 17,5x | 6,3 MPa | 5,5x | 35,0 MPa |
| Berço | o mesmo parafuso: a arruela furando os 6,0 mm de plástico sob a cabeça: corte | 0,4 MPa | mais de 20x | 1,4 MPa | 7,1x | 10,0 MPa |
| Pino | parafuso M8 10.9: flexão entre a orelha de trás e a bucha | 46,6 MPa | 13,4x | 339 MPa | 1,9x | 627 MPa |
| Pino | parafuso M8: corte | 3,5 MPa | mais de 20x | 25,1 MPa | 14,5x | 363 MPa |
| Pino | bucha de bronze 8 x 12 x 12: pressão | 4,3 MPa | 11,5x | 22,7 MPa | 2,2x | 50,0 MPa |
| Canela | olhal, em volta da bucha: pressão | 2,9 MPa | 12,1x | 15,13 MPa | 2,3x | 35,0 MPa |
| Canela | haste de 32 x 24 mm acima do pino: flexão (a biela fica 36 mm atrás) mais compressão | 3,3 MPa | 10,7x | 10,91 MPa | 3,2x | 35,0 MPa |
| Canela | haste: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 3,5 MPa | 2,9x | 10,0 MPa |
| Canela | antepara: furos dos 4 parafusos M3 do atuador lateral, nos 4,0 mm que ficam sob a cabeça: pressão | 4,0 MPa | 8,7x | 26,2 MPa | 1,3x | 35,0 MPa |
| Canela | antepara: parafuso M3 mais puxado da carcaça do atuador lateral, sem arruela: plástico sob a cabeça de 5,5 mm | 1,4 MPa | mais de 20x | 9,2 MPa | 3,8x | 35,0 MPa |
| Canela | antepara: o mesmo parafuso: a cabeça furando os 4,0 mm de plástico sob ela: corte | 0,3 MPa | mais de 20x | 1,9 MPa | 5,1x | 10,0 MPa |
| Canela | casca de 2,5 mm na panturrilha: flexão nos dois sentidos mais compressão, somadas | 2,3 MPa | 15,2x | 7,1 MPa | 4,9x | 35,0 MPa |
| Canela | casca na panturrilha: torção, com a antepara fechando a seção | 0,0 MPa | mais de 20x | 0,9 MPa | 11,2x | 10,0 MPa |
| Canela | pescoço da chapa de fora, abaixo do joelho, com o reforço (15 mm): flexão | 3,4 MPa | 10,2x | 16,31 MPa | 2,1x | 35,0 MPa |
| Canela | disco de 13 mm preso ao atuador do joelho, na linha dos 2 parafusos de baixo, descontados os furos e os rebaixos das cabeças: flexão | 4,5 MPa | 7,8x | 24,7 MPa | 1,4x | 35,0 MPa |
| Canela | 2 parafusos M3 de baixo do disco do joelho: plástico sob arruela de 7 mm | 4,5 MPa | 7,7x | 24,9 MPa | 1,4x | 35,0 MPa |
| Canela | os mesmos parafusos M3, classe 8.8: tração | 26,5 MPa | 16,1x | 146 MPa | 2,9x | 427 MPa |
| Canela | os mesmos parafusos: a arruela furando os 9,5 mm de plástico sob a cabeça: corte | 0,6 MPa | 15,7x | 3,5 MPa | 2,9x | 10,0 MPa |
| Coxa | chapa de fora, do joelho à prateleira do giro, no pior ponto, com a canaleta dos fios: flexão | 7,5 MPa | 4,7x | 28,2 MPa | 1,2x | 35,0 MPa |
| Coxa | chapa de fora: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 5,4 MPa | 1,8x | 10,0 MPa |
| Coxa | prateleira de 14 mm sob o atuador de giro, no canto com a chapa de fora: flexão | 4,6 MPa | 7,6x | 21,4 MPa | 1,6x | 35,0 MPa |
| Coxa | 6 parafusos M3 8.8 do flange do atuador de giro: tração no mais puxado | 74,7 MPa | 5,7x | 228 MPa | 1,9x | 427 MPa |
| Coxa | o mesmo parafuso: plástico sob arruela larga, de 9 mm | 6,9 MPa | 5,1x | 21,0 MPa | 1,7x | 35,0 MPa |
| Coxa | 6 parafusos M4 8.8 do flange do atuador do joelho: tração no mais puxado | 13,53 MPa | mais de 20x | 107 MPa | 4,0x | 427 MPa |
| Coxa | o mesmo parafuso: plástico sob arruela de 9 mm | 2,5 MPa | 14,3x | 19,43 MPa | 1,8x | 35,0 MPa |
| Suporte do giro | prateleira de 14 mm, na linha dos 2 parafusos M3 mais perto da chapa de fora, descontados furos e rebaixos: flexão | 3,6 MPa | 9,8x | 25,6 MPa | 1,4x | 35,0 MPa |
| Suporte do giro | 2 parafusos M3 mais puxados da carcaça do atuador de giro: plástico sob arruela de 7 mm | 6,0 MPa | 5,9x | 18,24 MPa | 1,9x | 35,0 MPa |
| Suporte do giro | os mesmos parafusos: a arruela furando os 8,0 mm de plástico sob a cabeça: corte | 1,0 MPa | 10,0x | 3,0 MPa | 3,3x | 10,0 MPa |
| Suporte do giro | chapa de fora, do atuador de giro ao quadril, no pior ponto: flexão | 5,8 MPa | 6,1x | 26,0 MPa | 1,3x | 35,0 MPa |
| Suporte do giro | 6 parafusos M4 8.8 do flange do atuador da frente do quadril: tração no mais puxado | 11,45 MPa | mais de 20x | 127 MPa | 3,4x | 427 MPa |
| Suporte do giro | o mesmo parafuso: plástico sob arruela de 9 mm | 2,1 MPa | 16,9x | 23,0 MPa | 1,5x | 35,0 MPa |
| Elo do quadril | chapa de lado de 13 mm, entre o atuador e a chapa de trás: torção com o momento de lado | 1,9 MPa | 10,6x | 15,16 MPa | 1,3x | 20,3 MPa |
| Elo do quadril | 2 parafusos M3 mais puxados do disco, na carcaça do atuador da frente: plástico sob arruela de 7 mm | 4,0 MPa | 8,7x | 32,0 MPa | 1,1x | 35,0 MPa |
| Elo do quadril | os mesmos parafusos: a arruela furando os 9,5 mm de plástico sob a cabeça: corte | 0,6 MPa | 17,6x | 4,5 MPa | 2,2x | 10,0 MPa |
| Elo do quadril | chapa de trás de 12 mm, com a canaleta dos fios: flexão, com o peso descendo à frente dela | 20,2 MPa | 1,7x | 25,7 MPa | 1,4x | 35,0 MPa |
| Elo do quadril | chapa de trás, com a canaleta: torção do giro da perna (corte entre camadas) | 0,0 MPa | mais de 20x | 6,6 MPa | 1,5x | 10,0 MPa |
| Elo do quadril | 6 parafusos M4 8.8 do flange do atuador lateral do quadril: tração no mais puxado | 61,9 MPa | 6,9x | 83,3 MPa | 5,1x | 427 MPa |
| Elo do quadril | o mesmo parafuso: plástico sob arruela de 9 mm | 11,23 MPa | 3,1x | 15,11 MPa | 2,3x | 35,0 MPa |
| Pelve | parafuso M3 8.8 mais puxado da carcaça do atuador lateral do quadril, contando só os 4 que têm o bloco logo à frente: tração | 68,2 MPa | 6,3x | 127 MPa | 3,4x | 427 MPa |
| Pelve | o mesmo parafuso: plástico sob arruela de 7 mm | 11,66 MPa | 3,0x | 21,8 MPa | 1,6x | 35,0 MPa |
| Pelve | o mesmo parafuso: a arruela furando os 6,5 mm de plástico sob a cabeça: corte | 2,4 MPa | 4,2x | 4,5 MPa | 2,2x | 10,0 MPa |
| Pelve | chapa de trás de 10 mm, do parafuso mais puxado até o bloco (4 mm), descontados o furo e o rebaixo da cabeça: flexão | 9,7 MPa | 3,6x | 18,1 MPa | 1,9x | 35,0 MPa |
| Pelve | furos dos 8 parafusos M3 na chapa de trás: pressão, com o torque de abrir a perna e o peso | 2,4 MPa | 14,3x | 7,8 MPa | 4,5x | 35,0 MPa |
| Cintura | as duas paredes de lado da caixa da bateria, na base: flexão nos dois sentidos mais compressão, somadas | 0,4 MPa | mais de 20x | 1,7 MPa | mais de 20x | 35,0 MPa |
| Cintura | uma parede de lado sozinha, dobrando para o lado com a força de lado, sem a ajuda do teto nem das tampas: flexão | 0,0 MPa | mais de 20x | 1,0 MPa | mais de 20x | 35,0 MPa |
| Cintura | paredes de lado: corte com o giro do tronco (entre camadas) | 0,0 MPa | mais de 20x | 0,6 MPa | 15,9x | 10,0 MPa |
| Cintura | piso de 4 mm sob a bateria, apoiado nas duas paredes: flexão com o peso dela | 0,8 MPa | mais de 20x | 0,8 MPa | mais de 20x | 35,0 MPa |
| Peito | parafuso M3 8.8 mais puxado da carcaça do atuador da frente do ombro, com o braço abrindo para o lado: tração | 12,87 MPa | mais de 20x | 38,1 MPa | 11,2x | 427 MPa |
| Peito | o mesmo parafuso: plástico sob arruela de 7 mm | 2,2 MPa | 15,9x | 6,5 MPa | 5,4x | 35,0 MPa |
| Peito | disco do ombro de 8 mm, do parafuso mais puxado até a borda (8 mm), descontados o furo e o rebaixo da cabeça: flexão (entre camadas) | 3,0 MPa | 6,7x | 8,8 MPa | 2,3x | 20,0 MPa |
| Peito | furos dos 6 parafusos M3 no disco do ombro: pressão, com o torque de levantar o braço e o peso dele | 2,3 MPa | 15,3x | 8,4 MPa | 4,2x | 35,0 MPa |
| Peito | chapa das costas de 5 mm, no meio do peito, com os dois braços abrindo para o lado ao mesmo tempo: flexão | 1,6 MPa | mais de 20x | 4,8 MPa | 7,3x | 35,0 MPa |
| Peito | a mesma chapa na seção da janela dos cabos, de 24 mm de altura, onde sobram uma tira embaixo e outra em cima: flexão | 2,0 MPa | 17,5x | 5,9 MPa | 5,9x | 35,0 MPa |
| Peito | parafuso M4 8.8 mais carregado entre o berço e a parede da caixa da bateria (4 de cada lado): corte | 7,7 MPa | mais de 20x | 37,9 MPa | 6,5x | 247 MPa |
| Peito | o mesmo parafuso: pressão no furo da parede da caixa, na espessura média dela, descontada a cabeça escareada | 3,1 MPa | 11,1x | 15,56 MPa | 2,2x | 35,0 MPa |
| Pescoço | garganta, de 29 mm da frente para trás: flexão nos dois sentidos mais compressão, somadas (entre camadas) | 0,1 MPa | mais de 20x | 1,1 MPa | 18,0x | 20,0 MPa |
| Pescoço | garganta: torção com o servo de giro, no círculo que cabe dentro da seção (entre camadas) | 0,0 MPa | mais de 20x | 1,2 MPa | 8,4x | 10,0 MPa |
| Cabeça | chapa de 3 x 20 mm presa ao disco do servo de inclinação: flexão no plano, com o torque de inclinar, mais a força de lado e o peso | 1,7 MPa | mais de 20x | 15,44 MPa | 2,3x | 35,0 MPa |
| Cabeça | chapa da esquerda no disco do servo de inclinação, três M3 no círculo de 14 mm, com 3,5 mm de plástico sob a cabeça: pressão nos furos | 1,4 MPa | mais de 20x | 13,15 MPa | 2,7x | 35,0 MPa |
| Pescoço | coluna no disco do servo de giro, três M3 no mesmo círculo: pressão nos furos, com o torque de girar mais a força de lado | 0,0 MPa | mais de 20x | 13,19 MPa | 2,7x | 35,0 MPa |
| Pescoço | garfo do servo de inclinação, quatro parafusos de 2,0 mm na carcaça, com 3,0 mm de plástico sob a cabeça: pressão nos furos, se o torque de inclinar passasse só por eles e não pelo bolso | 0,9 MPa | mais de 20x | 8,3 MPa | 4,2x | 35,0 MPa |
| Pescoço | dente do garfo, de 11,5 x 2,9 mm, com a força do parafuso de cima: flexão no plano dele, onde ele sai da bola (mesma hipótese) | 2,0 MPa | 17,9x | 17,91 MPa | 2,0x | 35,0 MPa |
| Peito | prateleira do servo de giro, quatro parafusos de 2,0 mm na carcaça: pressão nos furos, se o torque de girar passasse só por eles | 0,0 MPa | mais de 20x | 7,6 MPa | 4,6x | 35,0 MPa |
| Suporte do ombro | luva mais sela, entre o disco de trás e o cubo: flexão no sentido mais fraco (entre camadas) | 0,7 MPa | mais de 20x | 1,7 MPa | 11,6x | 20,0 MPa |
| Suporte do ombro | luva de 2,5 mm: torção, como tubo fechado (corte entre camadas) | 0,4 MPa | mais de 20x | 1,0 MPa | 10,1x | 10,0 MPa |
| Suporte do ombro | luva: tração, como uma cinta, nos 20 mm da ponta, com o corpo do atuador forçando para fora | 1,9 MPa | 18,4x | 4,4 MPa | 7,9x | 35,0 MPa |
| Suporte do ombro | cubo de 36 mm, na junção com a sela, descontados os seis rebaixos de 7,6 mm dos parafusos do flange: flexão | 1,9 MPa | 18,3x | 4,4 MPa | 7,9x | 35,0 MPa |
| Braço, as quatro juntas | parafuso M3 8.8 mais puxado do flange do atuador (6 no círculo de 27 mm): tração | 29,5 MPa | 14,5x | 68,7 MPa | 6,2x | 427 MPa |
| Braço, as quatro juntas | o mesmo parafuso: plástico sob arruela de 7 mm | 5,0 MPa | 6,9x | 11,76 MPa | 3,0x | 35,0 MPa |
| Braço, as quatro juntas | parafuso M3 mais puxado da carcaça do atuador (6 no círculo de 50 mm): plástico sob arruela de 7 mm | 2,7 MPa | 12,9x | 6,3 MPa | 5,5x | 35,0 MPa |
| Braço, as quatro juntas | o mesmo parafuso: a arruela furando os 4,0 mm de plástico que ficam sob a cabeça, no fundo do rebaixo: corte | 0,9 MPa | 11,0x | 2,1 MPa | 4,7x | 10,0 MPa |
| Braço | coluna de trás, logo acima do atuador de giro: flexão no sentido mais fraco (entre camadas) | 5,7 MPa | 3,5x | 13,19 MPa | 1,5x | 20,0 MPa |
| Braço | coluna de trás, na mesma altura: torção (corte entre camadas) | 3,2 MPa | 3,1x | 7,5 MPa | 1,3x | 10,0 MPa |
| Braço | coluna com o encosto, na altura do bolso do plugue: flexão no sentido mais fraco (entre camadas) | 1,7 MPa | 11,5x | 4,1 MPa | 4,9x | 20,0 MPa |
| Braço | coluna com o encosto, na mesma altura: torção (corte entre camadas) | 1,8 MPa | 5,5x | 4,2 MPa | 2,4x | 10,0 MPa |
| Braço | piso de 8 mm, entre a coluna e o atuador de giro, sem contar o encosto: flexão | 5,7 MPa | 6,2x | 24,4 MPa | 1,4x | 35,0 MPa |
| Braço | piso, no mesmo lugar: torção | 3,1 MPa | 6,5x | 13,43 MPa | 1,5x | 20,3 MPa |
| Garfo do cotovelo | chapa de lado de 8 mm, entre o atuador do cotovelo e o teto: flexão para o lado | 3,5 MPa | 9,9x | 22,4 MPa | 1,6x | 35,0 MPa |
| Garfo do cotovelo | chapa de lado, no mesmo lugar: torção | 1,9 MPa | 10,5x | 12,28 MPa | 1,7x | 20,3 MPa |
| Garfo do cotovelo | teto com a cunha, no canto com a chapa de lado, descontados os rebaixos dos parafusos: flexão (entre camadas) | 0,8 MPa | mais de 20x | 3,3 MPa | 6,1x | 20,0 MPa |
| Garfo do cotovelo | teto com a cunha, no mesmo lugar: torção (corte entre camadas) | 0,5 MPa | mais de 20x | 1,9 MPa | 5,2x | 10,0 MPa |
| Garfo do cotovelo | teto com a cunha, na linha da canaleta do cabo, onde a cunha só existe por cima do túnel e, na curva, sobra só o teto, descontados os rebaixos dos parafusos: flexão (entre camadas) | 1,1 MPa | 18,8x | 4,6 MPa | 4,4x | 20,0 MPa |
| Garfo do cotovelo | teto com a cunha, no mesmo lugar: torção (corte entre camadas) | 0,7 MPa | 15,0x | 2,9 MPa | 3,5x | 10,0 MPa |
| Antebraço | chapa de fora de 8 mm, entre o disco e a ombreira: flexão para o lado | 4,5 MPa | 7,8x | 28,4 MPa | 1,2x | 35,0 MPa |
| Antebraço | a mesma chapa: flexão no plano dela, com o torque do cotovelo | 0,8 MPa | mais de 20x | 4,9 MPa | 7,1x | 35,0 MPa |
| Antebraço | a mesma chapa: torção | 0,3 MPa | mais de 20x | 3,3 MPa | 6,1x | 20,3 MPa |
| Antebraço | calha de 2,5 mm de parede, aberta do lado do tronco, no meio do servo e sem contar a tampa: flexão com a mão forçada de lado | 0,6 MPa | mais de 20x | 3,6 MPa | 9,8x | 35,0 MPa |
| Antebraço | a mesma seção: flexão com a mão forçada para a frente | 0,2 MPa | mais de 20x | 1,0 MPa | mais de 20x | 35,0 MPa |
| Antebraço | calha entre os dois colares do servo: torção, pela parede da frente e pela de trás, que atrás do servo tem 1,0 mm (flexão no plano delas) | 0,2 MPa | mais de 20x | 2,4 MPa | 14,8x | 35,0 MPa |
| Antebraço | parede de fora da calha, de 8 mm embaixo do teto: flexão com a mão forçada de lado | 2,4 MPa | 14,7x | 15,08 MPa | 2,3x | 35,0 MPa |
| Antebraço | colar de cima do servo, na faixa de 14 mm entre o bolso e a parede de fora: flexão no plano dele, com a força que a parede de fora descarrega | 1,3 MPa | mais de 20x | 8,2 MPa | 4,3x | 35,0 MPa |
| Antebraço | piso do punho, de 5,0 mm, na faixa ao lado do furo do lado do tronco, com a aba: flexão com a força do prato ou do batente | 1,8 MPa | 19,6x | 11,3 MPa | 3,1x | 35,0 MPa |
| Prato do punho | apoio no piso, num quarto do anel, descontado o rasgo do cabo: pressão | 0,5 MPa | mais de 20x | 3,1 MPa | 11,1x | 35,0 MPa |
| Prato do punho | borda além do pescoço da mão, descontado o rasgo do cabo: flexão | 1,7 MPa | mais de 20x | 10,77 MPa | 3,3x | 35,0 MPa |
| Mão | pescoço, descontados quatro furos de parafuso e o rasgo do cabo: tração (entre camadas) | 0,1 MPa | mais de 20x | 0,6 MPa | mais de 20x | 20,0 MPa |
| Mão | cabeça abaulada de 5,7 mm de cada M3 do punho no fundo do rebaixo do teto, dois parafusos levando a força: pressão | 0,9 MPa | mais de 20x | 5,7 MPa | 6,2x | 35,0 MPa |
| Mão | os mesmos parafusos, M3 8.8: tração | 2,9 MPa | mais de 20x | 18,59 MPa | mais de 20x | 427 MPa |
| Prato do punho | quatro M3 no círculo de 14 mm, com o torque do servo do punho: pressão nos furos | 8,6 MPa | 4,1x | 8,6 MPa | 4,1x | 35,0 MPa |
| Antebraço | prateleira do servo do punho, dois parafusos de 2,0 mm na carcaça: pressão nos furos, se o torque do servo passasse só por eles e não pelos colares | 23,6 MPa | 1,5x | 23,6 MPa | 1,5x | 35,0 MPa |
| Servo do punho | atrito do prato e do batente no piso (coeficiente 0,3), contra o torque do servo | 0,2 N·m | 12,6x | 1,5 N·m | 2,0x | 2,9 N·m |
| Dedos | um dedo só, de 11,0 x 12,0 mm, levando o torque todo do servo, com a força na ponta: flexão onde ele sai da barra | 1,1 MPa | mais de 20x | 6,7 MPa | 5,2x | 35,0 MPa |
| Dedos | barra que junta os dedos, com a força no mínimo, o dedo mais longe do braço que o servo move: torção (corte entre camadas) | 1,0 MPa | 10,2x | 6,2 MPa | 1,6x | 10,0 MPa |
| Dedos | a mesma barra: flexão, do mínimo até o braço da frente | 0,5 MPa | mais de 20x | 3,1 MPa | 11,3x | 35,0 MPa |
| Dedos | braço da frente, de 4,0 mm, entre o disco e a barra: flexão | 2,2 MPa | 15,9x | 13,92 MPa | 2,5x | 35,0 MPa |
| Dedos | braço da frente no disco do servo, quatro M3 no círculo de 14 mm, com 3,5 mm de plástico sob a cabeça: pressão nos furos | 1,6 MPa | mais de 20x | 9,9 MPa | 3,5x | 35,0 MPa |
| Dedos | braço de trás no disco de trás do servo, que gira solto no pino de 6 mm do corpo: a força do dedo sobre esse pino, de plástico (pressão no furo do disco, de 2,2 mm) | 0,5 MPa | mais de 20x | 3,1 MPa | 11,5x | 35,0 MPa |
| Palma | parede da frente, quatro parafusos de 2,0 mm na carcaça do servo dos dedos: pressão nos furos, se o torque do servo passasse só por eles | 1,3 MPa | mais de 20x | 8,3 MPa | 4,2x | 35,0 MPa |
| Polegar | os dedos apertando a ponta dele: flexão onde ele sai do reforço da palma (entre camadas) | 0,8 MPa | mais de 20x | 5,2 MPa | 3,9x | 20,0 MPa |
| Palma | parede do lado da coxa com o reforço e o polegar, na altura do eixo dos dedos: flexão com o polegar apertado (entre camadas) | 1,7 MPa | 12,0x | 10,49 MPa | 1,9x | 20,0 MPa |
| Palma | parede do lado da coxa e tampa das costas, de 3,3 mm, com o corpo do servo empurrando metade da altura: flexão, como faixa apoiada nas duas bordas | 1,6 MPa | mais de 20x | 10,18 MPa | 3,4x | 35,0 MPa |
| Palma | teto de 6,0 mm por cima do servo, entre a parede e o pescoço da mão, do lado em que passam o plugue e o cabo do servo dos dedos, com a mão forçada de lado: flexão | 3,6 MPa | 9,7x | 22,9 MPa | 1,5x | 35,0 MPa |
| Suporte do pé | chapa em pé de 10 x 56 mm: flexão | 11,81 MPa | 3,0x | 26,8 MPa | 1,3x | 35,0 MPa |
| Suporte do pé | 4 parafusos M4 da aba, com porca: plástico sob arruela de 9 mm | 4,0 MPa | 8,7x | 9,1 MPa | 3,8x | 35,0 MPa |
| Suporte do pé | parafuso M3 do flange mais puxado: plástico sob arruela de 7 mm | 9,3 MPa | 3,8x | 21,0 MPa | 1,7x | 35,0 MPa |

### O que ficou com menos de 1,3x no caso extremo

- Manivela, braço, na borda do flange: flexão no plano mais flexão pela biela estar 4 mm atrás: 1,2x no caso extremo e 7,7x no passo normal.
- Coxa, chapa de fora, do joelho à prateleira do giro, no pior ponto, com a canaleta dos fios: flexão: 1,2x no caso extremo e 4,7x no passo normal.
- Elo do quadril, 2 parafusos M3 mais puxados do disco, na carcaça do atuador da frente: plástico sob arruela de 7 mm: 1,1x no caso extremo e 8,7x no passo normal.
- Antebraço, chapa de fora de 8 mm, entre o disco e a ombreira: flexão para o lado: 1,2x no caso extremo e 7,8x no passo normal.

## Casca da canela como estrutura

Da panturrilha para baixo a casca é a estrutura, com parede de 2,5 mm, impressa numa peça só com a chapa do joelho e a haste do tornozelo. A antepara de 8 mm, com o contorno de dentro da casca, segura o atuador lateral pela face e fecha a seção. A parte de trás da antepara é uma tampa aparafusada, que a conta não considera. Seções, sem a tampa:

| Altura (mm) | Largura x fundo (mm) | Área (mm²) | Módulo de flexão, frente-trás (mm³) | Módulo de flexão, lado (mm³) | Tensão no caso extremo (MPa) | Torção com a seção fechada (MPa) | Torção se a antepara não fechasse (MPa) |
|---|---|---|---|---|---|---|---|
| 140 | 59 x 70 | 850 | 10383 | 12504 | 6,6 | 0,9 | 40,2 |
| 150 | 66 x 80 | 613 | 11039 | 11075 | 7,1 | 0,7 | 37,4 |
| 166 | 70 x 83 | 592 | 10767 | 13136 | 6,9 | 0,7 | 36,2 |
| 185 | 71 x 83 | 1004 | 13117 | 17614 | 5,2 | 0,7 | 36,2 |
| 200 | 71 x 82 | 995 | 12951 | 17195 | 5,2 | 0,7 | 36,3 |

A casca com parede de 2,5 mm, do tornozelo até abaixo do joelho, pesa perto de 71 g em PA-CF.

O que essa conta supõe: a seção inteira trabalha junta (a chapa do joelho entra só de um lado, e a carga leva alguns centímetros para se espalhar); a antepara, aparafusada em volta, fecha a seção para a torção, apesar da abertura da manivela. A última coluna mostra quanto a torção sobe se ela não fechar.

## Joelho, coxa e quadril

As chapas da perna ficam só do lado de fora, e o peso desce pelo meio. No caso extremo isso dá de 31 a 44 N·m de momento de lado, do joelho ao quadril. Com as chapas de 8 mm da versão 0.15, o disco do joelho ficava em 0,7x, a chapa da coxa em 0,6x e a do suporte do giro em 0,5x. O que mudou:

- **Atuadores recuados**: o do joelho foi 6 mm para dentro e o da frente do quadril, 8 mm. A espessura a mais das chapas cresce para dentro, e a perna não alarga por fora.
- **Discos presos às carcaças** (o da canela, no joelho, e o do elo, no quadril): 13 mm. A conta desconta os furos e os rebaixos das cabeças, com arruela: 7,6 mm de diâmetro e 3,5 mm de fundo.
- **Parafusos das seis juntas da perna**: os furos e os rebaixos estão no modelo. O corpo de cada atuador é preso pela face com parafusos M3, com a cabeça e a arruela de 7 mm escondidas num rebaixo de 7,6 mm: M3 x 12 na chapa de trás da pelve (6,5 mm de plástico sob a cabeça), M3 x 16 nos discos do quadril e do joelho (9,5 mm), M3 x 12 na prateleira do giro (8,0 mm), M3 x 10 no berço (6,0 mm) e M3 x 8 na antepara (4,0 mm). A rosca no atuador fica com 5 a 6 mm no RobStride 06, que tem 8,5 mm de furo, e 3,5 a 4 mm no 00, que tem 5. No flange a cabeça fica num rebaixo na face de fora da peça, sempre dentro da área do cubo, e o parafuso atravessa o cubo: M4 x 20 no quadril de lado, M4 x 25 no quadril da frente e no joelho, com arruela de 9 mm; M3 x 25 com arruela larga, de 9 mm, no giro; M3 x 20 no tornozelo da frente; M3 x 8 na manivela. No atuador lateral do tornozelo os parafusos vão sem arruela, os 4 da carcaça e os 6 do flange: o rebaixo da arruela deixaria menos de 1 mm de parede na antepara e na manivela. Na pelve, 5 dos 8 rebaixos de cada lado passam 0,3 mm da borda do anel e ficam abertos de lado; a arruela ainda apoia inteira.
- **Chapas de fora da coxa**: enchem a casca, de dentro até 1 mm da superfície. Ficam com 13 mm de espessura média abaixo do atuador de giro e 15 mm acima dele, mais grossas no meio que nas bordas. Por fora a peça tem a forma da casca e é pintada de branco, como a canela.
- **Prateleiras do atuador de giro**: 14 mm cada, no lugar de 8. A emenda da coxa desceu 6 mm.
- **Elo do quadril**: a chapa de lado tem 13 mm e a de trás, 12 mm, engrossada para trás, por baixo da almofada branca. Com 8 mm, a de trás já ficava no limite no passo normal, porque o peso desce 7 cm à frente dela.
- **Passagens dos fios** (versão 0.27): a canaleta de 9,0 x 3,5 mm na face de dentro da chapa da coxa e na face da frente da chapa de trás do elo entra nas contas acima. O rasgo de saída da espiral, nos discos do elo e da canela, fica entre dois parafusos e acaba antes da linha dos dois de baixo, que é a seção conferida; a chapa de lado do elo, que trabalha na torção, não foi cortada. Não entram na conta: a canaleta do suporte do giro, na altura do cubo, acima do trecho conferido da chapa; o rasgo e a canaleta da chapa de trás da pelve; e o rebaixo de 1,0 mm na parede de dentro da canela, ao lado do atuador lateral do tornozelo, que tira cerca de 2% da área da seção da casca.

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

- **Chapa das costas** de 5 mm, do teto da caixa da bateria até o alto do peito. O mini PC encosta nela por trás. De cada lado dele ela tem uma janela de 12 x 24 mm para os cabos (versão 0.28), que entra na conta. A conta toma a chapa sozinha, sem a parede de cima e sem os berços, que ajudam.
- **Disco do ombro**, de 8 mm, de cada lado: fecha a ponta da banheira. O atuador é aparafusado nele pela face, com 6 parafusos M3, e a saída passa pelo furo do meio, para o braço.
- **Berço** por baixo de cada atuador: enche o espaço entre o arco de baixo do peito e o corpo do atuador, e desce por fora da parede da caixa da bateria. Atrás do eixo do ombro ele sobe 15 mm acima dele; à frente fica abaixo do atuador, que entra reto pela frente.
- **Parede** de 4 mm que acompanha a casca por dentro, dos discos à chapa das costas e de um ombro ao outro por cima, com o furo do pescoço.
- **Prateleira e duas nervuras** de 4 mm para o servo de giro do pescoço, presas na chapa das costas. O servo entra por cima.
- **Fixação na cintura**: 4 parafusos M4 de cada lado, de dentro da caixa da bateria para o berço, a 24 mm à frente e atrás do eixo dos ombros, nas alturas de 660 e 678 mm. Só dá para apertar com a bateria fora.

A conta supõe que o torque de cada ombro desce pelo berço do lado dele até a parede da caixa, sem passar pelo meio do peito: a peça é aberta na frente e torce com facilidade de um ombro para o outro. Quando os dois braços abrem para o lado ao mesmo tempo, os dois momentos se anulam pela chapa das costas, e é essa a linha da chapa na tabela. Nos parafusos da cintura a conta soma o pior de cada esforço no mesmo parafuso. Os furos dos parafusos, os insertos de rosca e a fixação do mini PC e do servo do pescoço não estão no modelo.

## Pescoço e cabeça

A carga aqui é pequena. No passo normal: o peso da cabeça (450 g) vezes 2, com ela inclinada 30° (0,3 N·m no eixo de inclinação). No caso extremo: o mesmo peso, com força de lado de 15% dele, e os dois servos do pescoço travados no torque máximo (2,9 N·m cada). São duas peças:

- **Pescoço**: gira com o servo de giro, que fica dentro do peito. Embaixo é uma coluna de 38 mm, aparafusada no disco desse servo. Em cima é uma bola de 54 mm, centrada no eixo de inclinação, com um bolso onde o servo de inclinação entra por cima. Entre as duas fica a garganta: a metade da frente da coluna afina em cone, até 29 mm da frente para trás, para a borda da cabeça passar quando ela olha para baixo. Atrás, um canal de 10 mm de largura leva os cabos da cabeça para baixo.
- **Estrutura da cabeça**: duas chapas de 3 mm descem até o eixo de inclinação, uma de cada lado do pescoço. A da esquerda é aparafusada no disco de saída do servo; a da direita, no disco de trás dele, que gira solto no mesmo eixo. Em cima elas são unidas pelo prato de 4 mm, que passa por cima do servo e vai até a casca. A casca, a câmera e o alto-falante são presos nele.
- **Soquete**: por baixo, a casca da cabeça tem um furo redondo em volta da bola, com 1 mm de folga. Como a bola é centrada no eixo, o furo continua fechado por ela quando a cabeça inclina.

O pescoço e a cabeça sobram em todas as linhas da tabela. O que essa conta não cobre é a queda do robô sobre a cabeça, que só se resolve com ensaio.

Parafusos dos dois servos do pescoço, pelas medidas do modelo 3D do fabricante:

- **Servo de giro**: fica de pé no peito, preso na prateleira por quatro parafusos autoatarraxantes de 2,0 x 6 mm, que sobem por baixo dela e entram nos furos da tampa de baixo do servo. A cabeça fica num rebaixo de 4,6 mm, com 3,0 mm de plástico sob ela. Em volta de cada furo um pilar de 5,5 mm sobe 1,9 mm até a carcaça, que ali é mais baixa. Os conectores do servo ficam nessa mesma tampa: a prateleira tem uma janela de 6,4 x 22,0 mm por onde os plugues entram.
- **Coluna do pescoço**: presa no disco desse servo por três M3 x 6, o de trás e os dois do lado, com 3,5 mm de plástico sob a cabeça. Eles são apertados por cima, pelo fundo do bolso do servo de inclinação, antes de ele entrar. Falta o da frente: o furo dele abriria na garganta.
- **Servo de inclinação**: do lado do disco de saída a bola continua 3,2 mm além do servo, e dela sobe um garfo de dois dentes, até 32,5 mm acima do eixo. O servo é preso nele por quatro parafusos de 2,0 x 6 mm, nos furos da tampa de cima, que entram pela esquerda. O rasgo entre os dentes, de 7,0 mm, é por onde o eixo passa quando o servo entra por cima, sem o disco. A fixação não vai na tampa de baixo porque é nela que ficam os conectores.
- **Cabeça**: a chapa da esquerda é presa no disco de saída por três M3 x 6, e a da direita no disco de trás por três M3 x 8, todos de cabeça abaulada. Em cada uma falta o parafuso de baixo, que ficaria com a cabeça para fora da casca. O disco de trás substitui o pino M4 que havia ali.
- **Conectores**: os do servo de inclinação ficam virados para a direita, entre o servo e a chapa da direita da cabeça, que passa a 6,0 mm da tampa. Se o plugue com os fios dobrados não couber nesse vão, a chapa da direita sai e a cabeça fica presa só pelo disco de saída.

O que não dá para tirar do modelo do fabricante: a profundidade dos furos da carcaça, o material do disco (a rosca dele tem só 2,5 mm) e a folga do disco de trás no pino. É para conferir com o servo na mão antes de imprimir.

## Braço

No braço o que manda é momento, e ele pode vir em qualquer direção, conforme a pose. No uso normal: o braço esticado na horizontal segurando 300 g, vezes 2 pelo tranco (6,0 N·m no ombro, 3,3 N·m no atuador de giro e 2,2 N·m no cotovelo). No caso extremo: 14,0 N·m, o torque de pico do atuador, em qualquer direção e em cada junta. No cotovelo isso é uma força de 67 N na mão. Torcendo o antebraço, o servo do punho travado (2,9 N·m). Na mão, o servo dos dedos travado, com a força toda num dedo só. A força que acompanha esses momentos é pequena e não entra na conta.

As quatro peças são em L e seguram o atuador só de um lado, pela face. Para aguentar o momento no sentido mais fraco, elas enchem a casca por dentro, como as chapas de fora da coxa:

- **Suporte do ombro**: do atuador da frente do ombro para o lateral. Atrás, um disco de 8 mm, onde o atuador lateral é preso pela face. Em volta do corpo dele, uma luva de 2,5 mm de parede e 37,5 mm de comprimento, que cobre três quartos dele; mais à frente a casca do braço fecha e não sobra espaço. Do lado do tronco, uma sela que enche o espaço entre o tronco e o atuador, de 7 mm no meio a 16 mm em cima, e que liga tudo ao cubo do atuador da frente. Sem a luva, o disco de trás sozinho dobraria quando o braço é forçado de lado. A luva é redonda em volta do eixo em que o braço abre, e a casca do braço gira por fora dela. O cubo tem 22 mm, porque atravessa o colar do ombro, de 13 mm, onde fica a espiral do cabo; uma aba de 1,5 mm fecha o colar do lado do braço. A ponta da frente da sela é cortada embaixo, onde o cabo sai do colar, e a luva ganha uma lingueta ao lado do plugue, onde o cabo é preso.
- **Braço**: do atuador lateral do ombro para o de giro. Atrás, uma coluna que enche a casca, com 56 mm de largura e 14 mm de espessura. Embaixo, um piso de 8 mm com o contorno de dentro da casca, onde o atuador de giro é preso pela face. Atrás desse atuador a coluna avança até o corpo dele, dos dois lados do plugue, e para a frente até 24 mm do eixo: é o encosto. Nessa altura a coluna tem um bolso para o plugue, e sozinha não aguentava a torção. O atuador entra pela frente, já com o cabo ligado. Do lado do tronco o piso tem um rasgo de 13,5 mm de largura, entre dois parafusos da carcaça, por onde os fios descem para o garfo; ele fica longe da seção conferida, que é a de trás, junto da coluna.
- **Garfo do cotovelo**: do atuador de giro para o do cotovelo. Um teto de 8 mm e uma chapa de lado de 8 mm, que vai para trás até a casca, por dentro da cotoveleira. No canto de dentro, por cima do atuador, uma cunha deixa o teto com 8 a 29 mm. O teto só existe do eixo do giro para o lado de fora; do outro lado fica só o cubo, e é por ali que os fios cruzam a junta do giro. Por baixo, rente ao atuador do cotovelo, a cunha tem uma canaleta de 7,5 x 8,0 mm por onde os fios seguem para trás.
- **Antebraço**: uma chapa de fora de 52 mm de largura, que desce do eixo do cotovelo, com um canto chanfrado para o cotovelo dobrar 120°. Dela para baixo o corpo é uma calha oca, de 2,5 mm de parede, que segue a casca por dentro e é aberta do lado do tronco; no meio do servo ela tem 69 mm de frente a trás. O servo do punho entra por essa abertura e fica entre uma prateleira e uma travessa, com um colar em cada ponta. Uma tampa fecha a abertura, mas ela não entra na conta. Sem os colares, como seção aberta, a calha não aguentava a torção com o servo do punho travado: daria 10,95 MPa entre camadas, para 10,0 admissíveis. Com eles a calha fica presa de 25 em 25 mm, e a torção passa pela parede da frente e pela de trás. Embaixo do teto a parede de fora tem os 8 mm da chapa e afina até o colar de cima do servo: é por ela que a força de lado na mão passa da chapa para a calha.
- **Punho**: o piso da calha, de 5,0 mm, tem um furo de 22,4 mm. O pescoço da mão passa por ele e é preso num prato de 30 mm, que fica por cima do piso e é mais largo que o furo; o prato é preso no disco do servo. Por baixo do piso a mão tem um batente de 29 mm. Forçada de lado, a mão apoia no piso pelo batente e pelo prato, e o servo só leva o giro. O piso faz de mancal, plástico com plástico.
- **Mão**: é uma pinça com forma de mão. O servo fica de pé dentro da palma, com o eixo atravessado, na linha dos nós dos dedos. Os quatro dedos são uma peça só: um braço de cada lado da palma e, por baixo dela, a barra de onde os dedos saem. O braço da frente é preso no disco de saída do servo e o de trás no disco de trás dele, que gira solto no mesmo eixo. O polegar é fixo, nasce num reforço da palma do lado da coxa e desce quase paralelo aos dedos. Os dedos giram 58,0°: abertos, ficam a 43,0 mm da ponta do polegar; fechados, encostam nele. O servo travado aperta com 62 N na ponta do polegar. Para segurar os 300 g só por atrito (coeficiente 0,3, vezes 2 pelo tranco) ele precisa de 0,5 N·m, e segura 1,0 N·m sem parar: 2,1x.
- **Parafusos do punho e da mão**: o servo do punho é preso na prateleira por dois parafusos autoatarraxantes de 2,0 x 6 mm, nos furos de trás da tampa de cima dele; a chave entra por dois furos de 5,0 mm no piso do punho. Os colares continuam segurando o corpo contra o torque. Os conectores desse servo ficam virados para cima: a travessa tem uma janela por onde os plugues entram, vindos da calha. A mão é presa por quatro M3 x 16 de cabeça abaulada, que sobem de dentro da palma, atravessam o teto, o pescoço da mão e o prato e pegam a rosca do disco do servo: entram antes do servo dos dedos. O servo dos dedos é preso na parede da frente da palma por quatro parafusos de 2,0 x 6 mm, de fora para dentro; os dois de baixo ficam sob o braço dos dedos e entram antes dele. Cada braço dos dedos leva quatro M3 de cabeça abaulada no disco dele: M3 x 6 no da frente e M3 x 8 no de trás.
- **Parafusos das quatro juntas**: em cada junta o corpo do atuador é preso pela face com seis M3 x 8, que atravessam a chapa de 8 mm e têm a cabeça e a arruela num rebaixo de 7,6 mm; sobram 4,0 mm de plástico sob a cabeça e 3,5 mm de rosca no atuador. A peça que o atuador move é presa no flange com seis M3 e três pinos de 3 mm. A cabeça desses assenta onde o cubo acaba: M3 x 12 no ombro da frente, no giro e no cotovelo, e M3 x 16 no ombro de lado, com 3,5 mm de rosca no flange. Em todas as juntas a peça movida cobre as cabeças dos parafusos da carcaça: a ordem de montagem é prender primeiro o atuador e depois a peça no flange dele. No ombro da frente e no giro, os parafusos do flange ficam virados para o corpo do atuador seguinte, e têm de entrar antes dele.

O que essa conta não cobre: a queda do robô sobre o braço, e o robô se apoiando ou se levantando com as mãos. A luva só trabalha como cinta se ficar justa no corpo do atuador; o modelo deixa 0,3 mm, a acertar na impressão. Os furos e rebaixos dos parafusos das quatro juntas, dos dois servos, do prato e da mão estão no modelo; os das duas tampas, a do antebraço e a da palma, não.

## O que a conta não fecha: os rolamentos dos atuadores

Nos atuadores abaixo, a peça presa ao flange puxa de lado, e esse esforço passa pelo rolamento de saída. Os manuais não dizem quanto ele aguenta de lado. Reforçar as chapas não muda esses números.

| Atuador | Passo normal: força (N) | Momento de lado (N·m) | Caso extremo: força (N) | Momento de lado (N·m) |
|---|---|---|---|---|
| Tornozelo, lado (RobStride 00) | 107 | 1,2 | 700 | 7,7 |
| Tornozelo, frente (RobStride 00) | 329 | 11,02 | 329 | 25,0 |
| Joelho (RobStride 06) | 329 | 7,1 | 329 | 33,6 |
| Giro do quadril (RobStride 00); a força é ao longo do eixo | 329 | 15,22 | 329 | 46,5 |
| Quadril, frente (RobStride 06) | 329 | 3,6 | 329 | 40,0 |
| Quadril, lado (RobStride 06) | 329 | 19,57 | 329 | 26,3 |
| Ombro, frente (RobStride 00) | 45 | 5,6 | 45 | 16,61 |
| Ombro, lado (RobStride 00) | 45 | 3,0 | 45 | 14,0 |
| Giro do braço (RobStride 00); a força é ao longo do eixo | 19 | 3,3 | 19 | 14,0 |
| Cotovelo (RobStride 00) | 13 | 2,2 | 13 | 14,0 |
| Pescoço, giro (STS3215); a força é ao longo do eixo | 9 | 0,3 | 9 | 3,0 |

É para medir na bancada (etapa 2) e perguntar ao fabricante. Regra para o tornozelo lateral: se o rolamento do RobStride 00 não aguentar a força da biela, entram duas bielas, uma de cada lado do eixo, que dão torque puro e metade da força em cada uma.

