# Cabos da cabeça

Gerado por `cad/cabos_cabeca.py`. É o caminho desenhado e conferido no modelo, da passagem do prato da cabeça até em cima do mini PC. Nada foi montado, e a câmera, o microfone e o alto-falante ainda não foram escolhidos.

## Fios

- Câmera: 4 fios de 26 AWG (1,3 mm), com o par de dados trançado.
- Microfone: 4 fios iguais.
- Alto-falante: 2 fios iguais, do amplificador, que fica no peito.
- Servo de inclinação: 3 fios iguais. Saem do plugue, do lado direito do servo, dão a volta por trás dele e entram no túnel pela boca de cima; por isso só descem do pescoço para baixo.
- Os 10 da cabeça, juntos e redondos, com malha: cerca de 5,0 mm. Os 13 do pescoço: cerca de 5,5 mm. Deitados em duas camadas, como passam dentro do peito: 9,1 x 2,6 mm. São estimativas.
- Fios soltos, e não cabos USB prontos: um cabo USB comum é duro demais para torcer junto com o pescoço neste comprimento. O par de dados de cada USB vai trançado. O caminho desenhado tem cerca de 20 cm, fora as duas pontas que faltam. A câmera a 480 Mbps em fio solto, sem blindagem, é para testar na bancada antes de montar; se não funcionar, a saída é um cabo USB fino e blindado, de 3 mm, e dois deles cabem lado a lado no canal do pescoço.

## Por onde passa

- **Dentro da cabeça**: os cabos descem do prato por uma guia nova, uma lingueta curva de 10 mm de largura e 3 mm de espessura, pendurada no prato, com o centro no eixo de inclinação e 43,8 mm de raio por dentro. O servo de inclinação passa por dentro dela quando a cabeça inclina. Da ponta da guia os cabos vão soltos até a boca do túnel da bola do pescoço.
- **Pescoço**: descem pelo túnel da bola e saem atrás do pescoço, no canal que já existia.
- **Atrás do pescoço**: vão soltos até uma presilha em cima do servo de giro, dentro do peito. A casca do peito ganha ali uma abertura de 15 x 24 mm, encostada no furo do pescoço. Com o pescoço virado o trecho enrola na coluna; com o pescoço reto ele sobra e faz um laço atrás do pescoço, que fica à vista de quem olha por trás.
- **Dentro do peito**: seguem deitados por cima do servo de giro, por baixo da casca, e passam para as costas por um rasgo novo de 10 x 12 mm na parede de cima do peito, atrás do bolso do servo. Passam por cima da chapa das costas e acabam em cima do mini PC, no meio.
- **Fios do servo de inclinação**: o conector fica na tampa de baixo do servo, virada para a direita do robô, e o plugue entra no de trás dos dois. Os fios saem para trás, rentes à tampa, dão a volta pelo canto de trás do servo, por cima da bola, e entram na boca do túnel com os outros. Descem com eles até a presilha do peito e ali se separam, para o servo de giro, que fica logo embaixo. O trecho da presilha ao servo de giro não foi desenhado.
- **Plugue do servo de inclinação**: pelo modelo do fabricante, a face do conector fica 7 mm para dentro do ressalto da tampa, e o plugue deve ficar mais ou menos rente a ela. O modelo reserva 2,6 mm além do ressalto para o plugue e a curva dos fios; dali à chapa da direita da cabeça, que passa na frente, sobram 3,4 mm. O tamanho do plugue é estimativa: a medir com o cabo na mão.

## Trechos presos

| Trecho | Preso em | Comprimento | Atravessa alguma peça? |
|---|---|---|---|
| Cabeça: na guia, da presilha à passagem do prato | cabeça | 39 mm | não |
| Pescoço: túnel da bola | pescoço | 26 mm | não |
| Pescoço: do plugue do servo de inclinação à boca do túnel | pescoço | 25 mm | não |
| Peito: da presilha, por cima do servo e do mini PC | tronco | 36 mm | não |

Cada trecho preso foi conferido contra as peças do corpo em que está preso e, com o pescoço virado 70° para cada lado e a cabeça inclinada 30° para cima e para baixo, contra as dos outros dois corpos. A casca da cabeça e o visor entram ocos, com 2 mm de parede.

## Trechos soltos

| Trecho | Junta | Ângulo | Caminho | Atravessa alguma peça? |
|---|---|---|---|---|
| Cabeça: solto, da boca do túnel à guia | inclinação | 0° | 23,6 mm | não |
| Cabeça: solto, da boca do túnel à guia | inclinação | +30° | 28,6 mm | não |
| Cabeça: solto, da boca do túnel à guia | inclinação | -30° | 28,4 mm | não |
| Pescoço: solto, do túnel à presilha do peito | giro | 0° | 23,1 mm | não |
| Pescoço: solto, do túnel à presilha do peito | giro | +70° | 39,8 mm | não |
| Pescoço: solto, do túnel à presilha do peito | giro | -70° | 39,8 mm | não |

O caminho é uma linha quebrada, de ponto a ponto: com o pescoço virado, o cabo dá a volta na coluna a 0,5 mm dela. O cabo de verdade faz curvas, e fica um pouco mais curto que isso.

| Trecho | Menor caminho | Maior caminho | Cortar com | Sobra com tudo reto |
|---|---|---|---|---|
| Cabeça: solto, da boca do túnel à guia | 23,6 mm | 28,6 mm | 32 mm | 8,0 mm |
| Pescoço: solto, do túnel à presilha do peito | 23,1 mm | 39,8 mm | 43 mm | 19,7 mm |

## Por dentro das cascas

As cascas brancas ainda são volumes fechados no modelo. O trecho de dentro do peito foi engrossado em 2 mm para todos os lados, o tanto suposto para a parede da casca, e cada ponto da superfície dele, do rasgo da parede de cima para trás, tem de cair dentro do volume da casca do peito ou da casca das costas: todos caem.

## Vãos do caminho

| Onde | Vão | O que passa |
|---|---|---|
| Canal e túnel atrás do pescoço: largura | 10,0 mm | cabo de 5,5 mm |
| Canal e túnel atrás do pescoço: fundura | 7,6 mm | cabo de 5,5 mm |
| Do canto do servo de inclinação, quando a cabeça inclina, ao cabo deitado na guia | 1,6 mm | folga |
| Abertura da casca do peito atrás do pescoço: largura | 24,0 mm | cabo de 5,5 mm |
| Entre o servo de giro e a face de fora da casca do peito, onde a fita passa | 6,0 mm | cabo de 2,6 mm |
| Rasgo da parede de cima do peito: largura | 12,0 mm | cabo de 9,1 mm |
| Da fita ao alto do mini PC | 1,7 mm | folga |
| Da fita ao servo de giro | 1,1 mm | folga |
| Da reserva do plugue do servo de inclinação à chapa da direita da cabeça | 3,4 mm | folga |

## O que não foi desenhado nem conferido

- Do alto do prato até a câmera, o microfone e o alto-falante, que não foram escolhidos.
- De cima do mini PC até as portas dele: não sei de que lado elas ficam.
- As presilhas: a da ponta da guia, a de cima do servo de giro e a que segura os cabos no túnel.
- A casca do peito por dentro: ela é um volume fechado, e por cima do servo de giro os cabos passam num vão de 6,0 mm contados até a face de fora da casca. Com a fita de 2,6 mm e 1,1 mm de folga embaixo, sobram 2,3 mm para a parede.
- O trecho solto do pescoço com fio de verdade: a conta é de comprimento, não de rigidez. Só o pescoço montado mostra para onde o laço vai com a cabeça reta, e se ele volta sozinho.
- A resistência do prato com a guia e a passagem maior, e a da parede de cima do peito com o rasgo: não entraram na conta.

