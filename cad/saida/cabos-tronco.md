# Cabos do tronco

Gerado por `cad/cabos_tronco.py`. Vale para o lado esquerdo; o direito é espelhado, e os cabos da bateria existem uma vez só. O que está aqui é o caminho desenhado e conferido no modelo. Nada foi montado, e as placas que entram nas reservas ainda não foram compradas nem medidas.

## Onde fica cada coisa

- **Barramento de energia**: embaixo do mini PC, dentro da casca das costas, numa reserva de 21 x 64 x 8 mm. É onde o canal da tampa de trás da cintura chega: a bateria e as duas pernas ficam a poucos centímetros dele. Com 8 mm de altura, cabem ali duas barras chatas com os fios soldados ou aparafusados deitados. O fusível e a tomada da chave de laço ficam nas baias ao lado do mini PC.
- **Janela da tampa de trás da cintura**: 32 x 11 mm, no alto da tampa. Os cabos das pernas saem do canal para trás por ela, e os da bateria saem ao lado. Sem ela o canal acabava fechado, 2 mm abaixo do mini PC, e entre o mini PC e a bateria só há 2 mm: os cabos não tinham por onde subir.
- **Janelas da chapa das costas**: uma de cada lado, de 12 x 24 mm, a 2 mm da borda do mini PC. Por elas os cabos passam da casca das costas para dentro do peito. Um plugue USB-A com capa, de cerca de 16 x 8 mm, passa pela janela; logo depois dela vem o corredor de 8 mm atrás do atuador do ombro, onde ele passa justo. Isso não foi conferido no modelo.
- **Adaptadores e conversor**: atrás da tampa da frente do peito, em duas reservas: um bloco no centro, à frente do servo do pescoço, e uma faixa de um ombro ao outro, à frente dos atuadores. Tirando a tampa da frente, tudo fica à mão. Para tirar um atuador do ombro, as placas saem antes.
- **Emenda do braço**: atrás da tampa da frente, na ponta de dentro do atuador do ombro. Ali se encontram a fita do braço, o rabicho do atuador da frente do ombro e o feixe que vem do barramento. O par de CAN e os fios dos servos seguem dali para os adaptadores, ao lado.

## Fios

- Bateria ao barramento: 2 fios 14 AWG de silicone, 3,5 mm cada (estimativa).
- Barramento ao peito, de cada lado: 2 fios 20 AWG para a energia do braço e 2 de 26 AWG para o CAN da perna; juntos, cerca de 4,5 mm (estimativa).
- Braço e perna: os mesmos fios dos relatórios [`cabos.md`](cabos.md) e [`cabos-perna.md`](cabos-perna.md).
- Não desenhados: os cabos USB do mini PC até os adaptadores, o cabo de 12 V do conversor até o mini PC, os dois fios de 36 V do barramento até o conversor e os fios finos dos adaptadores até a emenda. Vão pelas mesmas janelas, pelo mesmo corredor e pelo mesmo vão, empilhados na altura. Quantos cabem não foi contado: depende de quantos cabos USB sobem, e isso depende do concentrador USB (seção das reservas).

## Trechos

| Trecho | Lado | O que passa | Comprimento | Atravessa alguma peça? |
|---|---|---|---|---|
| Perna: do canal ao barramento, pela janela | esq. | os 4 fios da perna, juntos (5 mm) | 11 mm | não |
| Bateria: da face de trás ao barramento | meio | 2 fios 14 AWG, 3,5 mm cada, lado a lado | 13 mm | não |
| Fusível: do barramento à baia ao lado do mini PC | meio | o positivo da bateria, ida e volta: 2 fios 14 AWG, 3,5 mm cada | 26 mm | não |
| Chave de laço: do barramento à tomada, na baia do lado direito | meio | o positivo dos motores, ida e volta: 2 fios 14 AWG, 3,5 mm cada | 82 mm | não |
| Feixe do barramento ao peito | esq. | 2 fios 20 AWG (1,8 mm), da energia do braço, e 2 de 26 AWG (1,3 mm), do CAN da perna: juntos, 4,5 mm | 197 mm | não |
| Rabicho do atuador da frente do ombro | esq. | 4 fios 20 AWG, juntos (5 mm) | 69 mm | não |
| Fita do braço, do colar à emenda | esq. | os 7 fios do braço lado a lado: 11,1 x 1,8 mm (4 de 20 AWG e 3 de 26 AWG, 1,3 mm) | 42 mm | não |

Cada trecho foi conferido contra a estrutura, os atuadores, a bateria, o mini PC, as reservas de espaço e as reservas dos plugues. O rabicho do atuador do ombro só não é conferido contra a reserva do próprio plugue, onde ele começa. Cabo contra cabo não é conferido: eles se encostam.

## Cabos por dentro da casca das costas

As cascas brancas ainda são volumes fechados no modelo. Os trechos que ficam atrás da chapa das costas foram engrossados em 2 mm para todos os lados, o tanto suposto para a parede da casca, e cada ponto da superfície deles foi conferido: tem de cair dentro do volume da casca das costas, da do peito ou da faixa da cintura.

Todos os pontos caem dentro.
- Perna: do canal ao barramento, pela janela: 0 de 3942 pontos fora
- Bateria: da face de trás ao barramento: 0 de 1051 pontos fora
- Fusível: do barramento à baia ao lado do mini PC: 0 de 3120 pontos fora
- Chave de laço: do barramento à tomada, na baia do lado direito: 0 de 7860 pontos fora
- Feixe do barramento ao peito: 0 de 5536 pontos fora

## Reservas de espaço

São caixas que só existem nesta conferência, e não peças do modelo: as placas ainda não foram escolhidas. Cada reserva é conferida contra a estrutura, os atuadores, a bateria e o mini PC, e tem de caber dentro da casca com a sobra indicada. Os cabos não passam por dentro delas.

| Reserva | Medida (x, y, z) | Volume | Atravessa alguma peça? | Cabe dentro da casca? |
|---|---|---|---|---|
| Barramento de energia | 21 x 64 x 8 mm | 11 cm³ | não | sim, com 2 mm de sobra |
| Fusível | 20 x 16 x 48 mm | 15 cm³ | não | sim, com 2 mm de sobra |
| Tomada da chave de laço, do flange para dentro | 20 x 10 x 21 mm | 4 cm³ | não | sim, com 2 mm de sobra |
| Reserva da eletrônica, centro | 17 x 38 x 47 mm | 30 cm³ | não | sim, com 3 mm de sobra |
| Reserva da eletrônica, frente | 22 x 112 x 45 mm | 111 cm³ | não | sim, com 3 mm de sobra |

## Vãos do caminho

| Onde | Vão | O que passa |
|---|---|---|
| Entre o cabo da perna e o fundo do mini PC, na janela da tampa de trás | 2,2 mm | folga |
| Corredor atrás do atuador do ombro, entre a chapa das costas e o berço | 8,0 mm | cabo de 4,5 mm |
| Do feixe ao alto da reserva do plugue do atuador do ombro | 3,2 mm | folga |
| Vão entre a nervura do servo do pescoço e a ponta de dentro do atuador do ombro | 11,1 mm | cabo de 5,0 mm |
| Entre a fita do braço e o corpo do atuador do ombro | 0,7 mm | folga |

## O que cabe nas reservas

| Placa | Medida | De onde vem a medida |
|---|---|---|
| Adaptador dos servos, Waveshare Bus Servo Adapter (A) | 42 x 33 | página do fabricante; a altura não é dada |
| Placa de separação XT30(2+2) da Seeed | 30 x 20 x 9 | página da loja |
| Adaptador USB para CAN da RobStride | não informada | a página da loja dá só o peso, cerca de 10 g |
| Adaptador USB para CAN do tipo CANable | não informada | depende do modelo comprado |
| Conversor de 36 V para 12 V | não escolhido | decide o que sobra da reserva do centro |
| Concentrador USB | não escolhido | ver a nota das portas USB |

- **Portas USB**: o desenho pede nove ligações USB no mini PC (4 adaptadores CAN, o dos servos, a central inercial, a câmera, o microfone e o alto-falante). Um mini PC deste tamanho não tem nove portas: entra um concentrador USB, ou um adaptador CAN de mais de um canal. Não está na lista de materiais.
- **Fusível**: fica de pé na baia do lado esquerdo do mini PC, dentro da casca das costas, numa reserva de 20 x 16 x 48 mm. O positivo da bateria vai do barramento até ele e volta. O desenho pede 40 A; a bateria é de 42 V cheia, e o fusível tem de ser para essa tensão. Dos que achei: o de lâmina comum é para 32 V; o de lâmina de 80 V só vai até 30 A; servem o MAXI de 58 V e o MIDI de 70 V, de 40 A. O MIDI de 32 V mede 41 x 12 x 8 mm; a medida dos outros dois não achei.
- **Chave de laço**: é a parada de emergência e a ligação com pré-carga. Uma tomada de painel XT90 fica presa por fora da casca das costas, do lado direito, num ressalto plano de 22 x 45 mm, e nela encaixa uma chave XT90-S com um laço de fio. O positivo dos motores vai do barramento à tomada e volta: tirar a chave abre o circuito dos motores, e o computador continua ligado. Ao pôr a chave de volta, o resistor de dentro do XT90-S faz a pré-carga. O corpo da tomada, do flange para dentro, ocupa uma reserva de 20 x 10 x 21 mm na baia do lado direito do mini PC. A chave encaixada, com a alça, vai até 35 mm para trás do ponto mais saliente da casca das costas.
- **O que a chave de laço não garante**: as medidas da tomada são estimativa. Só achei 42 x 25,3 x 19 mm para a tomada de painel, numa loja, sem dizer qual medida é qual, e não achei a folha de dados do fabricante. O conector não é feito para abrir com carga: puxar a chave com os motores puxando corrente faz faísca nos contatos e os gasta. O barramento passa a ter três barras, o negativo, o positivo que vem do fusível e alimenta o conversor, e o positivo dos motores, depois da chave; a reserva dele não foi redesenhada.

## O que não foi desenhado nem conferido

- A fixação do barramento, do mini PC e das placas, e as presilhas dos cabos.
- A saída dos cabos na bateria: o desenho supõe que eles saem pela face de trás, no alto. Pedir ao fornecedor junto com a medida do pacote.
- O lado em que ficam as portas do mini PC. O feixe sobe rente à chapa das costas, ao lado dele; se as portas ficarem nesse canto, o feixe muda de lugar dentro da casca.
- Os cabos da cabeça estão em [`cabos-cabeca.md`](cabos-cabeca.md): chegam em cima do mini PC, pelo meio. Dali até as portas dele o caminho não foi desenhado.
- A central inercial, que o desenho põe na pelve e ainda não tem lugar.
- As cascas brancas: a das costas e a do peito são volumes fechados, e a parede delas entrou como 2 mm supostos.

