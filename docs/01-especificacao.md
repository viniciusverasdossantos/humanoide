# Especificação técnica — humanoide de 90 cm

Versão 0.31, 11 de dezembro de 2026. Documento da etapa 1 do projeto.

Tudo o que aparece como **estimativa** ainda não foi medido. Os dados dos atuadores vêm dos manuais do fabricante e dos catálogos das lojas, e precisam ser confirmados na bancada (etapa 2). Os números de massa, torque e autonomia saem de [`spec/dimensionamento.py`](../spec/dimensionamento.py); as medidas do modelo 3D saem de [`cad/gerar.py`](../cad/gerar.py).

## 1. Resumo

| Item | Definição |
|---|---|
| Altura | 90 cm |
| Massa | 16,8 kg (estimativa; faixa provável de 16 a 18 kg) |
| Juntas | 26: 6 por perna, 5 por braço, 1 por mão (os quatro dedos fecham juntos), 2 no pescoço |
| Atuadores | 20 comprados prontos, de dois modelos: 6 RobStride 06 (quadril, lado e frente, e joelho) e 14 RobStride 00 (giro do quadril, tornozelos e braços) |
| Servos seriais | 6 Feetech STS3215: punhos, mãos e pescoço |
| Estrutura e carenagem | Impressas na Creality K2 Plus; qualquer peça quebrada pode ser reimpressa |
| Alimentação | Bateria de lítio 10S (36 V), cerca de 6 Ah, no tronco |
| Autonomia | Cerca de 55 min andando (estimativa) |
| Computador embarcado | Mini PC Intel N100 ou N150, compacto (até 90 × 90 × 40 mm) |
| Comunicação com os motores | 4 barramentos CAN de 1 Mbps, um por membro |
| Visual | Carenagem branca lisa, juntas e estrutura pretas, cabeça com visor preto ([imagem de referência](referencia/visual-alvo.png)) |
| Custo das peças | R$ 49 a 58 mil (estimativa; ver [lista de materiais](02-lista-de-materiais.md)) |

### O que mudou da versão 0.1

- **Atuadores**: saem os redutores cicloidais impressos, entram atuadores prontos com redutor planetário de metal, driver e dois encoders no mesmo módulo. O preço por junta é quase o mesmo.
- **Bateria**: de 24 V para 36 V, porque os atuadores prontos trabalham de 24 a 60 V.
- **Requisito novo**: tudo o que não for comprado tem de poder ser reimpresso em casa quando quebrar (seção 10).
- **Massa**: de 17,6 para 16,9 kg.

### O que mudou da versão 0.2

- **Software do robô**: C# com .NET 11 em vez de Python. O CAD e o treino em simulação continuam em Python.
- **Dados dos manuais oficiais dos atuadores** (seção 5.1): furação de fixação, velocidade, conector único para energia e CAN, protocolo de fábrica e posição ao ligar. A massa do RobStride 02 é 380 g, não 405 g.
- **Massa**: de 16,9 para 16,6 kg.
- **Primeiro modelo 3D** do robô inteiro e da bancada de teste (seção 3.1).
- **Mini PC**: precisa ser do tipo compacto para caber no tronco.

### O que mudou da versão 0.3

- **Quadril**: a ordem das três juntas passou a ser lado, frente e giro. Os atuadores que abrem as pernas ficam dentro da pelve e o de giro desceu para dentro da coxa. Nada do quadril passa para trás do tronco, e a profundidade do robô caiu de 223 para 172 mm (seção 3.1).
- **Tornozelo**: o eixo subiu de 55 para 60 mm e a canela ficou com 195 mm. Com 55 mm, o pé encostava na canela ao inclinar para o lado.
- **Teste com as juntas dobradas**: o modelo 3D agora procura colisão com as pernas dobradas até o limite de cada junta. Ele achou três encostos no tornozelo da versão 0.3, já corrigidos.
- **Prévia da carenagem**: as cascas foram modeladas por cima do esqueleto, para ver a aparência com as medidas reais antes de comprar (seção 9.1).

### O que mudou da versão 0.4

- **Braços com atuadores menores**: as quatro juntas de cada braço passam do RobStride 02 (78,5 mm, 380 g) para o RobStride 00 (57 mm, 310 g). O braço afina de 94 para 66 mm, o robô perde 0,6 kg e a lista de importados fica US$ 35 mais barata (seções 5.4 e 9.1).
- **Ombros mais juntos**: a distância entre os ombros cai de 270 para 248 mm, e a largura nos ombros, com a carenagem, de 364 para 314 mm.
- **Braço em repouso 8° aberto**: a pelve (236 mm) é mais larga que os ombros, então o braço pendurado reto bateria nela. O limite de baixo do ombro lateral passa de 0° para 8°, e a maior largura do robô passa a ser nas mãos (seção 3.1).
- **O que falta confirmar**: do RobStride 00 só tenho os dados das lojas. A furação e o flange estão no modelo como suposição, até ler o manual oficial.

### O que mudou da versão 0.5

- **Tornozelos com atuadores menores**: as duas juntas de cada tornozelo passam do RobStride 02 (78,5 mm) para o RobStride 00 (57 mm). O atuador deitado sobre o pé desceu 20 mm, e o bico do sapato caiu de 105 para 73 mm de altura (seções 5.4 e 9.1).
- **O que se perde**: o tornozelo não segura mais o peso todo do robô na ponta de um pé só (folga de 0,8x; antes era 1,0x). Em pé e andando a folga é de 2,1x.
- **Eixos do tornozelo desencontrados**: o eixo que inclina o pé para o lado fica 20 mm abaixo do eixo que leva o pé para cima e para baixo. O software de cinemática tem de levar isso em conta.
- **Massa**: de 16,0 para 15,8 kg, tirados dos pés, que é onde mais ajuda a perna a balançar.

### O que mudou da versão 0.6

- **Giro do quadril com atuador menor**: as duas juntas passam do RobStride 02 para o RobStride 00. A coxa afina de 103 para 82 mm em cima e fica com a mesma largura do quadril ao joelho (seções 5.4 e 9.1).
- **Dois modelos de atuador em vez de três**: o RobStride 02 sai do projeto. A bancada testa um RobStride 06 e um RobStride 00, e a reserva é de um de cada. A lista de importados cai de US$ 3.905 para US$ 3.720.
- **Eixo de giro na linha da perna**: ele passa a cruzar o joelho e o tornozelo. Antes ficava 8 mm para dentro.
- **Massa**: de 15,8 para 15,6 kg.
- **O que falta confirmar**: 14 dos 20 atuadores agora são RobStride 00, com furação suposta no modelo. Falta também saber quanto esforço de lado o rolamento de saída dele aguenta, porque no giro do quadril o peso do robô passa por ele (seção 5.4).

### O que mudou da versão 0.7

- **Manual do RobStride 00 lido**: a furação do modelo 3D deixou de ser suposição (seção 5.1). O flange de saída usa 6 parafusos M3 em círculo de 27 mm, diferente do RobStride 06 (M4 em círculo de 24 mm), então cada atuador tem a sua alavanca e o seu espaçador na bancada.
- **Torque parado menor que o nominal**: o manual dá 5 N·m contínuos girando, mas só 3,6 N·m com o eixo parado, que é como o robô segura uma postura. A folga do ombro para segurar 300 g com o braço esticado cai de 1,7x para 1,3x, e a do tornozelo em pé, de 2,2x para 1,6x (seções 6.2 e 6.3).
- **Conector na lateral**: o plugue do RobStride 00 entra de lado, perto do fundo do atuador. O modelo passou a reservar 12 mm para ele em cada um dos 14 atuadores. Por causa disso o sapato subiu de 73 para 82 mm no bico, e o atuador de giro do braço desceu 14 mm (seções 3.1 e 9.1).
- **Bancada**: gabarito, espaçador, alavanca e suporte do RobStride 00 modelados.
- **O que o manual não diz**: a carga que o rolamento de saída aguenta de lado e a profundidade dos furos M3 da carcaça (seção 13).

### O que mudou da versão 0.8

- **Pernas mais juntas**: a distância entre os eixos das pernas caiu de 140 para 100 mm. A pelve estreitou de 236 para 196 mm com a carenagem, e o vão entre as coxas, de 71 para 31 mm (seções 3.1 e 9.1).
- **Braços junto ao corpo**: com a pelve mais estreita, o braço pendurado reto não encosta mais em nada (passa a 1 mm da pelve). O repouso passou de 8° para 3° de abertura, e a largura nas mãos, de 410 para 368 mm.
- **Pé deslocado para fora**: o pé continua com 85 mm de largura, mas fica 6,5 mm para fora da linha da perna (36 mm para dentro, 49 mm para fora). Sem isso os dois pés ficariam a 15 mm um do outro; assim ficam a 28 mm.
- **Quadril lateral mais folgado**: com o apoio mais perto do centro, o torque para ficar numa perna só cai de 17,2 para 12,3 N·m (folga de 2,1x para 2,9x).
- **O que se perde**: a base de apoio de lado, de borda a borda dos pés, cai de 225 para 198 mm (12% a menos). Com a outra perna parada, uma perna fecha 2° antes de encostar nela (eram 5°). Com os dois pés no chão lado a lado, o pé gira 18° para dentro antes de a ponta encostar no outro pé (eram 30°). O torque pedido ao tornozelo lateral sobe de 6,5 para 7,5 N·m (folga de 2,2x para 1,9x).
- **Driver e compras**: a primeira versão do driver dos atuadores em C# está em [`robo`](../robo/README.md), e a compra da etapa 2 está detalhada em [compras da etapa 2](04-compras-etapa-2.md).

### O que mudou da versão 0.9

- **Cabeça oval**: a esfera de 116 mm virou um ovo de 132 mm de altura, 110 mm de largura e 124 mm de profundidade, que afina para o queixo. O visor acompanha a forma (seção 9.1).
- **Pescoço numa gola**: o alto do peito ganhou um rebaixo redondo de onde sai o pescoço. O servo de giro do pescoço desceu para dentro do peito, entre os atuadores da frente dos ombros, e os plugues desses dois atuadores passaram a apontar para trás.
- **Mão no lugar da garra de duas hastes**: palma, quatro dedos que fecham juntos e polegar fixo. Continua sendo um servo por mão; os dedos não se mexem um a um (seção 4).
- **Peito arredondado**: o alto do peito fecha em curva, descendo do pescoço para os ombros, em vez da tampa reta. A altura do robô e a posição dos ombros não mudaram.
- **O que não se resolveu**: o pescoço quase não aparece. Para ele ficar à mostra como na referência, os ombros teriam de descer uns 30 mm ou o robô crescer para cerca de 93 cm (seção 13).

### O que mudou da versão 0.10

- **Ombros 20 mm mais baixos**: o eixo do ombro desceu de 735 para 715 mm. Na imagem de referência, ampliada para 90 cm, ele fica a cerca de 712 mm. A altura do robô continua em 900 mm.
- **Pescoço à mostra**: entre o alto do peito e o queixo ficam 16 mm de pescoço preto, visível de frente, de lado e de costas. A cabeça passou a ficar a 19 mm do peito (eram 3,6 mm).
- **Braço inteiro 20 mm mais baixo**: cotovelo a 565 mm, punho a 415 mm e ponta dos dedos a 315 mm do chão. Os comprimentos do braço não mudaram.
- **Peito mais curto**: a casca branca do peito tem 100 mm de altura (eram 120). Os atuadores da frente dos ombros ficam a 5 mm da bateria e do mini PC, então os ombros não descem mais que isso sem refazer o tronco.
- **Centro de massa**: de 488 para 483 mm de altura.

### O que mudou da versão 0.11

- **Cascas com superfície lisa**: o peito, as coxas, os braços e os sapatos da prévia deixaram de ter faixas horizontais. A canela ficou como estava, porque lisa ela enruga. As medidas não mudaram.
- **Cintura estudada e mantida**: ela não afina só com a casca, porque a bateria (106 mm de largura) e o mini PC (90 mm) ocupam essa altura. As duas saídas possíveis estão na seção 13; por decisão do projeto, fica como está.
- **Cotovelo e pernas avaliados**: o atuador do cotovelo já está centrado no braço e não pode ir mais para dentro, por causa da pelve. A parte de baixo da pelve tem de ser redonda em volta do eixo que abre a perna, e a coxa não afina por causa dos atuadores do joelho e do giro. Sem trocar atuador, a casca muda pouco nesses pontos.

### O que mudou da versão 0.12

- **Cascas arredondadas**: todas as cascas da prévia foram refeitas com seções ovais, no lugar de caixas de cantos arredondados. O peito tem a borda de baixo em arco e o alto abaulado, caindo para os ombros. A cintura é oval. A pelve virou uma bacia branca, com as juntas pretas por baixo e uma tampa branca atrás de cada quadril, no lugar das chapas pretas que apareciam nas costas. A coxa é oval e termina em arco em volta das juntas. A canela tem forma de panturrilha e ficou lisa. O ombro tem calota redonda, o braço é oval, o cotovelo ganhou tampa abaulada e o antebraço afina até o punho. O sapato tem bico redondo.
- **Sapato mais baixo**: 75 mm no bico (eram 82). O atuador lateral do tornozelo foi girado 90° em torno do próprio eixo, e o plugue passou a sair pelo lado de fora do pé. O suporte dele é peça impressa, então os furos acompanham o giro; o espaço do plugue continua livre em pé e nas 17 poses das pernas.
- **Cascas conferidas com as juntas dobradas**: o teste novo `cad/conferir_carenagem.py` dobra cada junta com as cascas no lugar. De 57 poses, 52 ficam livres; as outras cinco estão na seção 9.1.
- **Cotovelo não chega a 120°**: com as cascas ele dobra até 107°. A 115° são as próprias chapas do braço e do antebraço que se encostam, o que nenhuma versão anterior tinha conferido. A decisão está na seção 13.
- **Folgas**: o braço pendurado reto passa a 3,3 mm da pelve (eram 0,5 mm). A cabeça fica a 15 mm do peito (eram 19), e o pescoço à mostra caiu de 16 para cerca de 10 mm, porque o alto do peito ficou abaulado.
- **O que não mudou**: massa, centro de massa e as medidas do esqueleto. As 17 poses das pernas do esqueleto continuam livres.

### O que mudou da versão 0.13

- **Cotovelo dobra os 120°**: o corpo do antebraço ficou 13 mm mais curto em cima, porque o canto da frente dele batia no disco de baixo do braço perto de 115°. A casca do antebraço ganhou um entalhe na frente, junto ao cotovelo, para não encostar no fundo do braço.
- **Pescoço de volta aos 16 mm**: o alto do peito baixou de 759 para 752 mm, e a cabeça voltou a ficar a 19 mm do peito. Para ainda cobrir os atuadores da frente dos ombros, o alto do peito ficou menos abaulado.
- **Riscos escuros corrigidos**: eram cantos do esqueleto furando as cascas (chapa da canela, chapa da coxa e servo do punho), os ocos do atuador do ombro furando a parede da calota e um degrau na frente da coxa. As cascas ficaram mais cheias nesses cantos. O ombro ficou 2 mm mais largo, e a casca do braço passou de 9,7 para 6,2 mm do peito.
- **Conferência das cascas**: 55 de 57 poses livres (eram 52). As duas que sobram estão na seção 9.1.
- **Centro de massa**: de 483 para 482 mm de altura, pelo antebraço mais curto. A massa não mudou.

### O que mudou da versão 0.14

- **Cintura fina**: a bateria passou a ficar de comprido, da frente para trás, e a cintura caiu de 125 para 90 mm de largura (124 mm de profundidade). A bateria é a mesma, então a autonomia não muda.
- **Mini PC nas costas**: com a bateria de comprido ele não cabe mais atrás dela. Subiu para as costas do peito, sob uma casca abaulada que sai 24 mm para trás. A profundidade do robô passou de 192 para 213 mm.
- **Centro de massa**: 3 mm atrás do eixo do tornozelo (eram 2 mm à frente) e 493 mm de altura (eram 482). A bateria ficou de comprido, o mini PC subiu para as costas e o atuador lateral do tornozelo foi para a panturrilha.
- **Peito em V**: abaixo dos atuadores dos ombros o peito afina até a largura da cintura.
- **Juntas com luva branca**: o joelho e a frente do quadril ganharam uma luva branca presa ao corpo do atuador. O preto fica só nas pontas de cada junta. O cotovelo continua preto, como na referência.
- **Quadril por trás**: as duas tampas planas viraram duas cascas abauladas. Continuam sendo duas, porque cada uma acompanha a perna quando ela abre de lado.
- **Braço**: os discos de chapa em volta dos atuadores do braço passaram de 65 para 61 mm, e a casca do braço, de 67 para 64 mm de largura. Abaixo do atuador de giro o braço ganhou uma gola branca, que gira junto com o cotovelo: na frente ela para 36 mm acima do eixo do cotovelo, e atrás desce em volta da junta, como uma cotoveleira. O branco agora vai do ombro ao cotovelo, com uma emenda de 1 mm onde o braço gira. A calota do ombro ficou mais redonda vista de frente.
- **Cotovelo centrado**: o atuador do cotovelo foi 6 mm para dentro, para o conjunto (atuador, chapa do garfo e chapa do antebraço) ficar embaixo do braço e não sobrar para fora. Uma tampa preta abaulada fecha o lado de fora. O plugue dele passou a apontar para cima, dentro da gola.
- **Antebraço**: a chapa de fora ficou 17 mm mais curta. A casca começa logo abaixo do cotovelo, na largura da junta, e afina até o punho. Na frente ela tem um entalhe e um rasgo, por onde passam o fundo do braço e a chapa do garfo quando o cotovelo dobra.
- **Repouso do braço**: 6° aberto, com o cotovelo dobrado 12°, como na referência (eram 3° e o cotovelo reto). Com o cotovelo mais para dentro, o braço pendurado reto entra na pelve; o limite de baixo do ombro lateral passou de 0° para 2°. A 2° a folga é de 2,8 mm; no repouso, de 13 mm.
- **Tornozelo refeito, com biela**: o atuador que inclina o pé para o lado saiu de cima do pé e foi para a panturrilha, deitado, com o eixo a 166 mm do chão e a saída para trás. No tornozelo ficou só um pino, a 103 mm do chão, 43 mm acima do eixo da frente (antes o eixo lateral ficava 20 mm abaixo), e o pé inclina em volta dele. Uma manivela presa ao flange do atuador e uma biela de 63 mm, com um terminal rotular em cada ponta, levam o movimento até lá. Manivela, biela e pino formam um paralelogramo com braço de 20 mm, então o pé inclina o mesmo ângulo que o atuador gira. A biela fica à mostra atrás da canela, do lado de fora, como um tendão. A ordem das duas juntas inverteu: primeiro a lateral, depois a da frente. O atuador da frente fica preso a um berço preto com duas orelhas, uma na frente e outra atrás dele, que sobem até o pino; o flange dele gira o pé por uma chapa do lado de fora. Sem nada na frente do pé, o sapato pôde ficar baixo.
- **Peças a mais por tornozelo**: uma biela (haste roscada M5 com dois terminais rotulares M5), um pino de 8 mm e dois rolamentos. No modelo os terminais têm cabeça de 18 mm e rótula de 8 mm de largura, que são as medidas usuais do tamanho 5; eu não conferi em catálogo, e isso tem de ser medido na peça. Essas peças não entraram na conta de massa.
- **O que falta conferir no tornozelo**: a resistência do berço, da haste da canela e da manivela, que levam o peso da perna inteira; e a folga das rótulas, que vira jogo no pé (0,1 mm em cada rótula dá perto de 0,6°). A manivela fica no mesmo plano da chapa que segura o atuador, que por isso é aberta de um lado: dos 6 parafusos da carcaça ficam 4. Na panturrilha a estrutura do esqueleto é só essa chapa de 8 mm, atrás do atuador, que é fraca para o torque do joelho; ali a casca da canela vai ter de trabalhar como estrutura, e isso ainda não foi desenhado nem calculado.
- **Canela afinando até o tornozelo**: a casca vai do joelho ao tornozelo numa peça só. Mede 72 mm de largura no alto, 70 mm na panturrilha, onde fica o atuador deitado, e 40 mm no tornozelo; na referência ela afina até cerca de 45 mm. Vista de frente, ela afina em linha quase reta, da panturrilha ao pino. Vista de lado, tem 80 mm na panturrilha e 39 mm no tornozelo, e afina depressa, em 30 mm de altura, porque ali a haste da canela passa entre as duas orelhas do berço. Atrás, do lado de fora, a casca tem um rasgo por onde sai a biela. O que continua largo é o bloco preto logo abaixo: o atuador da frente do tornozelo, o berço e a chapa do pé somam 68 mm de largura, e a referência não tem nada assim.
- **O que o tornozelo novo custa**: com o pino a 103 mm do chão, inclinar o pé também leva a sola para o lado (35 mm a 20°). Com a perna na vertical e o outro pé no chão, a borda de dentro só sobe 12° antes de um sapato encostar no outro; com a perna aberta o mesmo ângulo, ou com as duas pernas inclinadas e os pés planos, vai aos 20°. A força de lado no chão também passa a pesar nesse atuador: com 15% do peso de lado (estimativa minha), o pedido sobe de 7,5 para 9,9 N·m, e a folga cai de 1,9x para 1,4x (seção 6.2). A biela leva 494 N nesse caso e 700 N com o atuador no pico.
- **Sapato**: virou um tamanco baixo em duas partes, como na referência. O contorno do pé deixou de ser um retângulo de cantos redondos: são três círculos (calcanhar, planta e bico) ligados por retas, com o bico mais estreito que a planta (72 mm contra 85) e redondo. A chapa do pé segue o mesmo contorno. A sola tem 14 mm e o cabedal é uma cúpula que vai a 41 mm do chão no peito do pé (o tamanco anterior tinha 77 mm, e o sapato inteiriço, 75). Ele é aberto em cima, em volta do atuador da frente do tornozelo, que fica parado quando o pé sobe e desce. Com o bico mais estreito, o giro da perna para dentro com os pés lado a lado passou de 14° para 24° com os sapatos (de 20° para 29° no esqueleto).
- **O que não deu para fazer**: esconder a emenda da coxa e cobrir o atuador da frente do quadril com a casca da coxa. Uma casca que gira com a coxa teria de ser redonda, com 104 mm de diâmetro, para não bater no que fica dentro (a coxa tem 80 mm). E por cima do atuador do quadril só sobram 2,5 mm até a pelve. A emenda da coxa ficou só mais fina, com 1 mm.
- **RobStride 05 no braço**: avaliado e não adotado. O manual do fabricante dá 46 mm de diâmetro por 44 de comprimento, 191 g, 1,2 N·m contínuos parado e 5,5 de pico. Ele só cabe no giro do braço e no cotovelo, e deixaria o cotovelo com folga de 1,1x para segurar 300 g (hoje 3,2x). O braço continua com o RobStride 00 (seção 5.4).

### O que mudou da versão 0.15

Esta versão fecha o que tinha ficado em aberto no tornozelo com biela e reforça a perna inteira, do pé ao quadril, a partir de uma conta de resistência. A conta completa está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md), gerada por `cad/resistencia.py`.

- **Conta de resistência**: cada peça da perna, do pé ao quadril, foi conferida em dois casos de carga. No passo normal (o peso todo numa perna, vezes 2, com o apoio no meio do pé) tudo passa, e a menor folga é de 2,0x, na chapa de trás do elo do quadril. No caso extremo (o mesmo peso na borda de dentro do pé, com força de lado, e os atuadores do tornozelo, do joelho e do giro todos no pico) tudo passa depois dos reforços descritos abaixo. As folgas menores são 1,1x (plástico sob os parafusos do disco do elo do quadril), 1,2x (braço da manivela) e 1,3x (chapa de fora da coxa e suporte do pé). As tensões admissíveis já têm fator 2 sobre a resistência do material. A conta é de mão, com fórmulas de viga, e supõe peças maciças de PA-CF seco; não substitui o ensaio da perna impressa.
- **Reforços no tornozelo**: a orelha de trás do berço passou de 8 para 11 mm, e a biela encosta direto nela, sem calço. A chapa do berço, entre as orelhas e o atuador da frente, passou de 8 para 10 mm: com 8 ela ficava em 1,0x. O braço da manivela ficou mais largo. A chapa presa ao flange do atuador da frente do tornozelo virou uma peça em L separada, o suporte do pé, com 10 mm de espessura e 56 mm de largura, aparafusada na chapa do pé; assim cada uma é impressa com as camadas no sentido do esforço. Abaixo do joelho, a chapa de fora da canela tem 15 mm no trecho entre os dois atuadores.
- **Disco do joelho**: o disco que prende a canela à carcaça do atuador do joelho passou de 8 para 13 mm; com 8 ele ficava em 0,7x. Para a perna não alargar por fora, o atuador do joelho foi 6 mm para dentro: o vão entre os dois joelhos caiu de 50 para 38 mm, e por fora nada mudou. Os 8 parafusos M3 desse disco ficam 5 mm mais compridos. O momento de lado da perna passa pela linha dos dois parafusos de baixo; ali o disco trabalha com 23 MPa no caso extremo (1,5x), já descontados os furos e os rebaixos das cabeças.
- **Coxa e quadril reforçados**: as chapas da perna ficam só do lado de fora, e o peso desce pelo meio. No caso extremo isso dá de 31 a 44 N·m de momento de lado, do joelho ao quadril. Com as chapas de 8 mm, a da coxa ficava em 0,6x e a do suporte do giro em 0,5x; a chapa de trás do elo do quadril já ficava no limite no passo normal, porque o peso desce 7 cm à frente dela. O que mudou:
  - As chapas de fora da coxa (uma abaixo e outra acima do atuador de giro) agora enchem a casca, de dentro até 1 mm da superfície. Ficam com 13 e 15 mm de espessura média, mais grossas no meio. Por fora a peça tem a forma da casca e é pintada de branco, como a canela. A largura da coxa não mudou.
  - O atuador da frente do quadril foi 8 mm para dentro, e o disco preso à carcaça dele passou de 8 para 13 mm. O vão entre esses dois atuadores caiu de 50 para 34 mm.
  - As duas prateleiras do atuador de giro passaram de 8 para 14 mm, e a emenda da coxa desceu 6 mm.
  - No elo do quadril, a chapa de trás passou de 8 para 12 mm, engrossada para trás, por baixo da almofada branca; a de lado tem os 13 mm do disco.
  - Os discos pretos do quadril e do joelho, por fora da coxa, ficaram retos, rentes à casca.
- **O que o reforço custa**: as três peças do quadril e da coxa passaram de 343 para 559 g por perna, se impressas maciças. A estimativa da perna subiu 0,25 kg, o robô foi de 15,85 para 16,35 kg e os torques exigidos subiram cerca de 3% (seção 6.2). Fechando para dentro, a perna agora encosta na pelve a 25° (antes, a 35°); o limite da junta é 20°. O joelho encosta a 130° (antes, a 135°); o limite é 120°. A coxa e o suporte do giro passam a ser impressos em PA-CF.
- **Casca da canela como estrutura**: da panturrilha para baixo, quem leva a carga é a própria casca, com parede de 2,5 mm, impressa numa peça só com a chapa do joelho e a haste do tornozelo. Uma antepara de 8 mm, com o contorno de dentro da casca, segura o atuador lateral pela face e fecha a seção; um piso embaixo dele liga as paredes à haste. Atrás da antepara a casca é uma tampa aparafusada, por onde se chega à manivela e à biela; a emenda aparece como uma linha de 0,8 mm atrás e dos lados da panturrilha. No caso extremo a casca trabalha com 7 MPa, 5 vezes abaixo do admissível. A antepara é o que segura a torção: sem ela fechando a seção, a torção passaria de 0,9 para perto de 40 MPa.
- **O que a casca estrutural custa**: a panturrilha ficou com 83 mm de fundo (eram 80): 1 mm a mais na frente, para sobrar parede em volta do atuador, e 2 mm atrás, para caber a porca que prende a rótula de cima da biela. A largura continua em 70 mm. A canela passa a ser impressa em PA-CF e pintada de branco, e não mais em ASA ou PETG.
- **Ferragens escolhidas**: terminais rotulares fêmea M5 nas duas pontas da biela, unidos por uma haste roscada M5; o pino é um parafuso M8 de haste lisa, classe 10.9, que gira em duas buchas de bronze com aba de 8 × 12 × 12 mm, prensadas no olhal da canela. No lugar de rolamento de esferas: um 608 de linha econômica aguenta 656 N parado, e a orelha de trás leva até 1.250 N. A lista está na [lista de materiais](02-lista-de-materiais.md). Essas peças somam 115 g por tornozelo e entraram na conta de massa: o robô passou de 15,62 para 15,85 kg. Com o reforço da coxa e do quadril ele vai a 16,35 kg, e o centro de massa fica a 485 mm de altura (eram 493).
- **Uma biela ou duas**: fica uma. A biela leva 700 N com o atuador no pico, e os terminais aguentam 5,2 kN. O que decide é o rolamento de saída do RobStride 00, que recebe essa força de lado e 7,7 N·m de momento; o manual não diz quanto ele aguenta. Se a bancada ou o fabricante mostrarem que não aguenta, entram duas bielas, uma de cada lado do eixo: o atuador passa a dar torque puro, cada biela leva metade da força e uma tira a folga da outra.
- **O que não deu para fazer**: medir a folga das rótulas e das buchas. Só dá com as peças na mão; ficou para a montagem da perna, na etapa 3. A casca também continua maciça no modelo 3D: a parede de 2,5 mm, os parafusos da antepara e da tampa e a passagem dos cabos ainda não foram desenhados.
- **Erro corrigido no teste do esqueleto**: na versão 0.15, o teste das pernas dobradas e a varredura das juntas (`cad/gerar.py` e `cad/varrer_juntas.py`) punham a biela no lugar errado quando o pé inclinava de lado. Ela ia parar no vão entre as pernas, então esses dois testes não conferiam a biela de verdade. O teste das cascas (`cad/conferir_carenagem.py`) sempre a pôs no lugar certo. Corrigido, os testes foram refeitos e o resultado é o mesmo: as 18 poses das pernas continuam livres, a varredura continua com 3 de 108 e 2 de 90 combinações com colisão, todas de um pé com a outra perna, e a biela não encosta em nada com o pé inclinado até 20° para cada lado.
- **O que a conta não fecha**: os rolamentos de saída dos atuadores. Como as chapas ficam só do lado de fora, o momento de lado da perna passa pelo rolamento de cada atuador, e reforçar as chapas não muda isso. No passo normal e no caso extremo, em N·m: tornozelo da frente, 11 e 24; joelho, 7 e 33; giro do quadril, 15 e 46; quadril, frente, 4 e 39; quadril, lado, 20 e 27. Os manuais não dão o limite (seção 13).

### O que mudou da versão 0.16

A peça da pelve que segura os dois atuadores laterais do quadril estava em aberto. Foi desenhada e conferida; a conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

- **Estrutura da pelve**: é uma peça só. Atrás, uma chapa de 10 mm, onde cada atuador é aparafusado pela face, com 8 parafusos M3. À frente dela, um bloco com um furo de 90 mm para cada atuador, que entra pela frente. Entre os dois furos sobra a espinha do meio, com 10 mm no ponto mais estreito; ela continua 24 mm abaixo do eixo, como quilha. Em cima, o piso da bateria, de 4 mm, que vai até a frente da cintura. Do eixo para cima o bloco enche a bacia branca até 1 mm da superfície, como as chapas de fora da coxa. Por baixo de cada atuador fica só o anel da chapa de trás, redondo em volta do eixo, para a perna abrir e fechar.
- **O que mudou em volta**: os dois atuadores laterais do quadril foram 2 mm para a frente, para a chapa de trás ter 10 mm no lugar de 8. O conector de cada um passou a apontar 45° para cima e para o meio do robô. Apontando para cima, como estava, ele ficava a 2 mm da bateria, sem lugar para o plugue. O bloco tem um rasgo da frente até o conector, por onde o atuador entra e o cabo sai.
- **Resultado da conta**: o peso desce à frente da chapa de trás e tenta arrancar o atuador dela, com 19 N·m no passo normal e 26 N·m no caso extremo, mais 18 N·m do giro da perna e da força de lado. A conta supõe que só seguram os 4 parafusos que têm o bloco logo à frente. O mais puxado leva 334 N no passo normal e 634 N no caso extremo. O plástico sob a arruela dele fica em 3,1x e 1,6x, e a chapa, em 4,0x e 2,1x. Entre a espinha e o bloco de cima os esforços são baixos, porque ali a peça é maciça.
- **Perna fechando**: a quilha é 14 mm mais curta que o volume que o modelo usava no lugar da pelve. Fechando, a perna não encosta mais na pelve a 25°: fica livre até 35°, 15° além do limite da junta, que é até onde a varredura vai.
- **Massa**: a peça tem 285 g se impressa maciça em PA-CF. A estimativa da pelve (600 g, com a casca) e a massa do robô não mudaram.
- **Impressão**: com a chapa de trás na mesa e os furos dos atuadores de pé. Mede 110 × 189 × 93 mm e cabe na K2 Plus.
- **O que não foi feito**: a ligação do piso com as paredes da cintura, que ainda são um volume simples; os furos dos 16 parafusos e os rebaixos das cabeças, que não estão no modelo; o caminho dos cabos dos dois atuadores, da frente do bloco até o tronco; e a fixação da bateria. O manual do RobStride 06 não cota a direção em que o plugue entra no conector: conferir com a peça na mão.

### O que mudou da versão 0.17

A cintura era só um volume em volta da bateria. Virou peça: a caixa da bateria, que sai na mesma impressão da estrutura da pelve, com uma tampa na frente e outra atrás. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

- **Caixa da bateria**: o piso de 4 mm, duas paredes de lado e um teto de 3,5 mm, na mesma peça da estrutura da pelve. É um tubo aberto na frente e atrás, e a bateria entra pela frente, como uma gaveta, com 1 mm de folga em volta. Por fora as paredes são a faixa preta da cintura: têm 8,5 mm de espessura no meio e 2,7 mm nas pontas, onde a faixa faz a curva. Elas nascem do bloco da pelve e da chapa de trás, sem emenda. Aparafusar as paredes no piso não dava: logo abaixo delas ficam os furos dos dois atuadores laterais do quadril, com 2 a 3 mm de plástico por cima.
- **Tampa da frente**: é a frente da faixa preta. Fica presa por 4 parafusos M3 em dois batentes de 8 mm, um sob o piso e outro sobre o teto. O de baixo tem só 34 mm de largura, porque dos lados dele passam os dois atuadores do quadril e os conectores deles, que entram pela frente.
- **Tampa de trás**: as costas da faixa, da pelve até 2 mm abaixo do mini PC, com um canal de 16 × 6 mm por dentro.
- **Caminho dos cabos**: um duto de 16 × 8 mm por cima da espinha da pelve e por baixo do piso, da frente do bloco, onde saem os cabos dos dois atuadores laterais do quadril, até as costas. Dali os cabos sobem pelo canal da tampa de trás e entram no peito por baixo do mini PC. A bateria ocupa a cintura inteira; pela frente os cabos ficariam no caminho dela.
- **Cantos da cintura**: a seção da faixa ficou com os cantos um pouco mais cheios, cerca de 2 mm a mais na diagonal. Com a forma antiga, os cantos da bateria furavam a faixa. A largura (90 mm) e a profundidade (124 mm) são as mesmas, e nas imagens da prévia a diferença não aparece.
- **Resultado da conta**: a cintura sobra. A carga é o que fica do piso da bateria para cima, 7,5 kg com os dois braços. No caso extremo, com os quatro atuadores dos ombros no pico (28 N·m para a frente e 28 N·m para o lado) e 28 N·m de giro, as paredes ficam em 1,7 MPa, contra 35 MPa admissíveis. A conta só usa as duas paredes de lado e supõe que o peito é preso nas duas.
- **Massa**: a peça da pelve com a caixa tem 491 g se impressa maciça em PA-CF (eram 285 g); a tampa da frente, 68 g; a de trás, 33 g. A estimativa da pelve passou de 600 para 750 g e a do tronco, de 1,20 para 1,05 kg: a cintura já estava na conta do tronco, então a massa do robô não mudou. O centro de massa subiu 2 mm, para 487 mm.
- **Impressão**: como antes, com a chapa de trás na mesa. A caixa sobe aberta para cima, e os batentes têm a face de trás a 45°, para sair sem suporte. A peça passou a medir 108 × 189 × 190 mm e cabe na K2 Plus. As tampas são impressas de pé.
- **Conferência**: nenhuma interferência entre componentes; as 18 poses das pernas, as 58 poses das cascas e a varredura das juntas deram o mesmo resultado da versão 0.17.
- **O que não foi feito**: a fixação do peito no alto das paredes, porque o peito ainda é um volume; os furos e parafusos das tampas; e a fixação da bateria dentro da caixa. A tampa da frente fica, da metade para cima, por baixo da ponta da casca branca do peito, e a de trás é segura em cima pela casca das costas: isso se resolve quando as cascas ganharem espessura e divisão. A medida da bateria no modelo é a das células; o pacote pronto pode ser alguns milímetros maior (seção 13).

### O que mudou da versão 0.18

O peito do esqueleto era só um volume. Virou peça: uma banheira aberta na frente, por dentro da casca branca. Ela segura os dois atuadores da frente dos ombros, o servo de giro do pescoço e o mini PC, e é aparafusada nas paredes da caixa da bateria. Os outros dois atuadores dos ombros, os de lado, continuam pendurados na saída dos da frente. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

- **Forma**: uma chapa das costas de 5 mm, do teto da caixa da bateria ao alto do peito; um disco de 8 mm de cada lado, que fecha a ponta da banheira e onde o atuador é aparafusado pela face, com 6 parafusos M3; uma parede de 4 mm que acompanha a casca por dentro, dos discos à chapa das costas e de um ombro ao outro por cima, com o furo do pescoço; e uma prateleira com duas nervuras para o servo de giro do pescoço. A peça fica a 1 mm da superfície da casca, como as chapas de fora da coxa.
- **Berço**: por baixo de cada atuador, o espaço entre o arco de baixo do peito e o corpo do atuador é cheio. Esse bloco desce por fora da parede da caixa da bateria e encosta nela numa área de cerca de 68 × 35 mm. É por ele que os esforços do braço chegam à cintura.
- **Fixação na cintura**: 4 parafusos M4 de cada lado, de dentro da caixa da bateria para o berço, com a cabeça escareada na parede. Só dá para apertar com a bateria fora.
- **Montagem**: o atuador do ombro entra reto pela frente, com o cabo já ligado e 3 mm recuado para o meio; depois encosta no disco, com a saída passando pelo furo. Por isso, à frente do eixo do ombro, o berço não sobe além do fundo do atuador. O servo do pescoço entra por cima, por um rasgo no teto da peça.
- **Resultado da conta**: o peito sobra. No caso extremo, com cada atuador do ombro no pico de 14 N·m, o parafuso M3 mais puxado do disco fica em 36 MPa (11,7x); o disco, na flexão entre camadas, em 10,3 MPa (1,9x, a menor folga do peito); a chapa das costas, com os dois braços abrindo ao mesmo tempo, em 4,6 MPa (7,7x); o parafuso M4 mais carregado da cintura, em 38 MPa de corte (6,6x); e o furo dele na parede da caixa, em 15,5 MPa (2,3x).
- **O que a conta supõe**: o torque de cada ombro desce pelo berço do lado dele até a parede da caixa. O meio do peito não entra nessa parte da conta: a peça é aberta na frente e torce com facilidade de um ombro para o outro.
- **Rolamentos dos ombros**: os dois atuadores de cada ombro entraram na lista dos rolamentos que o manual não cobre. O da frente leva de lado o torque de abrir o braço (4,7 N·m com o braço esticado segurando 300 g, 15,8 N·m no pico) e o de lado leva o de levantar o braço para a frente (2,9 e 14 N·m), os dois com 41 N de força.
- **Massa**: a peça tem 270 g se impressa maciça em PA-CF. Ela sai da estimativa de 1,05 kg do tronco, então a massa do robô e o centro de massa não mudaram.
- **Material**: o peito passou de PETG-CF ou ASA para PA-CF, porque agora é suporte de atuador.
- **Impressão**: com a chapa das costas na mesa e a frente aberta para cima. A peça mede 81 × 174 × 101 mm e cabe na K2 Plus. Foi desenhada para sair sem suporte; falta conferir no fatiador o alto do furo de 38 mm de cada disco e a borda de baixo dos discos.
- **Aparência**: na prévia a diferença é só nos ombros. O disco preto aparece na fresta entre o peito e o braço e na axila, por baixo do arco do peito. A silhueta é a mesma.
- **Conferência**: nenhuma interferência entre componentes; as 18 poses das pernas, as 58 poses das cascas e a varredura das juntas deram o mesmo resultado da versão 0.18.
- **O que não foi feito**: os furos dos parafusos e os insertos de rosca; a fixação do mini PC e do servo do pescoço; a passagem dos cabos pela chapa das costas; e a fixação da casca branca na peça. As cabeças dos 6 parafusos de cada disco precisam ficar embutidas, porque sobra 1 mm entre o disco e o suporte do ombro, que gira. O resto do tronco (cabos, parafusos e casca) continua sendo uma estimativa de massa.

### O que mudou da versão 0.19

O pescoço e a cabeça do esqueleto eram só volumes. Viraram duas peças, e o movimento da cabeça foi conferido no modelo pela primeira vez. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md) e o teste do movimento, em [`cad/saida/cabeca-poses.md`](../cad/saida/cabeca-poses.md).

- **Pescoço**: uma peça que gira com o servo de giro, que continua dentro do peito. Embaixo é uma coluna de 38 mm, aparafusada no disco desse servo. Em cima é uma bola de 54 mm, centrada no eixo de inclinação, a 786 mm do chão. A bola é um copo: o servo de inclinação entra nela por cima e fica de pé, com o eixo atravessado. Antes o desenho dizia que esse servo ficava dentro da cabeça; ele ficou no alto do pescoço, e o corpo dele não inclina junto.
- **Estrutura da cabeça**: duas chapas de 3 mm descem até o eixo de inclinação, uma de cada lado da bola. A da esquerda é aparafusada no disco de saída do servo. A da direita gira num pino M4 preso na parede de 5 mm da bola. Em cima, as duas são unidas por um prato de 4 mm, que passa 2 mm acima do canto do servo e vai até a casca. A casca, a câmera e o alto-falante ficam presos nesse prato. A peça entra por cima, depois do servo.
- **Soquete**: a casca da cabeça ganhou por baixo um furo redondo em volta da bola, com 1 mm de folga. Como a bola é centrada no eixo, o furo continua fechado por ela quando a cabeça inclina.
- **Garganta**: no primeiro desenho a borda da frente da cabeça batia na coluna do pescoço já a 15° olhando para baixo. A metade da frente da coluna passou a afinar em cone, e a seção mais fina do pescoço ficou com 29 mm da frente para trás.
- **Movimento conferido**: giro de 70° para cada lado e inclinação de 30° para cima e para baixo, de 10 em 10°, com os braços em repouso e levantados: 105 de 105 poses livres. A cabeça fica a 19 mm do peito parada, a 7,7 mm olhando 30° para baixo e a 16,6 mm olhando 30° para cima. Ela não encosta na casca das costas, onde fica o mini PC.
- **Resultado da conta**: sobra em tudo, porque a carga é pequena. No caso extremo, com os dois servos travados em 2,9 N·m, a garganta fica em 1,1 MPa de flexão (18x) e 1,2 MPa de torção (8,4x), e a chapa presa ao disco do servo, em 15,4 MPa (2,3x, a menor folga). A queda do robô sobre a cabeça não entra na conta.
- **Câmera e alto-falante**: entraram no modelo como caixas de reserva de espaço, em cima do prato: a câmera de 18 × 38 × 38 mm atrás do visor e o alto-falante de 20 × 40 × 40 mm na parte de trás da cabeça. Os modelos ainda não foram escolhidos, e as medidas são estimativa. O teste de interferência passou de 22 para 24 componentes e continua sem nenhuma.
- **Massa**: o pescoço tem 51 g e a estrutura da cabeça, 47 g, impressos maciços em PA-CF. Com 30 g de câmera e 40 g de alto-falante, saem da estimativa de 450 g da cabeça; sobram 282 g para a casca, o visor, o microfone e os cabos. A massa do robô e o centro de massa não mudaram.
- **Impressão**: as duas peças de cabeça para baixo. O pescoço mede 54 × 42 × 45 mm e a estrutura da cabeça, 116 × 103 × 53 mm.
- **Aparência**: mudou por baixo da cabeça. A ponta de baixo do ovo foi cortada pelo soquete: o queixo branco subiu de 768 para 770 mm na frente e a borda de trás ficou a 782 mm. No lugar aparece a bola preta. O pescoço à mostra passou de 16 mm para 18 mm na frente e 30 mm atrás, e deixou de ser um cilindro reto. De frente a diferença é pequena; de lado e de costas ela aparece. A referência tem um pescoço preto fino e mais comprido, sem bola.
- **Conferência**: nenhuma interferência entre componentes; as 18 poses das pernas, as 58 poses das cascas e a varredura das juntas deram o mesmo resultado da versão 0.19.
- **O que não foi feito**: os furos dos parafusos dos discos dos dois servos e os da carcaça do servo de inclinação, que não achei cotados nas folhas de dados; a bucha do pino; o caminho dos cabos da cabeça, do canal atrás do pescoço para dentro do peito, com folga para o giro; a espessura, a divisão e a fixação da casca da cabeça e do visor, que no esqueleto continuam sendo volumes; e o lugar do microfone.

### O que mudou da versão 0.20

As quatro peças de cada braço eram chapas simplificadas de 8 mm. Foram redesenhadas a partir da conta de resistência, que está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

- **O que a conta mostrou nas chapas antigas**: duas não passavam. No suporte do ombro, a tira de 6 × 44 mm entre os dois atuadores ficava em 29 MPa de torção (o limite é 20) e 53 MPa de flexão no sentido fraco (o limite é 35). Na chapa de trás do braço, a janela do plugue deixava duas tiras de 9 mm, que iam a 73 MPa. As outras seções passavam com 1,07x.
- **Regra de carga**: cada peça do braço aguenta 14 N·m, o torque de pico do atuador, em qualquer direção e em cada junta. O momento de lado numa junta é o torque de outro atuador em alguma pose. No cotovelo isso equivale a 67 N na mão. No uso normal a carga é o braço esticado na horizontal segurando 300 g, vezes 2: 6,1 N·m no ombro.
- **Como ficaram**: as peças passaram a encher a casca por dentro, até 1 mm da superfície, como as chapas de fora da coxa.
  - *Suporte do ombro* (68 g): o disco de trás, onde o atuador lateral é preso pela face; uma luva de 2,5 mm em volta do corpo desse atuador, com 37,5 mm de comprimento; e uma sela do lado do tronco, de 7 a 16 mm, que liga tudo ao cubo do atuador da frente.
  - *Braço* (161 g): uma coluna atrás, com 56 mm de largura e 14 mm de espessura; um piso de 8 mm com o contorno de dentro da casca, onde o atuador de giro é preso; e um encosto, que é a coluna avançando até o corpo desse atuador, dos dois lados do plugue.
  - *Garfo do cotovelo* (91 g): um teto de 8 mm, uma chapa de lado de 8 mm que vai para trás até a casca, por dentro da cotoveleira, e uma cunha no canto entre os dois, por cima do atuador do cotovelo.
  - *Antebraço*: a chapa de fora passou de 40 para 52 mm de largura, com o canto da frente chanfrado. O corpo do antebraço continua sendo um volume.
- **Resultado da conta**: tudo passa. No caso extremo as folgas menores são 1,2x (chapa de fora do antebraço), 1,3x (torção da coluna do braço, logo acima do atuador de giro) e 1,4x (piso do braço); no uso normal a menor é 3,1x. Fica perto do que a seção 10 pede: o plástico cede perto de 1,5 vez o pico do atuador. A queda do robô sobre o braço não entra na conta.
- **Corrigido no caminho**: três desenhos intermediários foram descartados pelos testes. A chapa mais larga do antebraço batia no garfo com o cotovelo a 120°; daí o chanfro. Uma parede fechada em volta do atuador de giro resolvia a torção, mas o atuador não entrava nela na montagem; foi trocada pelo encosto, que deixa o atuador entrar pela frente. E a luva do ombro, quando ia até o fundo do atuador, furava a casca branca na frente do ombro; foi encurtada para 37,5 mm.
- **Massa**: as três peças do ombro ao cotovelo passaram de 167 para 319 g por braço, se impressas maciças em PA-CF. A estimativa delas, com as cascas, subiu de 150 para 370 g. O robô foi de 16,35 para 16,79 kg e o centro de massa subiu de 487 para 491 mm.
- **O que a massa custa**: os torques exigidos das pernas subiram cerca de 3%. O joelho a 60° numa perna só passou de 1,3x para 1,2x de folga, e o ombro segurando 300 g com o braço esticado, de 1,3x para 1,2x (seção 6.2). Na conta de resistência das pernas nenhuma peça deixou de passar; no passo normal a menor folga passou de 2,0x para 1,9x.
- **Rolamentos**: o atuador de giro do braço e o do cotovelo entraram na lista dos rolamentos que o manual não cobre (seção 13): até 14 N·m de lado em cada um.
- **Impressão**: o suporte do ombro com o disco de trás na mesa (54 × 75 × 63 mm), o braço com o piso na mesa e a coluna de pé (83 × 62 × 130 mm), o garfo com a chapa de lado na mesa (78 × 51 × 84 mm). O material das quatro peças passou de PETG-CF para PA-CF, que é o da conta.
- **Aparência**: a silhueta não mudou, porque as peças ficam dentro das cascas. No alto do ombro, na fresta entre o peito e o braço, aparece um pouco mais de preto, que é a sela.
- **Conferência**: nenhuma interferência entre componentes. As 4 peças do braço foram testadas contra todas as outras em 25 poses (abrir, levantar, girar e dobrar): só se cruzam nas duas poses que a especificação já proibia, com o braço girado para dentro e o cotovelo dobrado. As 18 poses das pernas, as 58 das cascas, as 105 da cabeça e a varredura das juntas deram o mesmo resultado da versão 0.20.
- **O que não foi feito**: os furos e rebaixos dos parafusos (os do flange do atuador de giro atravessam a cunha do garfo); o caminho dos cabos pelas quatro juntas; a fixação das cascas brancas nas peças; e o corpo do antebraço, que no modelo é um bloco maciço de 228 g contra 150 g da estimativa. A ordem de montagem (cada atuador entra pela frente, já com o cabo ligado) foi pensada, mas não ensaiada.

### O que mudou da versão 0.21

O corpo do antebraço era um bloco maciço, e a mão ficava pendurada só no disco do servo do punho. Os dois foram desenhados. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

![Antebraço e punho, do lado do tronco](imagens/antebraco-punho.png)

- **Corpo do antebraço**: virou uma calha oca, de 2,5 mm de parede, que segue a casca por dentro a 1 mm da superfície, como as outras peças do braço. Ela é aberta do lado do tronco e fechada por uma tampa. Em cima tem um teto de 4 mm, 60 mm abaixo do eixo do cotovelo; embaixo, um piso de 5 mm. A chapa de fora, que desce do cotovelo, não mudou.
- **Servo do punho**: entra de lado pela abertura da calha e fica entre uma prateleira, embaixo da metade de trás dele, e uma travessa, por cima. Um colar em cada ponta segura os lados dele. Ele subiu 9,5 mm, para dar lugar ao piso e ao prato.
- **Punho**: o piso da calha tem um furo de 22,4 mm. O pescoço da mão passa por ele e é preso num prato de 30 mm, que fica por cima do piso e é mais largo que o furo; o prato é preso no disco do servo. Por baixo do piso a mão tem um batente de 29 mm. Forçada de lado, a mão apoia no piso pelo batente e pelo prato, e o servo só leva o giro. O piso faz de mancal, plástico com plástico. A mão ficou no mesmo lugar.
- **Corrigido no caminho**: a primeira calha tinha a parede toda de 2,5 mm, e a conta achou dois pontos fracos. A força de lado na mão não tinha por onde passar da chapa de fora para a calha: ia para o teto, que dobraria. Embaixo do teto a parede de fora passou a ter os 8 mm da chapa e afina até o colar de cima do servo; ela trabalha como viga em pé, apoiada no teto e nesse colar. E a calha, por ser aberta, não aguentava sozinha a torção com o servo do punho travado (10,9 MPa entre camadas, para 10 admissíveis); os dois colares do servo prendem a calha de 25 em 25 mm, e a torção passa de um para o outro pela parede da frente e pela de trás. Em volta do piso a parede dá a volta inteira, como uma aba, para reforçar a faixa estreita ao lado do furo.
- **Resultado da conta**: tudo passa, sem contar com a tampa. Nas partes novas a menor folga no caso extremo (67 N na mão, em qualquer direção) é 2,3x, na parede de fora da calha; o piso do punho fica com 3,1x. A chapa de fora, que não mudou, continua com 1,2x, a menor do braço. No uso normal a menor folga das partes novas é 14x.
- **Atrito no punho**: no caso extremo o atrito do prato e do batente no piso chega a 1,5 N·m, metade dos 2,9 N·m do servo. No uso normal é desprezível. O coeficiente usado (0,3) é estimativa.
- **Giro do punho**: a mão foi girada de 90° para um lado a 90° para o outro em quatro poses do braço, e não encosta no antebraço em nenhuma. Com o braço colado no corpo (2° de abertura) e o polegar virado 60° ou mais para a coxa, o polegar entra na coxa; a 30° passa, e com o braço em repouso (6°) passa em todo o giro. Ficou como limite na tabela de juntas (seção 5). No modelo o punho ainda não é uma junta que se mexe: o teste girou a mão à parte.
- **Massa**: o antebraço pesa 142 g e a tampa 13 g, se impressos maciços em PA-CF: 155 g por braço, contra 228 g do bloco. A estimativa passou de 150 para 155 g, e o robô, de 16,79 para 16,80 kg. O centro de massa não mudou. No ombro, segurando 300 g com o braço esticado, o torque exigido passou de 3,04 para 3,05 N·m, e a folga continua em 1,2x (seção 6.2).
- **Largura**: a medida do esqueleto com os braços em repouso passou de 366 para 369 mm, porque a calha enche a casca do antebraço. A casca não mudou, e por fora o robô tem a mesma largura.
- **Impressão**: o antebraço com a chapa de fora na mesa e a calha aberta para cima (69 × 60 × 168 mm). O bolso do servo, os colares, o piso e o teto sobem de pé, sem suporte por dentro; a parede de fora da calha, que é curva, precisa de suporte por baixo. A tampa (66 × 8 × 66 mm) com a face de fora para baixo, e o prato deitado.
- **Aparência**: não mudou. Tudo fica dentro da casca do antebraço; na comparação com a prévia da versão 0.21 só muda a fenda da casca junto ao cotovelo, onde a chapa de fora, que agora desce até a calha, aparece alguns milímetros a mais.
- **Conferência**: nenhuma interferência entre componentes. As 6 peças do braço foram testadas contra todas as outras nas 25 poses do braço, com o mesmo resultado da versão 0.21: só se cruzam nas duas poses que a especificação já proibia. As 58 poses das cascas e as 105 da cabeça deram o mesmo resultado. As 18 poses das pernas e a varredura das juntas não foram rodadas de novo: nada nas pernas mudou.
- **O que não foi feito**: os furos dos parafusos do servo na calha, do prato no disco do servo, do pescoço da mão no prato e da tampa; a posição dos furos da carcaça do STS3215 precisa ser conferida com o servo na mão. O cabo do servo da mão, que tem de atravessar o punho com folga para os 180° de giro. O desgaste do piso, que só aparece em ensaio. Atrás do servo a parede da calha fica com 2,1 mm, porque o bolso come um pouco dela. A fixação da casca branca e o mecanismo da mão continuam em aberto.

### O que mudou da versão 0.22

A mão tinha a forma de mão, mas os dedos eram um bloco parado: faltava o mecanismo. Ele foi desenhado, e a mão passou a ser uma pinça com forma de mão. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

![Mão esquerda. Vista da frente do robô: aberta, no meio do curso e fechada. Depois, do lado da coxa, de costas sem a tampa, e fechada](imagens/mao.png)

- **Como funciona**: o servo fica de pé dentro da palma, com o eixo atravessado, na linha dos nós dos dedos. Os quatro dedos são uma peça só: um braço de cada lado da palma e, por baixo dela, a barra de onde os dedos saem. O braço da frente é preso no disco do servo e o de trás gira num pino de 4 mm. O servo gira os dedos direto, sem tendão, engrenagem nem biela.
- **Polegar**: é fixo. Nasce num reforço da palma do lado da coxa e desce quase paralelo aos dedos, na frente do indicador e do médio. É a garra fixa da pinça: os dedos fecham até encostar nele.
- **Curso**: 58°. Abertos, os dedos ficam a 43 mm da ponta do polegar; fechados, encostam nele. A mão pega o que tiver até uns 40 mm de espessura.
- **Força**: travado, o servo aperta com 62 N na ponta do polegar. Para segurar os 300 g só por atrito (coeficiente 0,3, vezes 2 pelo tranco) ele precisa de 0,46 N·m, e o fabricante dá 0,98 N·m de torque nominal: 2,1x. O coeficiente de atrito é estimativa.
- **Palma**: é oca. O servo entra pelas costas da mão e uma tampa fecha. A parede e a tampa têm 3,35 mm, e o teto, por cima do servo, 6 mm; é no teto que o pescoço da mão é preso. A palma ficou 2 mm mais grossa (32 mm) e a mão, 3 mm mais comprida (103 mm).
- **Corrigido no caminho**: no primeiro desenho o polegar saía a 45° da palma. Os dedos passavam por baixo dele sem apertar nada, e ele encostava na coxa com o braço colado no corpo. O polegar passou a descer quase paralelo aos dedos, e a barra foi recortada para que sejam os dedos, e não ela, que encostam nele. A conta também pediu o teto de 6 mm (era 5) e a parede de 3,35 mm (era 2,35).
- **Resultado da conta**: tudo passa. No caso extremo (o servo travado, com a força toda num dedo só) a menor folga é 1,6x, na torção da barra dos dedos. A parede da palma onde o polegar nasce fica com 1,9x. O teto, com a mão forçada de lado com 67 N, fica com 2,0x.
- **Testes**: os dedos giram do aberto ao fechado sem encostar na palma, no servo nem no polegar. Com os dedos abertos, no meio e fechados, a mão foi girada no punho de 90° para um lado a 90° para o outro, de 30 em 30°, em quatro poses do braço: 84 combinações, todas livres, inclusive com o braço colado no corpo (2° de abertura). Com isso saiu o limite que a versão 0.22 punha no giro do punho. No teste da carenagem o resultado é o mesmo de antes, 56 de 58 poses livres; o braço pendurado reto, que já não era permitido porque o cotovelo entra na pelve, agora também põe o polegar na coxa. O teste da cabeça não mudou. Os testes das pernas não foram repetidos, porque nada nelas mudou.
- **Massa**: palma, tampa, dedos, polegar e prato pesam 104 g, se impressos maciços em PA-CF, contra 127 g do bloco. A estimativa passou de 120 para 105 g por mão, e o robô, de 16,80 para 16,77 kg. O ombro segurando 300 g com o braço esticado passou de 3,1 para 3,0 N·m.
- **Material**: a conta usa os valores do PA-CF. As mãos saem da lista do PETG-CF e passam a ser de PA-CF, como o resto da estrutura.
- **Prévia**: a mão mudou de desenho, e é só nela que a prévia difere da anterior. O polegar agora desce ao lado dos dedos, do lado da coxa.
- **O que não foi feito**: os furos dos parafusos (do braço dos dedos no disco do servo, do servo na palma e da tampa) e a trava do pino; a posição dos furos do STS3215 precisa ser conferida com o servo na mão, e a conta supõe quatro M3 num círculo de 14 mm. O caminho do cabo do servo, de dentro da palma até o antebraço: o pescoço da mão ainda é maciço no modelo. A força de lado no eixo de saída do servo, que leva parte do aperto e que o fabricante não informa. Uma tira de borracha nos dedos e no polegar, para não depender do atrito do plástico. No modelo os dedos ainda não são uma junta que se mexe: os testes giraram a peça à parte. E a mão só foi conferida na geometria e na conta; pegar um objeto de verdade fica para a peça impressa.

### O que mudou da versão 0.23

Os furos e os rebaixos dos parafusos das quatro juntas do braço foram desenhados no modelo. Até aqui nenhuma peça do robô tinha furo de parafuso; a conta já supunha os parafusos, mas ninguém tinha conferido se a chave chega neles. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

![Peças do braço esquerdo, cada uma vista do lado em que as cabeças dos parafusos entram](imagens/furos-braco.png)

- **Parafusos da carcaça**: em cada junta o corpo do atuador é preso pela face com seis M3 x 8, no círculo de 50 mm. Eles atravessam a chapa de 8 mm, e a cabeça fica com a arruela de 7 mm num rebaixo de 7,6 mm, do lado de fora. Sobram 4 mm de plástico sob a cabeça e 3,5 mm de rosca no atuador, dos 5 mm que o furo dele tem. Estão na estrutura do peito (ombro da frente), no disco do suporte do ombro, no piso do braço e na chapa do garfo do cotovelo.
- **Parafusos do flange**: a peça que o atuador move é presa com seis M3 no círculo de 27 mm e três pinos de 3 mm. A cabeça assenta onde o cubo acaba, e dali para fora o furo é um rebaixo de 7,6 mm. Dá M3 x 12 no ombro da frente, no giro e no cotovelo, e M3 x 16 no ombro de lado, sempre com 3,5 mm de rosca no flange.
- **Ordem de montagem**: saiu de um raio-x ao longo de cada um dos 48 parafusos de um braço, que mostra que peças ficam na frente da chave. Em todas as juntas a peça movida cobre as cabeças dos parafusos da carcaça: prende-se primeiro o atuador e depois a peça no flange dele. No ombro da frente os parafusos do flange ficam virados para o corpo do atuador de lado, e no giro, para o do cotovelo; nos dois casos eles entram antes desse atuador. Os do ombro de lado e os do cotovelo ficam acessíveis por fora, tirando a casca do braço ou a tampa do cotovelo.
- **Paredes**: as cinco peças continuam inteiras e válidas, e nenhum furo sai da peça nem deixa menos de 1 mm de parede em volta. Foi conferido furo a furo no modelo.
- **Conta**: três linhas mudaram e tudo continua passando. O cubo de 36 mm, descontados os seis rebaixos, fica com 7,9x (era 11,5x). O teto do garfo com a cunha, que três rebaixos atravessam, perde até 18% da seção; a conta desconta 20%, e ele fica com 6,1x na flexão e 5,2x na torção (eram 7,6x e 6,5x). A linha nova, da arruela furando os 4 mm de plástico sob a cabeça, dá 4,7x. As seções mais apertadas do braço (a coluna, com 1,3x, e a chapa de fora do antebraço, com 1,2x) ficam fora dos furos e não mudaram.
- **Massa**: suporte do ombro, braço e garfo somam 302 g por braço (eram 319 g), e o antebraço com a tampa, 152 g (eram 155 g), maciços em PA-CF. As estimativas e a massa do robô não mudaram.
- **Testes**: o modelo gera sem interferência. O teste de poses da carenagem foi rodado com os furos e deu o mesmo de antes, 56 de 58 poses livres. Os outros testes de pose não foram repetidos, porque furo só tira material.
- **Prévia**: igual à anterior. Ela é montada sem os furos: sem o parafuso dentro, um furo passante aparecia como um ponto claro na faixa escura do ombro.
- **O que não foi feito**: os parafusos e os pinos em si não estão no modelo, só os furos. Não há inserto de rosca: toda rosca é no atuador. O ajuste dos pinos de 3 mm no plástico se acerta na impressão. Continuam sem furo o servo do punho, o prato, as tampas e a mão, que dependem das medidas do STS3215, e todas as peças das pernas, da pelve e do tronco, fora os dois discos dos ombros. A ordem de montagem saiu do modelo e ainda não foi ensaiada com peças.

### O que mudou da versão 0.24

Os furos e os rebaixos dos parafusos das seis juntas de cada perna foram desenhados no modelo, com os dos dois atuadores laterais do quadril na pelve. Somados aos dos braços, da versão 0.24, todos os 20 atuadores RobStride do robô têm agora os furos da carcaça e do flange. A conta está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

![Peças da perna esquerda e a estrutura da pelve, cada uma vista do lado em que as cabeças dos parafusos entram](imagens/furos-pernas.png)

| Junta | Corpo do atuador preso em | Parafusos da carcaça | Peça no flange | Parafusos do flange |
|---|---|---|---|---|
| Quadril, de lado | chapa de trás da pelve, 10 mm | 8 × M3 x 12 | elo do quadril | 6 × M4 x 20 |
| Quadril, da frente | disco do elo do quadril, 13 mm | 8 × M3 x 16 | suporte do giro | 6 × M4 x 25 |
| Giro da coxa | prateleira do suporte do giro, 14 mm | 6 × M3 x 12 | coxa | 6 × M3 x 25, com arruela larga |
| Joelho | disco da canela, 13 mm | 8 × M3 x 16 | coxa | 6 × M4 x 25 |
| Tornozelo, de lado | antepara, 8 mm | 4 × M3 x 8, sem arruela | manivela | 6 × M3 x 8, sem arruela |
| Tornozelo, da frente | berço, 10 mm | 6 × M3 x 10 | suporte do pé | 6 × M3 x 20 |

São 76 parafusos por perna, mais três pinos em cada flange (de 4 mm no RobStride 06 e de 3 mm no 00).

- **Parafusos da carcaça**: como no braço, a cabeça e a arruela de 7 mm ficam escondidas num rebaixo de 7,6 mm, porque a peça que o atuador move passa a 1 mm da chapa. O rebaixo tem 3,5 mm de fundo nas chapas dos RobStride 06 e de 4 a 6 mm nas dos 00, que têm o furo mais raso e pedem parafuso mais curto.
- **Parafusos do flange**: aqui a solução é outra. No braço a cabeça assenta onde o cubo acaba; na perna três juntas usam M4 com arruela de 9 mm, e seis rebaixos de 9,6 mm não deixariam cubo de 36 mm. O parafuso atravessa o cubo inteiro e a cabeça fica num rebaixo na face de fora da peça, sempre dentro da área do cubo, de modo que as seções da chapa fora dele não perdem nada.
- **Rosca**: 5 a 6 mm nos M3 da carcaça do RobStride 06, que tem 8,5 mm de furo; 3,5 a 4 mm no 00, que tem 5 mm; 4,7 mm nos M4 de flange, em 6 mm de furo; 3,5 a 4 mm nos M3 de flange.
- **O que a conta mostrou**: desenhar o parafuso obrigou a conferir o plástico sob cada cabeça, e uma linha não passava. Os seis M3 do flange do giro da coxa são os parafusos de atuador mais puxados do robô (228 MPa no caso extremo); com a arruela comum o plástico ficava com 39 MPa no caso extremo, acima dos 35 admitidos. Com arruela larga, de 9 mm, ficam 21 MPa (1,7x). Entraram também o flange do joelho, que não tinha linha (tração de 4,0x e plástico sob a arruela de 1,8x), e o plástico sob a arruela nos outros dois flanges M4 (1,5x e 2,3x).
- **Linhas que apertaram**: a pressão dos parafusos nos furos passou a contar só o plástico que fica sob a cabeça, e não a chapa inteira. A manivela foi de 2,5x para 1,5x e a antepara, de 2,7x para 1,3x. O disco da canela no joelho foi de 1,5x para 1,4x e a chapa de trás da pelve, de 2,1x para 1,9x. Tudo passa; a folga mais baixa continua a do plástico sob os parafusos do disco do elo do quadril (1,1x), que já estava na lista do que falta.
- **Correção da versão 0.24**: as duas linhas do disco do ombro, no peito, ainda supunham um rebaixo de 2,2 mm, e o desenhado tem 4. Refeitas com a seção real, a flexão fica em 2,4x e a pressão nos furos, em 4,2x (o texto anterior dava 1,9x e 6,0x).
- **Paredes**: as nove peças continuam inteiras e válidas. Em volta de cada furo fica pelo menos 1 mm de parede, com duas ressalvas. No atuador lateral do tornozelo os parafusos vão sem arruela, com rebaixo de 6,5 mm, porque o da arruela deixava 0,6 mm de parede na antepara e 0,7 mm na manivela. Na pelve, 5 dos 8 rebaixos de cada lado passam 0,3 mm da borda do anel da chapa de trás e ficam abertos de lado; a arruela ainda apoia inteira.
- **Ordem de montagem**: saiu do raio-x ao longo de cada parafuso. Vale a mesma regra do braço: prende-se primeiro o atuador na chapa dele e depois a peça no flange, que cobre parte das cabeças (duas das oito no quadril e no joelho, todas no giro e no tornozelo da frente). Os parafusos do flange do giro entram por baixo, por dentro da coxa, e o atuador do joelho fica a 25 mm deles: a coxa tem de ser presa no giro antes de receber o joelho. Os outros flanges ficam acessíveis por fora ou por trás, tirando a casca.
- **Massa**: quadril e coxa somam 533 g por perna (eram 561 g), canela e tornozelo, 229 g (eram 235 g), e o pé, 188 g (eram 190 g), maciços em PA-CF. As estimativas e a massa do robô não mudaram.
- **Testes**: o modelo gera sem interferência e as poses da perna deram o mesmo de antes. O teste de poses da carenagem também, 56 de 58 livres. A prévia ficou idêntica à anterior, ponto a ponto, porque é montada sem os furos.
- **O que não foi feito**: os parafusos e os pinos em si não estão no modelo. A profundidade dos furos do RobStride 00 não está no manual, e as roscas acima supõem 5 mm: medir na peça antes de comprar os parafusos. A conta não cobre a flexão dos cubos, que agora têm os furos passantes. Continuam sem desenho os parafusos entre peças impressas (antepara na canela, suporte do pé na chapa do pé, peito na cintura, tampas), que pedem porca ou inserto, e tudo o que depende das medidas do STS3215 (punho, mão, cabeça). A ordem de montagem saiu do modelo e não foi ensaiada com peças.

### O que mudou da versão 0.25

O caminho dos cabos do braço foi desenhado, do peito até o antebraço, e conferido no modelo ao longo do curso das quatro juntas. Para o cabo atravessar a frente do ombro, cada ombro ganhou um colar escuro de 13 mm entre o peito e o braço, e o robô ficou 26 mm mais largo. O relatório está em [`cad/saida/cabos.md`](../cad/saida/cabos.md) e sai de `cad/cabos.py`.

![Cabos do braço esquerdo, em laranja: do lado do tronco, de trás, o colar do ombro sem o peito, e o giro do braço visto de baixo](imagens/cabos-braco.png)

- **Fios**: em vez de um cabo com capa, o braço leva fios soltos de silicone: 4 de 20 AWG para energia e CAN e 3 de 26 AWG para os servos do punho e da mão. Lado a lado eles medem 11,1 mm e passam em frestas onde um cabo redondo de 6,5 mm não passa; em duas camadas, 7,2 × 3,1 mm. Os diâmetros (1,8 e 1,3 mm) são estimativa. Como o RobStride 00 parece ter um conector só, cada atuador recebe uma derivação.
- **Frente do ombro (240° de curso)**: o colar tem 66 mm de diâmetro e fica entre o disco do peito e o suporte do ombro. Dentro dele a fita de fios faz uma espiral, como a mola de um relógio: 382 mm, que dão 2,9 voltas apertadas no cubo e 2,1 voltas abertas contra a parede. Entre uma ponta e a outra sobram 54° além do curso da junta. A fita entra por um rasgo no disco do ombro, vinda de dentro do peito, e sai por um rasgo na aba do colar.
- **Lado do ombro (2° a 110°)**: os fios vão em duas camadas, deitados sobre a luva do atuador, e passam para o braço por cima do atuador de giro. Esticado, o trecho solto mede de 42 a 68 mm; cortado com 71 mm, sobra uma barriga de 29 mm em repouso. Redondo, o feixe batia na borda da casca do braço quando ele abre.
- **Giro do braço (±90°)**: os fios descem lado a lado entre o atuador de giro e a casca, do lado do tronco, passam por um rasgo no piso e cruzam a junta a 4 mm do eixo, por baixo do cubo do garfo. Ali eles só torcem: o trecho mede 38 a 39 mm em todo o curso, e é cortado com 41 mm. Para dar esse caminho, o teto do garfo passou a existir só do eixo para o lado de fora.
- **Cotovelo (0° a 120°)**: a cunha do garfo ganhou uma canaleta de 7,5 × 8 mm, rente ao corpo do atuador, com a boca alargada para os fios não dobrarem numa quina. A derivação do atuador do cotovelo sai por uma abertura de lado. Os três fios dos servos seguem por trás do cotovelo e fazem um laço por baixo do atuador até um furo no alto do antebraço: 75 mm com o braço esticado e 133 mm com ele dobrado, cortados com 138 mm.
- **Plugue do cotovelo**: passou a apontar para cima e 36° para trás. Reto para cima, como era, ele ficava no caminho dos fios do giro.
- **Largura**: a distância entre os ombros foi de 248 para 274 mm. Com as cascas o robô mede 346 mm nos ombros (eram 320) e 396 mm nos cotovelos, com os braços em repouso (eram 370). A imagem de referência, ampliada para 90 cm, tem cerca de 310 mm nos ombros: a prévia ficou 36 mm mais larga que ela, e antes eram 10 mm.
- **Braço e pelve**: com os ombros mais afastados, o braço pendurado reto não encosta mais na pelve: fica a 10 mm dela, e a 26 mm em repouso (eram 13 mm). O limite de baixo do ombro lateral continua em 2°.
- **Conta**: tudo continua passando. O braço mais longe do peito puxa um pouco mais o disco do ombro, que no caso extremo fica com 2,3x (era 2,4x). O teto do garfo ganhou duas linhas, na seção que a canaleta enfraquece: 4,4x na flexão e 3,5x na torção, no caso extremo. As seções mais apertadas do braço, a coluna e a chapa de fora do antebraço, não mudaram.
- **Massa**: suporte do ombro, braço e garfo somam 297 g por braço (eram 302 g), maciços em PA-CF. A massa do robô não mudou.
- **Testes**: o modelo gera sem interferência, e os 14 plugues continuam com espaço. Nenhum trecho de cabo cruza peça, atuador nem a reserva de um plugue: com as juntas em zero, com cada trecho preso girado junto com a peça dele em quatro pontos do curso, e com os três trechos soltos esticados em sete pontos do curso. Nenhum entra na parede das cascas do braço. No teste de poses da carenagem, 57 de 58 ficam livres (eram 56): o braço pendurado reto passou. O teste da cabeça deu o mesmo de antes.
- **Prévia**: o colar aparece como um anel escuro entre o peito e o braço. O resto não mudou de forma.
- **Simulação**: na seção 8.2, o treino na nuvem passou do MuJoCo Playground para o mjlab. O motivo está em [05-simulador-e-treino.md](05-simulador-e-treino.md).
- **O que não foi feito**: nada disso foi montado. Fio de verdade tem rigidez, e só o braço impresso mostra se ele se acomoda como no desenho. Três pontos ficaram apertados. Na descida ao lado do atuador de giro a fresta tem de 2,2 a 2,8 mm para fios de 1,3 e 1,8 mm; se não der, a saída é descer pelo canto de trás, abrindo mão de um dos seis parafusos da carcaça. No giro do braço os fios torcem 90° para cada lado num trecho de 39 mm. E a reserva de 12 mm do plugue do cotovelo cabe na cotoveleira sem sobra nenhuma. As presilhas que seguram o cabo em cada peça não foram desenhadas, e o modelo não desenha a barriga que os trechos soltos fazem no meio do curso. A bitola de 20 AWG precisa ser conferida com a corrente dos três atuadores do braço. Continuam sem caminho o cabo do servo da mão, que atravessa o punho, e os cabos do tronco e das pernas.

### O que mudou da versão 0.26

O caminho dos cabos da perna foi desenhado, do alto da cintura até o último atuador do tornozelo, e conferido no modelo ao longo do curso das seis juntas. Por fora o robô não mudou: as passagens são furos, rasgos e canaletas em peças que já existiam. O relatório está em [`cad/saida/cabos-perna.md`](../cad/saida/cabos-perna.md) e sai de `cad/cabos_perna.py`.

![Cabos da perna esquerda, em laranja: do lado de dentro, de trás, a pelve vista de trás sem o elo do quadril, o quadril sem a pelve, e o joelho e a canela sem os atuadores](imagens/cabos-perna.png)

- **Conector do RobStride 06**: até aqui o modelo não reservava espaço para o plugue dos seis atuadores grandes. O modelo 3D oficial mostra a tomada na parede da tampa de trás, com o plugue entrando de lado, como no 00, na direção de uma nervura de 15,6 mm que corre ao longo do corpo. A direção pode ser escolhida de 45° em 45° ao prender o atuador. Ficou assim: no lateral do quadril, para cima e para dentro, no rasgo que a pelve já tinha; no da frente do quadril, para trás; no joelho, para baixo. O teste de espaço passou a cobrir os 20 plugues.
- **Fios**: como no braço, fios soltos de silicone em vez de cabo com capa: 2 de 18 AWG para a energia e 2 de 26 AWG para o CAN. Lado a lado medem 7,2 × 2,3 mm; em duas camadas, 4,6 × 3,6 mm; juntos e redondos, cerca de 5 mm. Os diâmetros (2,3 e 1,3 mm) são estimativa. Cada atuador tem uma tomada só, e ao lado de cada plugue o cabo tem uma derivação. Do peito ao último atuador são 1,57 m por perna.
- **Cintura e pelve**: o cabo desce pelo canal da tampa de trás da cintura e, na boca do duto da pelve, divide em dois. Um ramo segue pelo duto até a frente do bloco e volta pelo rasgo do conector até o plugue do atuador lateral. O outro desce deitado numa canaleta de 9 × 3,5 mm, aberta na face de trás da pelve, até a espiral da junta.
- **Lado do quadril (50° de curso)**, **frente do quadril (130°)** e **joelho (120°)**: nas três a fita faz uma espiral em volta do cubo de 36 mm da peça movida, dentro do furo central da chapa em que o atuador é preso, como no colar do ombro. No lado do quadril ela tem 192 mm e 25° de sobra em cada ponta do curso; na frente do quadril, 301 mm e 47°; no joelho, 272 mm e 47°. Para caber a espiral, o furo central dos discos do elo do quadril e da canela foi de 52,4 para 62 mm. A fita sai de cada disco por um rasgo de 3,2 mm a 45° para trás e para baixo, entre dois parafusos, passa por um entalhe na borda e segue deitada no corpo do atuador até o plugue.
- **Do cubo para a peça seguinte**: a fita sai de cada cubo por uma canaleta de 9 × 3,5 mm: na face da frente da chapa de trás do elo, para baixo; na face de dentro do suporte do giro, para trás; e na face de dentro da chapa da coxa, para cima.
- **Giro da coxa (±30°)**: os fios descem soltos por trás do atuador de giro, dentro da casca da coxa, a 36 mm do eixo. Esticado, o trecho mede de 57 a 61 mm e é cortado com 64 mm.
- **Canela**: o atuador lateral do tornozelo enche a canela. Pela frente dele sobram 2,2 mm até a parede e, do lado de dentro da perna, 2,5 mm: fio de 2,3 mm não passa com folga em nenhum dos dois. A saída foi um rebaixo de 1 mm na face de dentro da parede, com 12 mm de largura e 25 mm de altura, por onde os quatro fios descem lado a lado. Embaixo do atuador eles atravessam o piso por um furo de 8 × 7 mm, ao lado da haste do tornozelo. Tentei antes um sulco na borda da antepara, que ficava colado num dos parafusos do atuador, e descartei.
- **Lado do tornozelo (±20°)**: os fios cruzam a junta deitados, quase paralelos ao pino e a 17 mm dele, e torcem em vez de dobrar: o trecho solto mede de 34 a 37 mm e é cortado com 39 mm. Do lado da canela ele passa mais alto, porque o atuador da frente do tornozelo sobe 4,4 mm daquele lado quando o pé inclina 20° para dentro.
- **Frente do tornozelo**: é o último atuador, e a junta dele não é cruzada. O sapato deixa 3,5 mm livres em volta do atuador, e os fios descem lado a lado, deitados no corpo dele, até o plugue, que fica dentro do sapato.
- **Conta**: tudo continua passando. No caso extremo, a chapa de fora da coxa, com a canaleta, foi de 1,3x para 1,2x, e a chapa de trás do elo do quadril, de 1,5x para 1,4x na flexão e de 1,7x para 1,5x na torção. A chapa de lado do elo, que trabalha na torção com 1,3x, não foi cortada: o rasgo do disco foi posto a 45° para não passar por ela. Não entraram na conta a canaleta do suporte do giro, o rasgo e a canaleta da chapa de trás da pelve e o rebaixo da canela.
- **Massa**: quadril e coxa somam 515 g por perna (eram 533 g) e canela e tornozelo, 214 g (eram 229 g), maciços em PA-CF. As estimativas e a massa do robô não mudaram.
- **Testes**: o modelo gera sem interferência e os 20 plugues têm espaço, em pé e nas 18 poses das pernas. Nenhum trecho de cabo da perna cruza peça, atuador, luva branca, sapato nem a reserva de um plugue: com as juntas em zero, com cada trecho preso girado junto com a peça dele em quatro pontos do curso de cada junta, e com os dois trechos soltos esticados em sete pontos do curso. Nenhum entra na parede das cascas da coxa e da canela. O teste de poses da carenagem deu o mesmo de antes, 57 de 58.
- **O que fica à vista**: o plugue do joelho, embaixo da tampa do atuador, do lado de dentro do joelho, onde nenhuma casca cobre; os fios entre a gola da canela e o sapato, do lado de dentro do tornozelo; e a fita deitada no corpo dos atuadores do quadril e do joelho, atrás e embaixo, onde a luva branca é aberta.
- **O que não foi feito**: nada disso foi montado. As espirais supõem 2,6 mm de uma volta para a seguinte, e só a fita de verdade mostra se ela enrola assim. Com o furo de 62 mm, os discos do elo e da canela deixaram de centrar no ressalto de 52 mm do atuador: quem posiciona são os 8 parafusos. Atrás do atuador da frente do quadril a fita passa num vão de 3 mm entre as orelhas dele e a chapa de trás. O rebaixo da canela é só um parâmetro, porque a casca da canela ainda é um volume fechado no modelo. As presilhas, as emendas das derivações e o caminho dentro do peito, do alto do canal até uma placa de distribuição que ainda não existe, não foram desenhados. A almofada do quadril e a casca da pelve são volumes fechados e ficaram fora da conferência. A bitola de 18 AWG tem de ser conferida com a corrente dos seis atuadores da perna.

### O que mudou da versão 0.27

O caminho dos cabos dentro do tronco foi desenhado: da bateria e do alto do canal da cintura até o barramento de energia, e dele até a emenda de cada braço, dentro do peito. Por fora o robô não mudou. O relatório está em [`cad/saida/cabos-tronco.md`](../cad/saida/cabos-tronco.md) e sai de `cad/cabos_tronco.py`.

![Cabos do tronco, em laranja: de trás sem a casca das costas, de trás sem o mini PC, de frente sem a tampa do peito e de frente sem as reservas da eletrônica, que aparecem em azul-claro](imagens/cabos-tronco.png)

- **O que estava errado**: o canal da tampa de trás da cintura acabava fechado, 2 mm abaixo do mini PC, e entre o mini PC e a bateria só há 2 mm. Os cabos das pernas não tinham por onde subir para o peito.
- **Barramento de energia**: fica embaixo do mini PC, dentro da casca das costas, numa reserva de 21 × 64 × 8 mm. É onde o canal chega: a bateria e as duas pernas ligam nele com poucos centímetros de fio, e os fios grossos da bateria não entram no peito.
- **Janelas**: uma de 32 × 11 mm no alto da tampa de trás da cintura, por onde os cabos das pernas saem do canal para trás, e uma de 12 × 24 mm de cada lado da chapa das costas, a 2 mm da borda do mini PC, por onde os cabos entram no peito. As três ficam cobertas pela casca das costas.
- **Do barramento ao peito**: de cada lado sobe um feixe de cerca de 4,5 mm, com 2 fios 20 AWG para a energia do braço e 2 de 26 AWG para o CAN da perna, e 197 mm de comprimento. Ele sobe ao lado do mini PC, passa a janela, segue pelo corredor de 8 mm atrás do atuador do ombro, por cima da reserva do plugue dele, e vem para a frente pelo vão de 11 mm entre o servo do pescoço e a ponta de dentro do atuador.
- **Emenda do braço**: fica atrás da tampa da frente do peito, na ponta de dentro do atuador do ombro. A fita do braço chega nela deitada no corpo do atuador, 42 mm depois do colar, com 0,7 mm de folga até o corpo. O rabicho do atuador da frente do ombro, de 69 mm, vem pelo mesmo vão do feixe.
- **Adaptadores e conversor**: ganharam duas reservas de espaço atrás da tampa da frente do peito, uma de 17 × 38 × 47 mm no centro e outra de 22 × 112 × 45 mm de um ombro ao outro, 141 cm³ ao todo. São espaço guardado, e não placas desenhadas: só o adaptador dos servos (42 × 33 mm) e a placa de separação XT30(2+2) (30 × 20 × 9 mm) têm medida publicada. O conversor e os adaptadores CAN não têm, e por isso não dá para dizer ainda se tudo cabe.
- **Conta**: a chapa das costas, na seção da janela, fica com folga de 17,5x no uso normal e 5,9x no caso extremo (a chapa cheia tem mais de 20x e 7,3x). A janela da tampa de trás não entrou na conta.
- **Testes**: o modelo gera sem interferência e os 20 plugues têm espaço. Nenhum trecho de cabo do tronco cruza a estrutura, os atuadores, a bateria, o mini PC nem as reservas. Os trechos que ficam nas costas cabem dentro da casca com 2 mm supostos de parede, e as reservas do peito, com 3 mm. As conferências dos cabos da perna e do braço foram refeitas com as janelas e continuam sem cruzamento, e as poses das cascas deram os mesmos números.
- **O que apareceu e não foi resolvido**: o desenho pede nove ligações USB no mini PC, que não tem nove portas: falta um concentrador USB, ou adaptadores CAN de mais de um canal. O fusível, a chave com pré-carga e o botão de emergência não cabem nos 8 mm embaixo do mini PC e ficaram sem lugar. Os cabos da cabeça, do canal atrás do pescoço até o mini PC, continuam sem caminho.
- **O que não foi feito**: nada disso foi montado. As bitolas e os diâmetros dos feixes são estimativa. O desenho supõe que os cabos saem da bateria pela face de trás, no alto, e não sabe de que lado ficam as portas do mini PC: as duas coisas dependem das peças compradas. Os cabos USB, o de 12 V e os fios do conversor não foram desenhados, nem a fixação das placas e as presilhas.

### O que mudou da versão 0.28

O caminho dos cabos da cabeça foi desenhado, do prato da cabeça até em cima do mini PC, o fusível ganhou lugar e a parada de emergência passou a ser uma chave de laço nas costas. Por fora o robô muda em dois pontos. A casca do peito ganhou uma abertura atrás do pescoço, e por ela passa um trecho de cabo que fica à vista de quem olha por trás. E nas costas, do lado direito, fica a chave de laço, amarela, que sai 35 mm para trás da casca: a profundidade do robô passa de 208 para 243 mm. O relatório está em [`cad/saida/cabos-cabeca.md`](../cad/saida/cabos-cabeca.md) e sai de `cad/cabos_cabeca.py`.

![Cabos da cabeça, em laranja: de trás com tudo reto, de trás com o pescoço virado 70°, de lado sem a estrutura do peito e de lado com a cabeça olhando 30° para baixo](imagens/cabos-cabeca.png)

- **Fios**: 13 fios finos de silicone, de 26 AWG: 4 da câmera, 4 do microfone, 2 do alto-falante e 3 do servo de inclinação. Juntos dão cerca de 5,5 mm. São fios soltos, e não cabos USB prontos, porque um cabo USB comum é duro demais para torcer junto com o pescoço. O amplificador do alto-falante fica no peito.
- **O que estava errado**: a passagem do prato da cabeça ficava longe do eixo de inclinação, e o trecho de cabo até o túnel do pescoço mudava de cerca de 25 para 50 mm quando a cabeça inclinava.
- **Guia dentro da cabeça**: o prato ganhou uma lingueta curva de 10 mm de largura e 3 mm de espessura, com o centro no eixo de inclinação e 42,6 mm de raio por dentro. Os cabos descem deitados nela, e da ponta dela até a boca do túnel o caminho passa a variar de 22 a 28 mm. O servo de inclinação passa por dentro da guia, a 1,5 mm do cabo. A passagem do prato foi alargada até a guia.
- **Atrás do pescoço**: os cabos saem do túnel da bola e vão soltos até uma presilha em cima do servo de giro, dentro do peito. O caminho tem 23 mm com o pescoço reto e 40 mm com ele virado 70°, enrolado na coluna. O trecho é cortado com 43 mm; com o pescoço reto sobram 20 mm, que formam um laço atrás do pescoço.
- **Abertura na casca do peito**: de 15 × 24 mm, encostada no furo do pescoço, para o trecho solto entrar no peito. É a mudança que aparece por fora.
- **Dentro do peito**: dali os fios seguem deitados em duas camadas, com 9,1 × 2,6 mm, por cima do servo de giro. Passam para as costas por um rasgo novo de 10,5 × 12 mm na parede de cima do peito, atrás do bolso do servo, por cima da chapa das costas, e acabam em cima do mini PC, no meio. Ficam 1,1 mm acima do servo e 1,7 mm acima do mini PC.
- **Fusível**: fica de pé na baia do lado esquerdo do mini PC, dentro da casca das costas, numa reserva de 20 × 16 × 48 mm. O positivo da bateria vai do barramento até ele e volta, com 26 mm de fio em cada sentido. O fusível tem de ser para a tensão da bateria, 42 V cheia: o de lâmina comum é para 32 V e o de lâmina de 80 V só vai até 30 A. Dos que achei, servem o MAXI de 58 V e o MIDI de 70 V, de 40 A. Não achei a medida deles: a reserva foi feita pela do MIDI de 32 V, 41 × 12 × 8 mm.
- **Chave de laço**: é a parada de emergência e a ligação com pré-carga, numa peça só. Uma tomada de painel XT90 fica presa por fora da casca das costas, do lado direito, num ressalto plano de 22 × 45 mm, e nela encaixa uma chave XT90-S com um laço de fio. O positivo dos motores vai do barramento à tomada e volta, com 82 mm de fio em cada sentido: puxar a chave abre o circuito dos motores, e o computador continua ligado. Ao encaixar a chave de volta, o resistor de dentro do XT90-S faz a pré-carga. O corpo da tomada ocupa, do flange para dentro, uma reserva de 20 × 10,5 × 21 mm na baia do lado direito do mini PC; cada baia tem cerca de 21 × 17 × 60 mm livres, medidos no modelo com 2 mm de parede na casca.
- **Por que não o botão vermelho**: um botão de emergência de 16 mm de furo, dos que achei, é para 24 V: ele só pode comandar uma chave eletrônica, não cortar os 42 V da bateria. A chave eletrônica de skate elétrico que achei com medida tem 42 × 33 × 27 mm e não cabe nas baias nem nas reservas do peito, e não é um corte garantido, porque o transistor pode falhar ligado.
- **O que a chave de laço não garante**: as medidas da tomada são estimativa. Só achei 42 × 25,3 × 19 mm para a tomada de painel, numa loja, sem dizer qual medida é qual, e não achei a folha de dados do fabricante. As lojas dão de 40 a 45 A contínuos para o XT90-S, e uma dá 90 A; os picos do robô são de 25 A. O conector não é feito para abrir com carga: puxar a chave com os motores puxando corrente faz faísca nos contatos e os gasta. O barramento passa a ter três barras, o negativo, o positivo que vem do fusível e alimenta o conversor, e o positivo dos motores, depois da chave; a reserva dele não foi redesenhada.
- **Testes**: o modelo gera sem interferência e os 20 plugues têm espaço. Os três trechos presos dos cabos da cabeça e os dois soltos não cruzam nenhuma peça, com o pescoço virado 70° para cada lado e a cabeça inclinada 30° para cima e para baixo; a casca da cabeça e o visor entram ocos, com 2 mm de parede. O trecho de dentro do peito cabe por baixo das cascas com 2 mm supostos de parede. As 105 poses do teste de movimento da cabeça continuam livres. A conferência dos cabos do tronco foi refeita com o fusível e a chave de laço e continua sem cruzamento: os fios da chave cabem dentro da casca das costas com 2 mm supostos de parede, e a reserva da tomada não cruza nada. Com a chave nas costas, as poses das cascas e as do movimento da cabeça deram os mesmos números. A conferência dos cabos da cabeça não foi refeita depois da chave, que fica longe do pescoço. As conferências dos cabos do braço e da perna não foram refeitas: no tronco só saiu material, da parede de cima do peito e da casca atrás do pescoço.
- **Conta**: os números não mudaram, porque a guia, a passagem maior do prato e o rasgo da parede de cima do peito não entram na conta de resistência.
- **O que não foi feito**: nada disso foi montado. O caminho dos trechos soltos é uma linha quebrada, e a conta é de comprimento, não de rigidez: só o pescoço montado mostra para onde o laço vai e se ele volta sozinho. A câmera a 480 Mbps em fio solto, sem blindagem, precisa de teste na bancada; a saída, se não funcionar, é um cabo USB fino e blindado. Faltam as duas pontas do caminho, do prato aos aparelhos da cabeça e de cima do mini PC até as portas dele, e as três presilhas. Os diâmetros são estimativa.

### O que mudou da versão 0.29

Os parafusos dos seis servos pequenos foram desenhados: os dois dos punhos, os dois das mãos e os dois do pescoço. Para isso o servo do modelo foi refeito com as medidas do modelo 3D que a Waveshare publica do ST3215, que é o mesmo servo, conferidas com o desenho da folha de dados da Feetech. Por fora o robô muda num ponto: a mão fica 1,2 mm mais comprida.

![Furos dos parafusos dos servos na mão, no punho, no pescoço e no peito](imagens/furos-servos.png)

- **O servo estava errado no modelo**: o eixo de saída fica a 10,1 mm da ponta do corpo, e o modelo punha a 11,3 mm; o disco tem 19,2 mm, e não 20; e a face do disco fica 2,1 mm acima da tampa, e não 4. Com a correção, o eixo dos dedos desceu 1,2 mm dentro da palma, o servo do punho ficou 1,9 mm mais baixo e 1,2 mm mais para trás dentro do antebraço, o servo de giro do pescoço ficou 1,2 mm mais para trás no peito e o prato da cabeça subiu 1,1 mm, com a câmera e o alto-falante. A guia dos cabos da cabeça passou de 42,6 para 43,8 mm de raio.
- **O que o servo tem para parafusar**: o disco de saída tem quatro furos com rosca M3 num círculo de 14 mm, como a conta supunha, e um parafuso M3 no centro. A rosca tem só os 2,5 mm da espessura do disco. A carcaça tem quatro furos para parafuso autoatarraxante de 2 mm na tampa de cima e quatro na de baixo. Atrás, no mesmo eixo, o servo tem um segundo disco igual, que gira solto. Os dois conectores ficam na tampa de baixo, e o plugue entra ao longo do eixo.
- **Disco de trás no lugar do pino**: na mão e na cabeça, o lado oposto ao disco de saída girava num pino (de 4 mm na mão, M4 na cabeça). Agora ele é aparafusado no disco de trás do próprio servo. Saem o pino dos dedos, a trava dele e a bucha do pino da cabeça, que estavam por desenhar.
- **Mão**: o servo dos dedos é preso na parede da frente da palma por quatro parafusos de 2 × 6 mm, de fora para dentro; os dois de baixo ficam sob o braço dos dedos. Cada braço dos dedos é preso no disco dele por quatro M3 de cabeça abaulada: M3 × 6 no da frente e M3 × 8 no de trás. As cabeças ficam embutidas, mas aparecem dos dois lados da mão.
- **Punho**: a mão é presa por quatro M3 × 16 de cabeça abaulada, que sobem de dentro da palma, atravessam o teto, o pescoço da mão e o prato e pegam a rosca do disco do servo do punho. Entram antes do servo dos dedos. O servo do punho é preso na prateleira por dois parafusos de 2 × 6 mm; a chave entra por dois furos de 5 mm no piso do punho. A travessa por cima dele ganhou uma janela de 6,4 × 22 mm para os plugues.
- **Pescoço**: o servo de giro é preso na prateleira do peito por quatro parafusos de 2 × 6 mm, por baixo, e a prateleira ganhou uma janela para os plugues. A coluna do pescoço é presa no disco dele por três M3 × 6, apertados por cima, pelo fundo do bolso do servo de inclinação; falta o da frente, que abriria na garganta. O servo de inclinação é preso num garfo novo: do lado do disco de saída a bola continua 3,2 mm além do servo, e dela sobem dois dentes de 11,5 × 2,9 mm, até 32,5 mm acima do eixo, com quatro parafusos de 2 × 6 mm na tampa de cima do servo.
- **Cabeça**: a chapa da esquerda é presa no disco de saída por três M3 × 6 e a da direita, no disco de trás, por três M3 × 8, todos de cabeça abaulada. Em cada uma falta o parafuso de baixo, que ficaria com a cabeça para fora da casca.
- **Um erro que apareceu no caminho**: a primeira fixação do servo de inclinação era uma parede atrás dele, na tampa de baixo. Só depois de medir o modelo do fabricante vi que ela tampava os conectores. Por isso a fixação foi para o outro lado, na tampa de cima.
- **Testes**: o modelo gera sem interferência. O teste de interferência do `cad/gerar.py` não cobre os servos pequenos; conferi à parte, nos sólidos, os seis servos contra as peças em volta, os dedos em cinco posições do curso e a cabeça em cinco inclinações e quatro giros: nada se cruza, e a menor folga entre peças que giram é de 0,5 mm, nos ressaltos que passam pelas janelas dos discos. As 105 poses do teste de movimento da cabeça continuam livres, e os cabos da cabeça, do braço e do tronco continuam sem cruzamento. As poses do robô com a carenagem não mudaram.
- **Conta**: 11 linhas novas, dos parafusos, e nenhuma abaixo de 1,5x. A mais baixa é a dos dois parafusos de 2 mm do servo do punho, 1,5x, na hipótese de o torque passar só por eles e não pelos colares que seguram o corpo. O dente do garfo do pescoço fica com 2,0x na mesma hipótese. A parede da calha atrás do servo do punho afinou de 2,1 para 1,0 mm no alto do servo, porque ele foi para trás; a linha dela continua com folga (14,8x), mas a parede ficou fina para imprimir.
- **O que não foi feito e o que não sei**: não tenho o servo na mão. O modelo do fabricante não dá a profundidade dos furos da carcaça, o material do disco, a folga do disco de trás nem o tamanho do plugue. Os conectores do servo dos dedos ficam virados para a parede de trás da palma, a 0,3 mm dela: o plugue não entra sem uma janela ali, e o caminho desse cabo pelo punho continua por desenhar. Os do servo de inclinação ficam entre o servo e a chapa da direita da cabeça, num vão de 6 mm; se o plugue com os fios dobrados não couber, a chapa tem de desviar pela frente. Não desenhei os parafusos das duas tampas, a do antebraço e a da palma, que ficam para a fixação das cascas. O simulador e a maquete não foram gerados de novo com o servo corrigido.

### O que mudou da versão 0.30

O plugue do servo dos dedos ganhou lugar dentro da palma, e o cabo dele foi desenhado da palma até o servo do punho, atravessando o punho. O plugue do servo de inclinação da cabeça foi conferido contra a chapa que passa na frente dele. Por fora o robô não muda: os cortes novos ficam dentro da palma e por baixo do piso do antebraço.

![Plugue e cabo do servo dos dedos na palma e no punho, e plugue do servo de inclinação na cabeça](imagens/cabo-punho.png)

- **O conector, medido no modelo do fabricante**: os dois conectores do servo são um bloco só, de 5 × 20 mm e 6 mm de altura, soldado na placa. A face dele fica 7 mm para dentro do ressalto da tampa de baixo. O plugue é o de 3 vias com passo de 2,5 mm que a Feetech chama de 5264-3P. Não achei a medida da carcaça do plugue em fonte que eu pudesse conferir; de memória, do desenho do Molex 5264, ela tem perto de 10 mm de largura, 5 de espessura e 8 de altura, e com isso o plugue fica mais ou menos rente à tampa. O modelo reserva 2,6 mm além do ressalto para o plugue e a curva dos fios. É estimativa minha.
- **A reserva virou peça**: os seis servos pequenos passam a ter no modelo a reserva do plugue, como os 20 atuadores já tinham: nos dois conectores dos servos do punho e do giro do pescoço, que têm um cabo chegando e outro saindo, e em um só dos servos dos dedos e de inclinação, que são os últimos da linha. Ela entra no teste de interferência do `cad/gerar.py` e nos testes de poses da cabeça e da carenagem.
- **Palma**: o servo dos dedos entra pelas costas da mão já com o plugue ligado, no conector do lado da coxa. A parede de trás da palma ganhou um rebaixo de 2,5 mm de fundura e 8,7 mm de altura, aberto para as costas, por onde o plugue desliza junto com o servo; a tampa da palma ganhou uma orelha que fecha a ponta dele. Do rebaixo os fios sobem por um canal raso, de 1,2 × 5,3 mm, ao lado do ressalto da tampa do servo, e atravessam o teto por uma passagem de 10,4 × 5 mm, encostada na parede do lado da coxa. A passagem tem o tamanho do plugue, que passa por ela uma vez, na montagem. Por fora do rebaixo sobra 1,2 mm de parede nos 3 mm de baixo e no canto das costas; no resto, de 1,9 a 5,6 mm.
- **Pescoço da mão e prato**: o cabo sobe por um rasgo de 3,6 mm de largura no pescoço da mão, na diagonal de trás do lado do tronco, entre dois parafusos do punho, e fica todo dentro do diâmetro do pescoço, que gira no furo do piso. O prato do punho ganhou um rasgo igual, com a boca alargada, e o cabo sai por ele de lado, na altura do prato.
- **Travessia do punho (90° para cada lado)**: da boca do rasgo o cabo vai solto até uma presilha no pé do vão entre o servo do punho e a tampa do antebraço. Quando a mão gira, ele enrola na borda do prato, com os três fios um em cima do outro: esticado, o trecho mede 5 mm com a mão no meio e 27 mm com ela a 90° para qualquer lado. Cortado com 30 mm, sobram 25 mm com a mão no meio, que fazem um laço para cima, nesse vão. A prateleira do servo recuou 1 mm, para 2,5 mm atrás do prato, para o cabo enrolado passar.
- **Do punho ao servo**: da presilha o cabo sobe 59 mm pelo vão ao lado do servo, passa por cima da travessa e entra no conector do lado do tronco. O cabo que vem do braço desce 31 mm do furo do teto do antebraço e entra no outro conector.
- **Montagem, como pensei**: com a palma vazia, o plugue desce pela passagem do teto e o cabo deita no rasgo do pescoço; o outro plugue sobe pelo furo do piso do punho antes do pescoço da mão; o prato entra por cima, com o rasgo no cabo; entram os quatro M3 × 16; por último o plugue é ligado no servo dos dedos fora da palma, e o servo entra puxando a sobra do cabo para dentro do antebraço. Não ensaiei com peças.
- **Cabeça**: o plugue do servo de inclinação entra no conector de trás. Com a reserva de 2,6 mm, sobram 3,4 mm até a chapa da direita da cabeça, que passa na frente dele quando a cabeça inclina: com o plugue do tamanho estimado, a chapa não precisa desviar. Os fios saem do plugue para trás, rentes à tampa, dão a volta pelo canto de trás do servo, por cima da bola do pescoço, e entram na boca do túnel com os outros: 25 mm, presos ao pescoço.
- **Testes**: o modelo gera sem interferência, com espaço para os 20 plugues dos atuadores e para os dos 6 servos. O cabo novo não cruza peça nenhuma com a mão no meio; o trecho solto, esticado, não cruza nada com a mão girada de 30 em 30° entre −90° e +90°, e o trecho preso na mão, girado junto com ela, não cruza o antebraço. No modelo o punho não é uma junta que se mexe: a mão foi girada à parte para esse teste. Os fios do servo de inclinação não cruzam nada com o pescoço virado 70° e a cabeça inclinada 30°. As 105 poses do teste de movimento da cabeça e as poses do robô com a carenagem deram o mesmo de antes, agora com as reservas dos plugues dentro do teste.
- **Conta**: a passagem do plugue e o rasgo tiram um canto do teto da palma, e a linha dele caiu de 2,0x para 1,5x no caso extremo, a mão forçada de lado; descontei o rasgo inteiro, embora ele corte só 4 dos 6 mm. O prato do punho, com o rasgo, fica com 3,3x na flexão (eram 4,1x) e 11,1x no apoio (eram 14,6x). O pescoço da mão continua com mais de 20x.
- **O que não foi feito e o que não sei**: não tenho o servo nem o cabo na mão. O tamanho do plugue é de memória, e dele dependem a fundura do rebaixo, a passagem do teto e os 3,4 mm da cabeça. O modelo não desenha o laço de 25 mm que sobra no punho com a mão no meio, e fio de verdade tem rigidez: só o punho impresso mostra se ele sobe para o vão ao lado do servo, como pensei, ou se embola em volta do prato. O ponto mais apertado é entre a borda do prato e a aba do piso, do lado do tronco: 2,0 mm para fios de 1,3 mm. Os três fios vão soltos nesse trecho, sem capa, e esfregam na borda do prato a cada giro: a ver o desgaste. A parede de 1,2 mm por fora do rebaixo é fina para imprimir. As presilhas não foram desenhadas, nem os parafusos das tampas da palma e do antebraço. O trecho da presilha do peito até o servo de giro do pescoço continua por desenhar. O simulador e a maquete não foram gerados de novo.

## 2. Requisitos

Definidos na conversa de planejamento:

- Andar sobre duas pernas, pegar objetos, conversar e enxergar, e ter modelo de simulação para treino por IA.
- Atuadores comprados prontos; estrutura e carenagem impressas em 3D.
- Conserto por impressão: se uma peça quebrar, deve dar para imprimir outra.
- Punho com encaixe trocável, começando com uma garra em forma de mão: quatro dedos que fecham juntos e polegar fixo (na versão 0.9 era uma garra de 2 dedos).
- Bateria embarcada, com entrada para fonte na bancada.
- Conversa e visão processadas na nuvem por Wi-Fi; equilíbrio e caminhada dentro do robô.
- Eletrônica com placas prontas e o mínimo de solda (quem monta programa, mas tem pouca prática de eletrônica).
- Software do robô em C# com .NET 11.
- Compras no Brasil quando existir; o resto importado.
- Filamentos disponíveis: PLA, PETG e PETG-CF, ABS e ASA, nylon com fibra (PA-CF, PPA-CF).
- Projeto de hobby, sem prazo.

## 3. Dimensões

| Medida | Valor (mm) |
|---|---|
| Altura total | 900 |
| Eixo do tornozelo acima do chão | 60 |
| Canela (tornozelo ao joelho) | 195 |
| Coxa (joelho ao quadril) | 200 |
| Eixo do quadril acima do chão | 455 |
| Eixo do ombro acima do chão | 715 |
| Braço (ombro ao cotovelo) | 150 |
| Antebraço (cotovelo ao punho) | 150 |
| Mão (punho à ponta dos dedos) | 103 |
| Distância entre os eixos das pernas | 100 |
| Distância entre os ombros | 274 |
| Pé (comprimento × largura) | 160 × 85, com o centro 6,5 mm para fora da linha da perna |

### 3.1 Conferência no modelo 3D

![Esqueleto de layout, frente e lado](imagens/esqueleto-frente-lado.png)

O modelo é um esqueleto de layout: os 26 atuadores e servos na posição e na orientação finais, ligados por chapas simplificadas. Da cabeça, a casca ainda é só um volume, e a carenagem ainda não existe. Ele não mostra a aparência final. O relatório completo fica em [`cad/saida/relatorio.md`](../cad/saida/relatorio.md).

| Medida | Valor |
|---|---|
| Altura | 900 mm |
| Largura, braços em repouso (6° abertos) | 395 mm |
| Largura da pelve | 192 mm |
| Vão entre os pés | 28 mm |
| Profundidade | 201 mm, de 91 mm atrás do eixo do tornozelo (mini PC) a 110 mm na frente |
| Interferência entre atuadores, bateria e computador | Nenhuma, na pose em pé |
| Colisão com as pernas dobradas | Nenhuma, em 18 poses nos limites de movimento; o giro para dentro com os pés lado a lado para em 29° |
| Centro de massa, em pé | 491 mm de altura; 5 mm atrás do eixo do tornozelo |
| Braços em repouso | Nenhuma colisão com o tronco, a pelve e as pernas |
| Espaço para os plugues dos 20 atuadores | Livre, em pé e nas 18 poses das pernas |
| Espaço para os plugues dos 6 servos | Livre, em pé; a reserva é de 2,6 mm além da tampa (estimativa) |

#### Quadril

![Quadril visto por trás, com a pelve transparente](imagens/quadril.png)

A ordem das juntas, da pelve para a perna, é lado, frente e giro:

1. O atuador que abre a perna fica deitado dentro da pelve, com a saída para trás.
2. O atuador que leva a perna para a frente fica no eixo do quadril, do lado de fora da perna.
3. O atuador de giro fica dentro da coxa, logo abaixo, com o eixo ao longo dela.

Na versão 0.3 a ordem era giro, lado e frente, e o atuador lateral sobrava 113 mm para trás. Agora o ponto mais recuado do robô é a parte de trás do tronco, a 62 mm.

O que essa ordem custa:

- **Coxa na horizontal**: com a coxa levantada a 90°, o eixo de giro fica alinhado com o eixo que abre a perna, e os dois motores passam a fazer o mesmo movimento. Nessa posição (sentado ou agachado fundo) o robô não consegue virar o pé para os lados. Andando, a coxa vai a cerca de 30° e o giro perde uns 13% do efeito.
- **Atuador no caminho da carga**: o atuador de giro fica no alto da coxa, entre o quadril e o joelho, e o esforço da perna passa pelo rolamento de saída dele (seção 5.4). Com o RobStride 00 de 57 mm ele cabe na largura que os atuadores do quadril e do joelho já pedem. O ponto mais apertado entre as duas pernas é o vão de 34 mm entre os atuadores da frente do quadril.
- **Perna um pouco mais pesada para balançar**: o atuador de giro agora vai junto com a coxa. A folga de torque do quadril é de 2,7x (seção 6.2).

A alternativa sem o limite da coxa na horizontal é a ordem frente, lado e giro. Ela põe dois atuadores lado a lado na pelve e afasta as pernas de 100 para mais de 200 mm, por isso ficou de fora.

#### Pernas dobradas

![Passo largo e agachamento](imagens/pernas-dobradas.png)

O modelo dobra as juntas das duas pernas e procura peças ocupando o mesmo espaço. São 18 poses nos limites da tabela da seção 4, sozinhos e combinados, mais uma varredura de cada junta de 5 em 5° ([`cad/varrer_juntas.py`](../cad/varrer_juntas.py)). Com a outra perna fora do caminho, nenhuma junta sozinha colide dentro dos limites; a primeira colisão aparece de 5° a 15° depois deles. As exceções são os encontros de uma perna com a outra, descritos abaixo.

O que o teste não cobre, ou mostrou como limite:

- **Uma perna contra a outra**: as pernas ficam a 100 mm uma da outra e os pés a 28 mm, então os encontros são mais fáceis que na versão 0.8. Com a outra perna parada em pé, uma perna só fecha 2° antes de encostar nela. Os 20° da tabela valem quando as duas vão para o mesmo lado, como ao pôr o peso todo numa perna. Com os dois pés no chão lado a lado, o pé gira 29° para dentro antes de a ponta encostar no outro pé (24° com os sapatos); os 30° da tabela valem com a perna aberta 10° ou com o pé no ar. Com a perna na vertical, a borda de dentro do pé sobe 12° antes de os sapatos se encostarem; os 20° da tabela valem com a perna aberta. Com a coxa a 50°, o joelho a 120° e o giro de 30° para fora, o pé bate no joelho da outra perna. Na varredura, 3 de 108 combinações de quadril e joelho e 2 de 90 de joelho e tornozelo colidem, todas com um pé cruzando para o lado da outra perna. O software tem de evitar esses encontros.
- **Braços**: ficam fora do teste das pernas. Em repouso, eles estão no caminho da perna aberta e do joelho levantado.
- **Cabos e carenagem**: ficam fora desse teste. Os cabos do braço e os da perna têm conferência própria (`cad/cabos.py` e `cad/cabos_perna.py`), e as cascas, a da seção 9.1.

#### O que mais o layout mostrou

- **Braços e pelve**: a pelve (192 mm) é mais estreita que a distância entre os ombros (274 mm). Até a versão 0.25, com os ombros a 248 mm, o cotovelo do braço pendurado reto entrava na casca da pelve, e por isso o limite de baixo do ombro lateral é 2°. Com o colar do ombro, o braço pendurado reto fica a 10 mm da pelve, e o polegar a 5 mm da casca da coxa; a 2°, a 16 mm da pelve. O limite continua em 2°. O modelo usa como repouso 6° de abertura e o cotovelo dobrado 12°, como na imagem de referência; ali a menor folga do braço para a pelve é de 26 mm, e as mãos ficam a 377 mm uma da outra, por fora.
- **Pescoço**: o servo de giro fica dentro do peito, no vão de 56 mm entre os dois atuadores da frente dos ombros, e o de inclinação fica no alto do pescoço, dentro de uma bola de 54 mm centrada no eixo dele. A cabeça tem por baixo um furo redondo que gira em volta dessa bola. Parada, ela fica a 19 mm do peito; olhando 30° para baixo, a 7,7 mm. O movimento todo (±70° de giro, ±30° de inclinação) é livre, com os braços em repouso ou levantados ([`cad/saida/cabeca-poses.md`](../cad/saida/cabeca-poses.md)).
- **Mão**: é uma pinça com forma de mão. O servo fica de pé dentro da palma, com o eixo na linha dos nós dos dedos. Os quatro dedos são uma peça só, presa no disco de saída do servo de um lado e no disco de trás dele do outro, e fecham contra o polegar, que é fixo e desce quase paralelo a eles. Abre 43 mm. No punho, a mão tem um pescoço que atravessa o piso do antebraço e é preso por cima num prato, e um batente por baixo; é o piso que segura a mão de lado, e o servo do punho só gira.
- **Pelve**: os dois atuadores laterais do quadril ficam a 16 mm um do outro. Uma peça só segura os dois: chapa de trás de 10 mm, bloco com um furo para cada atuador e espinha de 10 mm entre eles (seção 9).
- **Centro de massa**: cai 4 mm atrás do eixo do tornozelo, o que mantém o motor do tornozelo frio com o robô parado. A margem até a borda do calcanhar é de 46 mm, e até a ponta do pé, de 114 mm.
- **Tornozelo**: o pé inclina para o lado em volta de um pino a 103 mm do chão, um parafuso M8 que passa pelas duas orelhas do berço e pelo olhal da canela. O atuador da frente fica logo abaixo, com o eixo a 60 mm; entre ele e o olhal do pino sobram 3,5 mm. O atuador lateral fica deitado na panturrilha, com o eixo a 166 mm, e move o pé por uma manivela e uma biela. Como o pino fica acima do chão, a sola anda para o lado quando o pé inclina: com a perna na vertical, a borda de dentro do pé sobe 12° antes de os sapatos se encostarem (20° com a perna aberta o mesmo ângulo). Sozinha, a junta lateral fica livre de -25° a +25°; a 30° a manivela encosta na antepara da canela.
- **Plugues**: o conector do RobStride 00 fica na lateral do atuador, perto do fundo, e o do RobStride 06, na parede da tampa de trás; nos dois o plugue sai de lado. O modelo reserva 12 mm para o plugue e a curva do cabo, que é uma estimativa minha. Onde cada um aponta: no lateral do quadril, para cima e para dentro, num rasgo da pelve; no da frente do quadril, para trás; no joelho, para baixo; no giro do quadril, para trás, dentro da coxa; no tornozelo lateral, para cima, dentro da canela; no tornozelo da frente, para baixo, dentro do sapato; no ombro lateral, para baixo; no giro do braço, para trás, por uma janela na chapa do braço; no cotovelo, para cima e 36° para trás, dentro da gola do braço.
- **Bateria e mini PC**: a bateria fica de comprido na cintura (71 mm de largura, 106 mm da frente para trás). O mini PC fica nas costas do peito, de pé, 2 mm atrás da bateria e 6 mm atrás dos plugues dos atuadores dos ombros; o limite continua sendo 90 × 90 × 40 mm.

## 4. Juntas

| Junta | Qtd | Atuador | Faixa de movimento |
|---|---|---|---|
| Quadril, lado | 2 | RobStride 06 | 20° para dentro, 30° para fora |
| Quadril, frente | 2 | RobStride 06 | 100° para a frente, 30° para trás |
| Quadril, giro (atuador dentro da coxa) | 2 | RobStride 00 | ±30° |
| Joelho | 2 | RobStride 06 | 0 a 120° |
| Tornozelo, lado (atuador na panturrilha, com biela) | 2 | RobStride 00 | ±20°; pino a 103 mm do chão, 43 mm acima do eixo da frente. Com a perna na vertical, 12° com a borda de dentro para cima |
| Tornozelo, frente (atuador no berço do tornozelo) | 2 | RobStride 00 | 45° para cima, 35° para baixo |
| Ombro, frente | 2 | RobStride 00 | 180° para a frente, 60° para trás |
| Ombro, lado | 2 | RobStride 00 | 2 a 110°; repouso a 6° |
| Braço, giro | 2 | RobStride 00 | ±90°; girado, o braço precisa estar pelo menos 6° aberto |
| Cotovelo | 2 | RobStride 00 | 0 a 120° |
| Punho, giro | 2 | servo | ±90° |
| Mão | 2 | servo | 58°: os quatro dedos abrem 40° para trás e fecham 18° até encostar no polegar fixo; abertura de 43 mm |
| Pescoço, giro | 1 | servo | ±70° |
| Pescoço, inclinação | 1 | servo | ±30° |

As juntas do quadril estão na ordem em que são montadas, da pelve para a perna. Não há junta na cintura nesta versão.

## 5. Atuadores

### 5.1 Dados do fabricante

| | RobStride 06 (6 unidades) | RobStride 00 (14 unidades) |
|---|---|---|
| Onde | Quadril (lado e frente) e joelho | Giro do quadril, tornozelo (frente e lado), ombro (frente e lado), giro do braço e cotovelo |
| Torque de pico | 36 N·m | 14 N·m |
| Torque nominal, girando a 100 rpm | 11 N·m | 5 N·m |
| Torque contínuo com o eixo parado | O trecho que li do manual não diz | 3,6 N·m |
| Redutor | Planetário 9:1 | Planetário 10:1 |
| Velocidade sem carga, a 48 V | 480 rpm | 315 rpm |
| Corrente de fase, nominal e de pico | 14,3 A e 57 A | 4,7 A e 15,5 A |
| Massa | 621 g | 310 g |
| Tamanho (diâmetro × comprimento) | 88 × 50,5 mm | 57 × 51 mm, mais 1 mm de flange |
| Fixação da carcaça | 8 furos M3 de 8,5 mm, em círculo de 82 mm | 6 furos M3 em círculo de 50 mm (profundidade não cotada) e 2 furos de pino de 3 mm; atrás, 4 furos M3 de 4 mm em círculo de 38 mm |
| Flange de saída | 6 furos M4 de 6 mm em círculo de 24 mm, mais 3 furos de pino de 4 mm | 6 furos M3 de 5 mm em círculo de 27 mm, mais 3 furos de pino de 3 mm |
| Tensão | 15 a 60 V, nominal 48 V | 24 a 60 V, nominal 48 V |
| Encoders | Dois, magnéticos, absolutos de 14 bits | Dois, magnéticos, absolutos de 14 bits |
| Comunicação | CAN, 1 Mbps, quadros de 29 bits | O mesmo |
| Protocolo de fábrica | Próprio do fabricante; CANopen e MIT por configuração | O mesmo |
| Conector | XT30(2+2): energia e CAN no mesmo conector, na parede da tampa de trás; o plugue entra de lado | XT30(2+2) embutido na lateral, de 4 a 9 mm do fundo; o plugue entra de lado |
| Preço | US$ 210 | US$ 125 |

Os dados vêm dos manuais do fabricante (versão 260713 dos dois) e, para a posição do conector dos dois, dos modelos 3D oficiais.

Em 36 V a velocidade sem carga cai para cerca de três quartos: 360 rpm (38 rad/s) no 06 e 235 rpm (25 rad/s) no 00. Os dois ficam acima dos 10 rad/s que a caminhada pede.

O torque nominal dos dois manuais foi medido com o atuador preso a um dissipador de alumínio: 130 × 160 mm no 06 e 90 × 85 mm no 00. No robô eles ficam presos em plástico, que conduz mal o calor, então o torque contínuo real deve ser menor. A bancada mede isso.

Com o eixo parado o RobStride 00 aguenta menos, porque a corrente fica sempre nas mesmas bobinas. O manual dá o tempo que ele segura cada torque antes de a proteção de temperatura desligar:

| Torque parado (N·m) | 14 | 12 | 10 | 8 | 7 | 6 | 5 | 3,6 |
|---|---|---|---|---|---|---|---|---|
| Tempo | 1,5 s | 2 s | 5 s | 16 s | 43 s | 74 s | 110 s | sem limite |

Girando a 100 rpm os tempos são maiores: 3 s a 14 N·m, 20 s a 10 N·m, 285 s a 6 N·m e sem limite a 5 N·m.

Os manuais não cotam o ângulo do primeiro furo M3 nem a posição dos pinos no flange; esses valores foram medidos no desenho. O do 00 também não dá a profundidade dos furos M3 da carcaça. Por isso a bancada inclui um gabarito fino de cada furação, para conferir no atuador real antes de imprimir peça grande, e o parafuso da carcaça do 00 foi escolhido para pegar só 3,5 mm de rosca.

O RobStride 02 (17 N·m de pico, 78,5 mm, 380 g) era o atuador médio até a versão 0.6 e saiu do projeto; a seção 5.4 explica.

### 5.2 Por que não o modelo de 60 N·m

O RobStride 03 (60 N·m de pico, US$ 225 a 269) é mais forte, mas pesa 880 g e mede 106 mm. Em seis juntas seriam 1,6 kg a mais e pernas visivelmente mais grossas num robô de 90 cm. O RobStride 06 já cobre todas as posturas calculadas, inclusive agachar numa perna só. Se o teste mostrar falta de torque no joelho, a troca só nessa junta é possível com outro suporte impresso.

### 5.3 Por que não o redutor impresso

O projeto aberto mais parecido, o Berkeley Humanoid Lite (80 cm, 16 kg), usa redutores cicloidais impressos. Ele anda com o torque das pernas limitado a 6 N·m, a folga dos redutores cresce com o uso, e os mantenedores estudam atuadores comprados para a versão seguinte. Como motor, driver e rolamentos do redutor impresso custam quase o mesmo que um atuador pronto, a troca elimina o maior risco do projeto sem aumentar o custo.

### 5.4 Por que o RobStride 00 em todas as juntas pequenas

A prévia da carenagem (seção 9.1) mostrou que os braços eram a parte mais distante da imagem de referência: 94 mm de largura, por causa do RobStride 02 de 78,5 mm dentro deles. Os braços pedem pouco torque (3,0 N·m contínuos no ombro e 1,1 N·m no cotovelo, seção 6.2), então cabe um modelo menor.

| | RobStride 02 (antes) | RobStride 00 (escolhido) | RobStride 05 |
|---|---|---|---|
| Diâmetro | 78,5 mm | 57 mm | 46 mm |
| Massa | 380 g | 310 g | 191 g |
| Torque nominal e de pico | 6 e 17 N·m | 5 e 14 N·m | 1,6 a 1,8 e 5,5 N·m |
| Preço | US$ 145 | US$ 125 | US$ 110 a 155 |

O RobStride 05 não serve no ombro (1,6 N·m contínuos girando e 1,2 parado, para 3,0 exigidos). No giro do braço e no cotovelo ele caberia: mede 46 mm de diâmetro por 44 de comprimento (o RobStride 00 mede 57 por 51), e afinaria o braço de 64 para cerca de 53 mm, que é uma estimativa, porque não foi modelado. Mas o manual dá só 1,2 N·m contínuos com o eixo parado, e segurar 300 g com o antebraço na horizontal pede 1,1 (folga de 1,1x; com o RobStride 00 é 3,2x). Fiquei com o RobStride 00 nas quatro juntas pela folga e por ser uma peça só para comprar, desenhar e ter de reserva.

O que essa troca custa:

- **Menos folga no ombro**: segurar 300 g com o braço esticado na horizontal pede 3,0 N·m, e o RobStride 00 aguenta 3,6 N·m parado (1,2x). Com o RobStride 02 a folga era maior, mas não tenho o número parado dele.
- **Plugue de lado**: o cabo sai pela lateral do atuador, e cada um dos oito atuadores dos braços precisa de 12 mm livres num ponto da volta (seção 3.1).

Nos tornozelos o motivo é o mesmo. Com o RobStride 02 deitado sobre o pé, o sapato precisava de 105 mm de altura, e a junta do tornozelo (78,5 mm) era mais larga que a canela (72 mm). Com o RobStride 00 o sapato caiu para 77 mm e a junta para 57 mm. Na versão 0.15 o atuador deitado saiu do pé e foi para a panturrilha, e o sapato ficou com 41 mm.

O que essa troca custa nos tornozelos:

- **Ponta do pé**: pôr o peso todo na ponta de um pé pede 16,9 N·m, e o RobStride 00 dá 14 de pico (0,8x). Com o RobStride 02 isso já estava no limite (1,0x). O centro de apoio alcança até 90 mm à frente do tornozelo, num pé que vai até 110 mm.
- **Menos reserva para se equilibrar pelo tornozelo**: cerca de 18% a menos de torque para corrigir um empurrão sem dar um passo. Em pé e andando a folga continua em 2,1x ou mais.
- **Eixos desencontrados**: desde a versão 0.15 o eixo lateral fica 43 mm acima do eixo da frente. Entra na cinemática, limita a inclinação do pé para dentro com os pés juntos e põe a força de lado do chão no atuador lateral (seções 3.1 e 6.2).

O RobStride 05 não serve aqui: o tornozelo lateral pede de 7,6 a 10,0 N·m de pico e ele dá 5,5.

O giro do quadril foi o último a trocar. Com o RobStride 02 dentro dela, a coxa tinha 103 mm de largura em cima; com o RobStride 00 ela fica com 82 mm do quadril ao joelho, e o RobStride 02 deixa de existir no robô. O torque em torno desse eixo é limitado pelo atrito do pé no chão: com o peso todo num pé e atrito de 0,8, o pé escorrega girando com 6,9 N·m, e o RobStride 00 dá 14 de pico (2,0x; o RobStride 02 dava 2,5x).

O que essa troca custa no giro do quadril:

- **Esforço de lado no rolamento de saída**: o atuador de giro fica no meio do caminho entre o quadril e o joelho. O que a perna transmite ao quadril passa pelo flange dele como flexão: 15 N·m no passo normal e 47 N·m no caso extremo da conta de resistência, mais 329 N ao longo do eixo. Isso já valia para o RobStride 02, mas o 00 é menor, e o manual dele não informa a carga que o rolamento admite. Se o fabricante der um valor baixo, ou se a bancada mostrar folga, a coxa ganha um rolamento de apoio em volta do atuador, o que devolve parte da largura.

### 5.5 Servos seriais (6 unidades)

Feetech STS3215 de 12 V: 30 kg·cm (2,9 N·m) travado, 55 g, com leitura de posição. Ligados em série a um adaptador USB. O corpo tem 45,2 × 24,7 mm e 35 mm de altura, com o eixo a 10,1 mm de uma ponta. O disco de saída tem 19,2 mm, com quatro furos M3 num círculo de 14 mm; atrás, no mesmo eixo, há um segundo disco igual, que gira solto. A carcaça tem quatro furos para parafuso autoatarraxante de 2 mm em cada tampa, e os dois conectores ficam na tampa de baixo. A face dos conectores fica 7 mm para dentro do ressalto dessa tampa, e o plugue é o de 3 vias com passo de 2,5 mm (5264-3P). As medidas são do modelo 3D do fabricante; a profundidade dos furos e o tamanho do plugue não estão nele, e o modelo do robô reserva 2,6 mm além do ressalto para o plugue e a curva dos fios (estimativa). Parafusos dos seis servos: 20 autoatarraxantes de 2 × 6 mm e, de cabeça abaulada, 14 M3 × 6, 11 M3 × 8 e 8 M3 × 16.

### 5.6 Posição ao ligar

Segundo o manual, o atuador informa ao ligar a posição absoluta da saída dentro de uma volta (de 0 a 360°, ou de −180° a +180° por configuração). Como nenhuma junta do robô gira mais que uma volta, não é preciso procedimento de zeragem a cada partida; basta gravar o zero de cada junta uma vez, na montagem. Isso será confirmado na bancada. Se não se confirmar, o robô é ligado numa posição conhecida, num suporte com pinos de alinhamento impressos.

## 6. Massa e torque

### 6.1 Massa

| Conjunto | Massa (kg) |
|---|---|
| Uma perna (6 atuadores) | 4,06 |
| Um braço (4 atuadores, 2 servos) | 1,99 |
| Tronco, pelve, cabeça, bateria e eletrônica | 4,67 |
| **Robô completo** | **16,8** |

Os atuadores somam 8,4 kg, 50% do robô. A massa de cada perna inclui 115 g de ferragens do tornozelo (a biela com os dois terminais rotulares, o pino e as buchas) e 650 g para o quadril e a coxa, que eram 400 g antes do reforço da versão 0.16. A de cada braço inclui 370 g para o suporte do ombro, o braço e o garfo do cotovelo, com as cascas, que eram 150 g antes da versão 0.21.

### 6.2 Torque por junta

"Pico" compara o dobro do torque estático (para cobrir passo e impacto) com o pico do atuador. "Contínuo" compara uma postura mantida por minutos com o torque contínuo: o nominal no RobStride 06 e o valor com o eixo parado, 3,6 N·m, no RobStride 00.

| Junta | Atuador | Postura | Tipo | Exigido (N·m) | Disponível (N·m) | Folga |
|---|---|---|---|---|---|---|
| Joelho | 06 | em pé nas duas pernas, joelhos dobrados 30° | contínuo | 3,4 | 11 | 3,2x |
| Joelho | 06 | apoio em uma perna, joelho dobrado 30° | pico | 15,1 | 36 | 2,4x |
| Joelho | 06 | apoio em uma perna, joelho dobrado 45° | pico | 22,3 | 36 | 1,6x |
| Joelho | 06 | apoio em uma perna, joelho dobrado 60° | pico | 29,1 | 36 | 1,2x |
| Joelho | 06 | agachado nas duas pernas, joelhos a 90° | pico | 18,5 | 36 | 1,9x |
| Quadril, lado | 06 | apoio em uma perna, corpo ereto | pico | 13,1 | 36 | 2,8x |
| Quadril, frente | 06 | perna esticada na horizontal | pico | 13,3 | 36 | 2,7x |
| Quadril, frente | 06 | apoio em uma perna, tronco inclinado 30° | pico | 17,0 | 36 | 2,1x |
| Quadril, giro | 00 | girar o pé no chão com o peso todo nele (atrito de 0,8) | pico | 7,1 | 14 | 2,0x |
| Tornozelo, frente | 00 | em pé, peso 3 cm à frente do tornozelo | contínuo | 2,5 | 3,6 | 1,5x |
| Tornozelo, frente | 00 | andando (40% do limite do pé) | pico | 7,2 | 14 | 1,9x |
| Tornozelo, frente | 00 | peso todo na ponta de um pé | pico | 18,1 | 14 | 0,8x |
| Tornozelo, lado | 00 | peso todo na borda de fora de um pé | pico | 8,1 | 14 | 1,7x |
| Tornozelo, lado | 00 | o mesmo, com força de lado de 15% do peso | pico | 10,6 | 14 | 1,3x |
| Ombro | 00 | segurando 300 g com o braço na horizontal | contínuo | 3,0 | 3,6 | 1,2x |
| Ombro | 00 | levantando 300 g com o braço esticado | pico | 6,0 | 14 | 2,3x |
| Cotovelo | 00 | segurando 300 g com o antebraço na horizontal | contínuo | 1,1 | 3,6 | 3,3x |

### 6.3 Limites de uso que saem dessas contas

- **Caminhada e agachamento**: todas as posturas calculadas ficam dentro do pico, inclusive apoio numa perna com o joelho a 60°, que é a mais apertada (1,2x).
- **Ponta do pé**: o tornozelo não segura o peso todo na ponta de um pé só (0,8x). O robô não fica na ponta do pé numa perna; com as duas pernas, fica.
- **Biela do tornozelo**: com braço de 20 mm, ela leva 530 N no pior caso da tabela e 700 N com o atuador no pico. Os terminais rotulares M5 de catálogo aguentam de 5,2 a 8,2 kN parados, conforme o modelo. Todas as peças da perna foram conferidas em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).
- **Queda ou tranco de lado**: no caso extremo dessa conta todas as peças da perna passam. As folgas menores são 1,1x (plástico sob os parafusos do disco do elo do quadril), 1,2x (braço da manivela) e 1,3x (chapas de fora da coxa e do suporte do giro, chapa de lado do elo do quadril e suporte do pé); no passo normal a menor é 1,9x. O que a conta não cobre é o rolamento de saída dos atuadores (seção 13).
- **Carga na garra com o braço esticado**: segurar 300 g com o braço na horizontal usa 3,0 dos 3,6 N·m que o ombro aguenta parado, e esse número do manual é com dissipador de alumínio. Preso em plástico, o ombro pode não segurar essa pose por tempo indeterminado; a bancada dá o tempo real. Com o cotovelo dobrado a carga no ombro cai para menos da metade.
- **Em pé parado**: o centro de massa cai 5 mm atrás do tornozelo, e nessa posição o tornozelo faz perto de 0,4 N·m. Os 2,5 N·m da tabela são com o corpo inclinado 3 cm para a frente.

## 7. Eletrônica

### 7.1 Controle

| Item | Definição |
|---|---|
| Computador | Mini PC Intel N100 ou N150, 16 GB, Ubuntu, alimentado em 12 V, de até 90 × 90 × 40 mm |
| Motores | 4 adaptadores USB para CAN, um por membro: 6 atuadores por perna, 4 por braço |
| Servos | Adaptador USB Waveshare Bus Servo Adapter (A), 12 V |
| Central inercial | BNO085 na pelve, ligada por USB |
| Portas USB | Nove ligações: 4 adaptadores CAN, o dos servos, a central inercial, a câmera, o microfone e o alto-falante. Falta escolher um concentrador USB, ou adaptadores CAN de mais de um canal |
| Onde ficam | Adaptadores atrás da tampa da frente do peito, em espaço reservado ([`cad/saida/cabos-tronco.md`](../cad/saida/cabos-tronco.md)) |
| Cabeça | Câmera USB atrás do visor, microfone USB e alto-falante, com o amplificador no peito. Os fios descem por trás do pescoço até em cima do mini PC ([`cad/saida/cabos-cabeca.md`](../cad/saida/cabos-cabeca.md)) |
| Laço dos motores | 250 Hz |
| Política de caminhada | 50 Hz |

Com 6 atuadores num barramento de 1 Mbps a 250 Hz, a ocupação fica perto de 40%. É a mesma arquitetura do projeto de referência (quatro barramentos de 1 Mbps a 250 Hz).

### 7.2 Energia

| Item | Definição |
|---|---|
| Bateria | Lítio 10S (36 V nominais, 42 V cheia), cerca de 6 Ah, com proteção de 30 A |
| Consumo | 60 W parado, 180 W andando, picos de 900 W (estimativas; o projeto de referência gasta cerca de 180 W andando) |
| Corrente | 5 A andando, 25 A nos picos |
| Fusível | 40 A, para 58 V ou mais, na baia do lado esquerdo do mini PC, a 26 mm de fio do barramento |
| Ligação | Chave de laço XT90-S nas costas, do lado direito: o resistor de dentro do conector faz a pré-carga ao encaixar, para não ligar os 20 drivers com faísca |
| Parada de emergência | A mesma chave de laço: puxar corta só o barramento dos motores; o computador continua ligado. O conector não é feito para abrir com carga |
| Conversores | 36 V para 12 V (computador e servos) e para 5 V |
| Barramento | Embaixo do mini PC, dentro da casca das costas: nele chegam a bateria e as duas pernas e dele sai um feixe para cada braço ([`cad/saida/cabos-tronco.md`](../cad/saida/cabos-tronco.md)). O fusível e a tomada da chave de laço ficam nas baias ao lado do mini PC |
| Cabos | Tronco de 14 AWG com conectores XT60; ramais com XT30(2+2), que levam energia e CAN no mesmo cabo, de um atuador para o seguinte. Nos braços, fios soltos de silicone, 4 de 20 AWG e 3 de 26 AWG para os servos, com uma derivação por atuador ([`cad/saida/cabos.md`](../cad/saida/cabos.md)). Nas pernas, 2 de 18 AWG e 2 de 26 AWG, também com uma derivação por atuador ([`cad/saida/cabos-perna.md`](../cad/saida/cabos-perna.md)) |

Por que 36 V: é o formato comum de bateria de bicicleta elétrica no Brasil, a corrente cai a ponto de caber na proteção dessas baterias, e sobra margem até os 60 V máximos dos atuadores quando eles freiam e devolvem energia. Uma bateria 12S (44 V) dá mais velocidade nas juntas e fica como alternativa.

Cuidados:

- Ao frear, os motores devolvem energia e a tensão do barramento sobe. A bateria absorve; uma fonte de bancada comum não. Na bancada, testes com frenagem forte só com a bateria ligada.
- 42 V em corrente contínua está abaixo do limite considerado seguro ao toque, mas um curto na bateria solta centenas de amperes. O fusível fica o mais perto possível dela.

## 8. Software

| Camada | Onde roda | O que faz |
|---|---|---|
| Drivers | Dentro de cada atuador | Controle de corrente, posição e velocidade |
| Controle de juntas | Mini PC | Lê os 20 atuadores e a central inercial, envia comandos por CAN |
| Caminhada | Mini PC | Rede neural treinada em simulação, exportada em ONNX |
| Braços e garras | Mini PC | Cinemática e movimentos de pegar |
| Operação | Seu PC, pela rede | Aplicativo com painel, joystick e telemetria |
| Conversa e visão | Nuvem, por Wi-Fi | Fala para texto, modelo de linguagem com imagem, texto para fala |

### 8.1 Linguagem

| Parte | Linguagem |
|---|---|
| Tudo o que roda no robô e o aplicativo de operação | C# com .NET 11 |
| Treino da caminhada em simulação | Python, na nuvem; devolve a rede em ONNX |
| CAD | Python (build123d); gera STEP, STL e 3MF |

O .NET 11 saiu em 10 de novembro de 2026, com suporte até novembro de 2028, e o SDK 11.0.100 já está instalado no seu PC.

Peças do lado .NET:

- **CAN**: SocketCAN do Linux, chamado direto pelo driver, sem biblioteca de terceiros. Para a bancada há também uma ligação pelo adaptador serial da RobStride, que funciona em Windows.
- **Driver dos atuadores**: escrito no projeto, em [`robo`](../robo/README.md); a primeira versão existe e roda com atuadores simulados, ainda sem teste em hardware. Os atuadores falam um protocolo próprio sobre CAN e não achei biblioteca pronta em .NET; o driver é portado do manual oficial e das implementações abertas em Python e Rust. O manual descreve o protocolo de fábrica quadro a quadro (seção 4 do manual) e é ele que o driver implementa: quadros de 29 bits a 1 Mbps, com o modo de controle que recebe posição, velocidade, rigidez, amortecimento e torque num único comando.
- **Rede de caminhada**: ONNX Runtime para C#.
- **Laço de 250 Hz**: thread dedicada, sem alocação de memória dentro do laço, para o coletor de lixo não causar pausas.

### 8.2 Simulação e treino

- **Modelo**: gerado a partir do CAD, no formato do MuJoCo.
- **No seu PC (GTX 1070)**: ver o robô no simulador, ajustar o modelo, testar recompensas em pequena escala e rodar a política treinada. Tudo em CPU.
- **Na nuvem**: o treino de verdade, com milhares de robôs simulados em paralelo no mjlab, que usa o MuJoCo Warp (antes a escolha era o MuJoCo Playground; o motivo da troca e o detalhe do treino estão em [05-simulador-e-treino.md](05-simulador-e-treino.md)). Uma placa RTX 4090 alugada custa de US$ 0,34 a 0,89 por hora; cada treino leva de 1 a 2 horas, estimativa feita para o Playground e ainda não conferida no mjlab.
- **Por que não na GTX 1070**: o Isaac Sim exige placa RTX, e as versões atuais das bibliotecas de treino em GPU (CUDA 13) não suportam mais a série GTX 10. Existem versões antigas compatíveis, mas não encontrei relato de alguém treinando assim, então não conto com isso.

## 9. Estrutura, carenagem e materiais

| Parte | Material |
|---|---|
| Suportes dos atuadores: pelve (com a caixa da bateria, que é a cintura), peito, pescoço, estrutura da cabeça, garfos do tornozelo, suporte do ombro, braço, garfo do cotovelo, antebraço (com a tampa), prato do punho e mãos (palma com o polegar, tampa e dedos) | PA-CF (seco) |
| Elo do quadril, suporte do giro e coxa (chapa de fora, prateleira e disco numa peça só) | PA-CF (seco); a face de fora da coxa tem a forma da casca e é pintada de branco |
| Canela (casca, chapa do joelho e haste numa peça só), antepara, manivela, berço do tornozelo e suporte do pé | PA-CF (seco); a canela é pintada de branco |
| Tampas da frente e de trás da cintura | PETG-CF ou ASA preto |
| Carenagem | ASA ou PETG branco, lixado e pintado onde se quiser acabamento liso |
| Solas dos pés e protetores de impacto | TPU (a comprar; não estava na sua lista) |
| Testes de encaixe | PLA |
| Visor | Acrílico fumê de 2 mm, com a câmera atrás |

A forma externa segue o estilo da [imagem de referência](referencia/visual-alvo.png): cascas brancas lisas, juntas pretas e visor preto. As proporções não são as da imagem; a seção 9.1 mostra a diferença.

Insertos metálicos M3 a quente em todas as uniões desmontáveis.

**Canela.** Da panturrilha para baixo a casca é a estrutura: parede de 2,5 mm, impressa numa peça só com a chapa do joelho e a haste do tornozelo, com a frente da canela na mesa e a abertura de trás para cima. Assim o esforço ao longo da perna fica no plano das camadas. A antepara que segura o atuador lateral do tornozelo entra por trás, já com o atuador preso nela, e é aparafusada em volta; a tampa de trás fecha a panturrilha. A orientação de impressão de cada peça do tornozelo e a conta de cada uma estão em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

**Coxa e quadril.** A coxa são duas peças, uma acima e outra abaixo do atuador de giro. Cada uma tem a chapa de fora, a prateleira de 14 mm que segura o atuador de giro e o disco da junta, e é impressa de lado, com o perfil em L na mesa: a dobra do L e a flexão da chapa ficam no plano das camadas. A chapa de fora enche a casca até 1 mm da superfície, então a metade de fora da coxa é estrutura; a metade de dentro continua sendo uma casca fina, presa nela. O elo do quadril é impresso deitado sobre a chapa de lado, com o disco na mesa.

**Pelve.** Uma peça só segura os dois atuadores laterais do quadril: a chapa de trás de 10 mm, o bloco com um furo para cada atuador, a espinha de 10 mm entre eles e o piso da bateria. É impressa com a chapa de trás na mesa e os furos de pé, para a flexão da chapa ficar no plano das camadas e os furos saírem redondos. Do eixo dos atuadores para cima ela tem a forma da bacia branca e é pintada; por baixo, o anel preto em volta de cada atuador fica à mostra.

**Cintura.** É a caixa da bateria, que sai na mesma peça da pelve: o piso, duas paredes de lado e o teto, formando um tubo aberto na frente e atrás. A bateria entra pela frente, como uma gaveta. Por fora as paredes são a faixa preta da cintura, e ficam à mostra, sem pintura. A frente e as costas da faixa são duas tampas aparafusadas; a de trás tem por dentro o canal por onde os cabos das pernas sobem para o peito. O peito é preso nas duas paredes, por fora, com 4 parafusos M4 de cada lado.

**Peito.** Uma peça só, por dentro da casca branca, como uma banheira aberta na frente: a chapa das costas de 5 mm, onde o mini PC encosta por trás; um disco de 8 mm de cada lado, onde o atuador da frente do ombro é aparafusado pela face; um berço cheio por baixo de cada atuador, que desce por fora da parede da caixa da bateria; e a prateleira do servo de giro do pescoço. É impressa com a chapa das costas na mesa e a frente para cima. Os atuadores dos ombros entram pela frente e o servo do pescoço, por cima. A casca branca do peito é a tampa da frente, e a fixação dela na peça ainda não foi desenhada.

**Pescoço e cabeça.** Duas peças. O pescoço é uma coluna de 38 mm com uma bola de 54 mm em cima; gira com o servo de giro e leva o servo de inclinação dentro da bola. A estrutura da cabeça são duas chapas penduradas no eixo de inclinação, uma no disco de saída do servo e a outra no disco de trás dele, unidas por cima por um prato onde ficam a câmera, o alto-falante e a casca. As duas são impressas de cabeça para baixo. A casca da cabeça e o visor ainda são só a forma de fora.

**Braços.** Quatro peças por braço, todas em L, cada uma segurando um atuador só de um lado, pela face. Para aguentar o torque de pico dos atuadores em qualquer direção, elas enchem a casca por dentro até 1 mm da superfície. O suporte do ombro tem um disco atrás, uma luva em volta do atuador lateral e uma sela do lado do tronco; entre ele e o peito fica o colar de 13 mm, um anel com uma aba, onde o cabo se enrola em espiral. O braço tem uma coluna atrás, um piso onde o atuador de giro é preso e um encosto atrás desse atuador. O garfo do cotovelo tem um teto, que só existe do eixo do giro para fora, uma chapa de lado e uma cunha no canto, com a canaleta do cabo por baixo. O antebraço tem a chapa de fora que desce do cotovelo e, dela para baixo, uma calha oca aberta do lado do tronco, com uma tampa; o servo do punho entra de lado e fica dentro dela. O piso da calha é o mancal do punho: o pescoço da mão atravessa um furo nele e é preso num prato por cima, e a mão tem um batente por baixo. A mão é uma palma oca com o servo dentro, os quatro dedos numa peça só, que o servo gira direto, e o polegar fixo, impresso junto com a palma. Cada atuador entra na peça pela frente, já com o cabo ligado. O caminho dos cabos pelas quatro juntas está desenhado e conferido no modelo (seção 1, versão 0.26). As cascas brancas do braço são capas finas presas nessas peças, e a fixação ainda não foi desenhada.

### 9.1 Prévia da carenagem

![Referência ao lado da prévia](imagens/previa-comparacao.png)

À esquerda está a arte conceitual; à direita, as cascas modeladas por cima do esqueleto real (`cad/previa.py`). Com as cascas o robô mede 900 mm de altura, 346 mm de largura nos ombros, 396 mm nos cotovelos (braços em repouso, 6° abertos) e 243 mm de profundidade, contando os 35 mm da chave de laço nas costas; sem ela, 208 mm.

![Antes e depois](imagens/previa-antes-depois.png)

Na versão 0.9 as pernas passaram de 140 para 100 mm uma da outra e o braço em repouso, de 8° para 3°. Na versão 0.10 mudaram a cabeça, as mãos e o alto do peito. Na versão 0.11 os ombros desceram 20 mm para o pescoço aparecer, na 0.12 as cascas ganharam superfície lisa e na 0.13 foram refeitas com formas arredondadas. Na 0.14 o cotovelo passou a dobrar 120°, o pescoço voltou a aparecer e os riscos escuros das cascas foram corrigidos. Na 0.15 a cintura afinou, o mini PC foi para as costas, o joelho e a frente do quadril ganharam luvas brancas, o braço ficou branco do ombro ao cotovelo e passou a descansar com o cotovelo dobrado, o atuador lateral do tornozelo foi para a panturrilha e passou a mover o pé por uma biela, a canela passou a afinar até o tornozelo e o sapato virou um tamanco baixo, de bico redondo; a imagem acima compara essas duas.

![Frente, lado e costas](imagens/previa-vistas.png)

![Andando](imagens/previa-passo.png)

O que fica igual à referência: a linguagem de forma (branco liso, juntas e cintura pretas, sapato preto), a cabeça oval com visor grande, as mãos com dedos e polegar, o peito que afina para a cintura e termina em arco, a pelve branca com as juntas pretas por baixo e os braços um pouco abertos.

O que fica diferente, com a medida da referência ampliada para 90 cm de altura:

| Parte | Referência | Prévia | Por quê |
|---|---|---|---|
| Largura nos ombros | cerca de 310 mm | 346 mm | O colar do cabo afasta cada braço 13 mm do peito (versão 0.26) |
| Cabeça | cerca de 145 mm de altura | 132 mm de altura, 110 mm de largura | Não sobra altura acima dos ombros |
| Pescoço | à mostra, fino, cerca de 35 mm | 18 mm à mostra na frente e 30 mm atrás, com uma bola de 54 mm | A bateria e o mini PC não deixam os ombros descer mais; a bola é o servo de inclinação |
| Altura dos ombros | cerca de 712 mm | 715 mm | |
| Mãos | cinco dedos | quatro dedos unidos e polegar fixo | Um servo por mão |
| Largura do peito | cerca de 160 mm | 174 mm | Os atuadores da frente dos ombros ficam dentro do peito |
| Cintura | bem fina | 90 mm de largura, 124 mm de profundidade | Bateria de comprido: fina de frente, funda de lado |
| Costas | não aparecem na imagem | casca abaulada, 24 mm para trás do peito | Mini PC |
| Largura da pelve | cerca de 180 mm | 190 mm | Dois atuadores de 88 mm lado a lado, a 16 mm um do outro |
| Largura da coxa | cerca de 87 mm | 80 mm | |
| Vão entre as coxas | pequeno | 34 mm | Os eixos das pernas ficam a 100 mm um do outro |
| Largura da canela | cerca de 71 mm, afinando até cerca de 45 mm no tornozelo | 72 mm no alto, 70 mm na panturrilha, 40 mm no tornozelo | O atuador lateral do tornozelo, de 57 mm, fica deitado na panturrilha |
| Braço | fino, cerca de 60 mm | 64 mm de largura, 83 mm de profundidade (68 e 87 no ombro) | Atuador de giro de 57 mm dentro do braço, com a coluna da estrutura e o plugue por trás |
| Largura nos cotovelos | pouco mais que os ombros | 370 mm | Braço 6° aberto, com a tampa do cotovelo por fora |
| Altura do sapato | baixo | 41 mm no cabedal, 14 mm na sola | Sem atuador na frente do pé |
| Junta do tornozelo | menor que a canela | bloco preto de 72 mm de largura, abaixo de uma canela que chega ali com 40 mm | Atuador da frente (57 mm de diâmetro, 51 mm de comprimento) atravessado, mais o berço e o suporte do pé |

As juntas pretas do quadril e do joelho têm de 88 a 96 mm de diâmetro em membros de 200 mm de comprimento. Por isso cada trecho branco das pernas fica curto e largo, e o robô parece mais robusto que o da imagem da cintura para baixo. Com as pernas a 100 mm, a pelve ficou a 10 mm da medida da referência e os braços caem junto ao corpo. As formas ficaram arredondadas, mas as proporções são as mesmas da versão 0.12: o que mais se afasta da imagem são as juntas grandes das pernas, os trechos curtos e grossos das pernas, o bloco preto do tornozelo e a saliência do mini PC nas costas. As luvas brancas do joelho e do quadril disfarçam o tamanho das juntas, mas não o mudam; na referência as juntas são pretas e pequenas.

O que a prévia não é:

- As cascas são volumes fechados. Ainda não têm espessura, encaixes, divisão para impressão nem passagem de cabo; a do braço foi conferida contra uma parede de 1 mm suposta por dentro do contorno (seção 1, versão 0.26).
- Elas têm um teste próprio com as juntas dobradas (`cad/conferir_carenagem.py`, resultado em [`cad/saida/carenagem-poses.md`](../cad/saida/carenagem-poses.md)): 57 de 58 poses ficam livres. A que não fica: o giro da perna 30° para dentro com os pés lado a lado, porque os sapatos se encostam (com sapato o limite é 24°; no esqueleto, 29°). Fora dessa lista, com o braço girado para dentro e o cotovelo dobrado, o antebraço entra no tronco e a mão na coxa; evitar essas poses fica para o software.
- Esse teste só enxerga superfícies que se cruzam. Ele não mede folga, e a cabeça e as mãos não se movem nele. A cabeça tem um teste à parte (`cad/conferir_cabeca.py`, resultado em [`cad/saida/cabeca-poses.md`](../cad/saida/cabeca-poses.md)): 105 de 105 poses livres. As mãos foram testadas à parte, com os dedos abertos e fechados e o punho girando: 84 combinações livres (seção 1, versão 0.22).
- A cintura e o peito já são peças (seção 9). As cascas ainda não se prendem nelas.
- A pose andando só gira as juntas; os pés não foram ajustados ao chão.
- Os plugues do tornozelo, do joelho, do cotovelo e de baixo do ombro ficam à mostra, como blocos pretos pequenos. Os outros ficam dentro das cascas. O berço do tornozelo e a biela também ficam à mostra: o berço é uma peça preta em volta do atuador da frente, e a biela é uma haste atrás da canela, do lado de fora. A referência não tem nada parecido ali.

## 10. Conserto por impressão

O que dá para imprimir e o que não dá:

| Parte | Quebrou, e agora? |
|---|---|
| Estrutura, suportes, carenagem, pés, garras, cabeça | Reimprime na K2 Plus. São todas as peças desenhadas neste projeto |
| Atuadores, servos, placas, bateria | Não dá para imprimir; troca-se a peça. Por isso a lista de materiais inclui um atuador reserva de cada tamanho |

Como o projeto garante isso:

- **Peças pequenas e separadas**: cada segmento é dividido em módulos parafusados, para reimprimir só o pedaço quebrado e não a perna inteira. Nenhuma peça é colada.
- **O plástico quebra antes do metal**: os suportes entre o atuador e a estrutura são dimensionados para ceder perto de 1,5 vez o torque de pico do atuador. Numa queda, quebra uma peça de poucos reais em vez de um atuador de cerca de R$ 2 mil. O valor exato é ajustado em teste.
- **Proteção contra queda**: protetores de TPU nos joelhos, cotovelos, quadril e cabeça, e limite de torque por software.
- **Arquivos prontos**: cada peça terá no repositório o modelo, o arquivo para impressão e uma ficha com material, orientação, preenchimento e tempo.
- **Jogo de reposição**: as peças mais expostas (berço do tornozelo, suporte do joelho, dedos da garra) são impressas em dobro desde o início.

## 11. Riscos

| Risco | Como o projeto trata |
|---|---|
| Dados de catálogo não se confirmam (torque, velocidade em 36 V, aquecimento) | Teste de bancada com um atuador de cada tamanho antes de comprar os outros 18 |
| Queda quebra peças | Suportes que cedem antes do atuador, protetores de TPU, peças reimprimíveis, cabo de segurança nos primeiros passos |
| Atuador com defeito e reposição demorada | Um reserva de cada tamanho; importação leva de 2 a 6 semanas |
| Caminhada treinada em simulação não funciona no robô real | Medir atrito e resposta reais na bancada e colocá-los no simulador |
| Documentação do protocolo dos atuadores é irregular, e o driver em C# é escrito no projeto | Portar a partir do manual e de três implementações abertas; validar na bancada antes de montar a perna |
| Pausas do coletor de lixo do .NET no laço de controle | Laço sem alocação, medido na bancada; se não bastar, o laço crítico vai para código nativo |
| Custo e imposto de importação | Compras por etapa |
| Bateria de lítio | Fusível, pré-carga, botão de emergência e carregador próprio |

## 12. Etapas e critério para passar de cada uma

1. **Especificação**: este documento e a lista de materiais aprovados.
2. **Teste de bancada**, com um RobStride 06 e um RobStride 00. Passa se cada um entregar pelo menos 80% do torque de pico de catálogo por 3 segundos, ficar abaixo de 70 °C no torque nominal por 10 minutos, informar a posição certa depois de desligar e ligar, e responder a 250 Hz pelo driver em C#. Na mesma etapa imprime-se o primeiro suporte e mede-se com que torque ele quebra.
3. **Uma perna**: seis atuadores montados, movimentos de agachar e levantar com a perna suspensa e depois carregando 9 kg.
4. **Metade inferior**: duas pernas, pelve, bateria e computador; fica em pé sozinho e dá passos preso a um cabo de segurança.
5. **Tronco, braços, garras e cabeça**: robô completo em pé, braços levantando 300 g.
6. **Software**: anda por joystick, conversa, reconhece e pega um objeto.
7. **Carenagem e acabamento**.

## 13. Pontos em aberto

- Ângulo dos furos M3 e posição dos pinos no flange, que o manual não cota: conferir com o gabarito impresso ou com o modelo 3D oficial do fabricante.
- Posição absoluta ao ligar: o manual diz que sim; confirmar na bancada.
- Limite do quadril com a coxa na horizontal (seção 3.1): ver na simulação se atrapalha ao sentar e agachar.
- Modelo do adaptador USB para CAN: a bancada compara o adaptador da RobStride, que usa porta serial, com um do tipo CANable, que aparece no Linux como interface CAN ([compras da etapa 2](04-compras-etapa-2.md)).
- Número de conectores por atuador: os desenhos dos manuais e os modelos 3D oficiais mostram um só no RobStride 00 e no RobStride 06. Com um só, o cabo não segue por dentro do atuador para o seguinte, e cada atuador precisa de uma derivação no cabo (seção 7.2). Conferir com a peça na mão.
- Bateria: 10S de prateleira ou 12S sob encomenda.
- Rolamento de saída dos atuadores: os manuais não informam a carga admissível de lado. A conta de resistência dá, no passo normal e no caso extremo: giro do quadril, 15 e 47 N·m, com 329 N ao longo do eixo (seção 5.4); quadril, frente, 4 e 40 N·m; quadril, lado, 20 e 26 N·m; joelho, 7 e 34 N·m; tornozelo da frente, 11 e 25 N·m; tornozelo lateral, 107 N e 1,2 N·m no passo normal e 700 N da biela com 7,7 N·m no pico; ombro, frente, 6 e 17 N·m; ombro, lado, 3 e 14 N·m; giro do braço, 3 e 14 N·m; cotovelo, 2 e 14 N·m. Perguntar ao fabricante e medir a folga na bancada. Disso depende ficar com uma biela ou passar a duas, e a coxa ganhar ou não um rolamento de apoio.
- RobStride 00, furos M3 da carcaça e do flange: o manual não dá a profundidade. Medir na peça com a haste do paquímetro antes de escolher os parafusos do robô. No giro do quadril, os 6 parafusos M3 do flange levam o momento de lado da perna (228 MPa no mais puxado, no caso extremo). O parafuso desenhado, M3 x 25 com arruela larga, fica com 4 mm de rosca se o furo tiver os 5 mm que o modelo supõe.
- Plugue XT30(2+2): os 12 mm reservados no modelo são estimativa. Medir com o cabo na mão.
- Cabos da perna: ensaiar as três espirais com a fita de verdade; desenhar as presilhas e as emendas das derivações; e conferir a bitola de 18 AWG com a corrente da perna.
- Torque contínuo com o atuador preso em plástico, sem dissipador de alumínio: medir na bancada, parado e girando.
- Torque contínuo do RobStride 06 com o eixo parado: procurar no manual ou medir.
- Pernas a 100 mm: conferir na simulação se o robô se equilibra de lado com a base de 198 mm e se anda sem um pé encostar no outro (vão de 28 mm, 21 mm com os sapatos). Se não der, a distância volta a subir; 120 mm devolve os 30° de giro para dentro.
- Mão: os parafusos do servo dos dedos, dos dois braços dos dedos e do punho estão no modelo, pelas medidas do modelo 3D do fabricante. Conferir com o servo na mão a profundidade dos furos da carcaça, o material do disco, cuja rosca tem só 2,5 mm, e a folga do disco de trás. O plugue do servo dos dedos tem um rebaixo na parede de trás da palma e o cabo sobe pelo teto e pelo pescoço da mão até o prato do punho: conferir com o cabo na mão o tamanho do plugue (o do modelo é de memória), se ele passa na passagem do teto, de 10,4 × 5 mm, e se a parede de 1,2 mm por fora do rebaixo imprime bem. Desenhar os parafusos da tampa da palma. Medir o atrito dos dedos no que ela segura e decidir se leva borracha. Saber quanto o eixo de saída do servo aguenta de lado. Fazer dos dedos uma junta que se mexe no modelo.
- Cabeça e pescoço: a fixação dos dois servos e os parafusos dos discos estão no modelo. Conferir com o servo na mão se o plugue do servo de inclinação, com os fios dobrados, cabe nos 2,6 mm reservados além da tampa: dali à chapa da direita da cabeça sobram 3,4 mm; se não couber nos 6 mm do vão, desviar a chapa pela frente. Desenhar o trecho dos fios desse servo da presilha do peito até o servo de giro. O garfo que segura esse servo tem dentes de 2,9 mm: ver na impressão se ficam firmes. O caminho dos cabos, do prato até em cima do mini PC, está desenhado e conferido no modelo ([`cad/saida/cabos-cabeca.md`](../cad/saida/cabos-cabeca.md)); falta ensaiar com fio de verdade, a começar pelo laço de 20 mm que sobra atrás do pescoço com a cabeça reta, testar a câmera USB em fio solto, desenhar as três presilhas e as duas pontas do caminho, e conferir a resistência do prato com a guia e a passagem maior. Escolher a câmera, o alto-falante e o microfone: as caixas do modelo são estimativa. Dar espessura à casca e ao visor, dividir a casca para impressão e prender no prato. O disco do servo de giro leva a cabeça inteira (9 N ao longo do eixo e 0,3 N·m de lado no uso normal, 3 N·m no caso extremo), e a folha de dados não diz quanto ele aguenta de lado: medir a folga com a cabeça montada.
- Braços: a conta de resistência é de mão e supõe peças maciças. Os furos e rebaixos dos parafusos das quatro juntas estão no modelo; falta ensaiar a ordem de montagem com as peças na mão. O caminho dos cabos pelas quatro juntas está desenhado e conferido no modelo ([`cad/saida/cabos.md`](../cad/saida/cabos.md)); falta ensaiar com fio de verdade no braço impresso, a começar pelos três pontos apertados: a descida ao lado do atuador de giro (fresta de 2,2 a 2,8 mm), a torção de 90° para cada lado no giro e o plugue do cotovelo, que cabe sem sobra. Desenhar as presilhas do cabo em cada peça. Conferir a bitola de 20 AWG com a corrente dos três atuadores. Desenhar a fixação das cascas brancas. Ensaiar a montagem com peças de PLA: cada atuador entra pela frente com o cabo ligado, e a luva do ombro precisa ficar justa no corpo do atuador (0,3 mm no modelo). No antebraço e no punho: desenhar os parafusos do servo, do prato, do pescoço da mão e da tampa, conferindo os furos do STS3215 com o servo na mão; ensaiar com fio de verdade o cabo do servo da mão, que atravessa o punho enrolando na borda do prato: o laço de 25 mm que sobra com a mão no meio, o vão de 2,0 mm entre o prato e a aba do piso e o desgaste dos fios na borda do prato; desenhar a presilha dele no pé do vão ao lado do servo; e ensaiar o atrito e o desgaste do piso do punho, que trabalha plástico com plástico. Se o robô ficar pesado demais nas pernas, o primeiro lugar para tirar massa são essas peças: maciças elas somam 297 g por braço, e a conta sobra no suporte do ombro (mais de 7x).
- Estrutura da pelve: os furos e rebaixos dos 16 parafusos M3 dos atuadores estão no modelo; 10 dos 16 rebaixos passam 0,3 mm da borda do anel e ficam abertos de lado, a ver na impressão. Conferir a direção do plugue no conector do RobStride 06 com a peça na mão. O teto do bloco por cima de cada atuador tem cerca de 2 mm no ponto mais fino; a conta não depende dele, mas ele pode pedir reforço na impressão.
- Peito: os furos e rebaixos dos 12 parafusos M3 dos discos dos ombros estão no modelo. Falta desenhar os 8 parafusos M4 que prendem o peito nas paredes da caixa da bateria, com os insertos no berço; a fixação do mini PC; e a fixação da casca branca. Os quatro parafusos do servo do pescoço e a janela dos plugues dele estão no modelo. As janelas dos cabos na chapa das costas estão no modelo. O rasgo dos cabos da cabeça na parede de cima não entrou na conta de resistência, e por cima do servo do pescoço sobram cerca de 2 mm para a parede da casca. Conferir no fatiador se a peça sai sem suporte.
- Cintura: desenhar os parafusos das duas tampas e a fixação da bateria dentro da caixa. A tampa da frente fica, da metade para cima, por baixo da ponta da casca do peito, e a de trás é segura em cima pela casca das costas: resolver junto com a divisão das cascas. O duto dos cabos tem 16 × 8 mm: conferir com o cabo na mão se o plugue XT30(2+2) passa. A janela do alto da tampa de trás não entrou na conta de resistência.
- Medida da bateria: os 106 × 71 × 85 mm do modelo são a medida das células. Com fitas de níquel, isolamento e placa de proteção o pacote pronto pode ser alguns milímetros maior. Pedir a medida ao fornecedor antes de imprimir a pelve: cada milímetro a mais na largura sai das paredes da cintura, que têm 8,5 mm no meio e 2,7 mm nos cantos.
- RobStride 05 no giro do braço e no cotovelo, se quiser o braço ainda mais fino, ao custo da folga do cotovelo (seção 5.4). Avaliado na versão 0.15 e deixado de fora.
- Tornozelo com biela: medir a folga das rótulas e das buchas na montagem da perna (0,1 mm em cada rótula dá perto de 0,6° no pé); desenhar a parede de 2,5 mm da canela, com o rebaixo de 1 mm dos fios ao lado do atuador lateral, e os parafusos da antepara e da tampa, que no modelo ainda são um volume maciço; e ensaiar a perna impressa com carga antes de pôr o robô em pé, porque a conta de resistência é de mão.
- Coxa e quadril: a conta de resistência é de mão e supõe peças maciças. Os furos e rebaixos dos parafusos dos atuadores estão no modelo; as chapas de fora da coxa ainda não têm os encaixes da metade de dentro da casca nem a passagem dos cabos. A conta não cobre a flexão dos cubos, que agora têm os furos passantes dos parafusos do flange. A folga mais baixa é a do plástico sob os 2 parafusos M3 mais puxados do disco do elo do quadril (1,1x no caso extremo): avaliar arruela maior ou inserto. Ensaiar a perna impressa com carga de lado antes de pôr o robô em pé.
- Cintura ainda mais fina de lado (hoje 90 × 124 mm): com bateria 10S1P sob encomenda, de 10 células e 5 Ah, em pé no centro do tronco, ela chegaria perto de 80 × 90 mm, com o robô uns 0,35 kg mais leve e a autonomia andando de 58 para cerca de 48 min. É conta de layout, ainda não modelada.
- Mini PC nas costas: conferir a ventilação dentro da casca e de que lado ficam as portas do modelo comprado: o feixe dos cabos sobe ao lado dele, rente à chapa das costas.
- Eletrônica do tronco: escolher o conversor de 36 V para 12 V, o concentrador USB e os adaptadores CAN, medir as placas e conferir se cabem nas reservas do peito (141 cm³). Escolher o fusível de 40 A, para 58 V ou mais, e conferir a medida dele com a reserva ao lado do mini PC (20 × 16 × 48 mm). Comprar a tomada de painel XT90 e a chave XT90-S e medir: as medidas do modelo são estimativa. Desenhar a fixação da tomada na casca das costas e as três barras do barramento. Ensaiar na bancada a retirada da chave com os motores ligados, porque o conector não é feito para abrir com carga. Decidir como o computador é desligado, já que a chave só corta os motores. Dar lugar à central inercial na pelve. Perguntar ao fornecedor por onde saem os cabos da bateria. Desenhar os cabos USB e o de 12 V, a fixação das placas e do barramento e as presilhas. A cabeça inclinada 30° para trás fica a 16,6 mm das cascas do tronco e não encosta na das costas, que cobre o mini PC.
- Luvas brancas das juntas: têm 3,7 mm de espessura e ficam a 1,2 mm das cascas da coxa e da canela. Conferir a folga com as peças impressas.
- Cascas esculpidas como malha por cima do esqueleto, para chegar às curvas da imagem de referência. As cascas de hoje são geradas por código, com seções ovais: ficaram arredondadas, mas não têm as curvas livres da imagem.
- Preços em reais das peças nacionais, que não consegui conferir nas lojas.

## 14. Fontes

- RobStride 06: https://www.seeedstudio.com/Robostride-06-Actuator-p-6668.html
- RobStride 02: https://www.seeedstudio.com/Robostride-02-Actuator-p-6665.html
- RobStride 00: https://www.seeedstudio.com/Robostride-00-Actuator-p-6664.html e https://openelab.io/products/robstride00-qdd-14n-m-integrated-joint-motor-module
- RobStride 05: manual do fabricante (`RS05User Manual260713.pdf`, em https://github.com/RobStride/Product_Information, pasta `Product Literature/CAN2.0/RS05`), https://aifitlab.com/collections/robstride-motor/products/robstride-05-motor e https://openelab.io/blogs/learn/what-is-robstride05-lightweight-qdd-motor-wrists-grippers
- RobStride 03: https://www.seeedstudio.com/Robostride-03-Actuator-p-6774.html
- Dados elétricos e velocidade dos atuadores: https://openelab.io/products/robstride06-qdd-joint-motor-module e https://openelab.io/products/robstride02-qdd-17n-m-joint-motor-module-dual-encoders
- Manuais e modelos 3D oficiais: https://github.com/RobStride/Product_Information (usados: manuais do RS06, do RS00 e do RS02, versão 260713, seções 1.1, 1.3, 1.4, 2 e 4; modelo 3D RS00-20261117.stp)
- RobStride 06, modelo 3D e desenho: https://files.seeedstudio.com/products/RobStride/Product%20Literature/RS06/RS06.STEP e https://files.seeedstudio.com/Bazaar/product_pdf/100010715.pdf; fotos do conector em https://openelab.io/nl/products/robstride06-qdd-joint-motor-module
- Lançamento do .NET 11: https://www.infoq.com/news/2026/11/dotnet-11-release
- Biblioteca de controle RobStride: https://wiki.seeedstudio.com/robstride_control/
- Controle por MotorBridge: https://wiki.seeedstudio.com/rebot_arm_b601_rs_mit_control/
- Berkeley Humanoid Lite, artigo: https://arxiv.org/html/2504.17249v1
- Berkeley Humanoid Lite, notas de versão: https://github.com/HybridRobotics/Berkeley-Humanoid-Lite/releases
- Feetech STS3215: https://openelab.io/products/feetech-sts3215-c018-servo-12v
- Feetech STS3215, medidas: modelo 3D e desenho do ST3215 em https://www.waveshare.com/wiki/ST3215_Servo (arquivos ST3215-3D.zip e ST3215-2D.zip) e desenho da folha de dados em https://core-electronics.com.au/attachments/uploads/sts3215-smart-servo-datasheet-translated.pdf
- Adaptador dos servos, Waveshare Bus Servo Adapter (A): https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A) e https://www.waveshare.com/product/modules/bus-servo-adapter-a.htm
- Placa de separação XT30(2+2): https://www.seeedstudio.com/XT30-2-2-Power-Separation-Board-p-6707.html
- Adaptador USB para CAN da RobStride: https://www.seeedstudio.com/Robostride-CAN-USB-Driver-Board-p-6708.html
- Requisitos do Isaac Sim: https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html
- Suporte de GPUs no CUDA: https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers
- mjlab: https://github.com/mujocolab/mjlab
- MuJoCo Playground (escolha anterior, fica como referência de números): https://github.com/google-deepmind/mujoco_playground
- Preços de GPU na nuvem: https://www.runpod.io/pricing
- Terminais rotulares M5, medidas e cargas: https://www.kippusa.com/doc/us/en/did.140002/K0719_Datasheet_19706_Rod_ends_with_plain_bearing_internal_thread_DIN_ISO_12240-4--enUS.pdf, https://cad.timken.com/printitem/metric-rod-ends/ies-female-rod-ends-metric-general-purpose-economy/cw-m5, https://uk.rs-online.com/web/p/rod-ends/2322778 e https://www.mcmaster.com/products/rod-ends/shank-thread-size~m5/
- Rolamentos 608 e 698, cargas: https://www.oss.nsk.com/f608zz-esm-md-wf.html, https://eshop.ntn-snr.com/en/product/698ZZ_5K-NTN/698ZZ-5K e https://th.c.misumi-ec.com/book/THA_EconomySeries_e-catalog2025/files/basic-html/page797.html
- Buchas de bronze sinterizado, carga: https://docs.rs-online.com/729d/A700000015780142.pdf e https://www.mcmaster.com/product/6659K235/
- PA-CF, resistência: https://polymaker.com/wp-content/uploads/lana-downloads/PolyMide_PA6_CF_TDS_V5.4.pdf, https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PAHT-CF_Technical_Data_Sheet.pdf e https://uwaterloo.ca/rapid-prototyping-centre/sites/default/files/uploads/documents/bambu_paht-cf_technical_data_sheet_v2.pdf
- Chave eletrônica com pré-carga (Flipsky Anti Spark Switch Pro): https://www.atbshop.co.uk/electric-board-accessories/flipsky-anti-spark-switch-pro-280a e https://flipsky.net/products/anti-spark-switch-smart-enhanced-300a-v2-0
- Botão de emergência de 16 mm (IDEC XA1E): https://uk.rs-online.com/web/p/emergency-stop-push-buttons/0427560 e https://mouser.com/pdfDocs/E-Stop-Brochure-2019-Final-5-web.pdf
- Fusíveis para mais de 42 V (Littelfuse FKS de 80 V, MAXI de 58 V, MIDI de 70 V e de 32 V): https://www.mouser.ee/new/littelfuse/littelfuse-fks-ato-fuses, https://www.littelfuse.com/products/fuses/automotive-passenger-car/blade-fuses/999/0999040_zxn.aspx, https://littelfuse.com/products/fuses/automotive-passenger-car/high-current-fuses/midi-70v/4998040mnh.aspx e https://uk.farnell.com/littelfuse/0498040-m/automotive-fuse-time-delay-40a/dp/3516037
- Conector XT90-S, com pré-carga, e tomada de painel XT90: https://hobbyking.com/en_us/xt90-s-anti-spark-connector-2pairs-bag.html, https://www.rotorama.com/product/xt90s-antispark-konektor-par, https://pro.maplin.co.uk/products/female-antispark-xt90-gold-plated-connector-with-cap-40a-amass e https://www.electrokit.com/en/xt90-power-connector-2-pin-3090a-female-chassis
