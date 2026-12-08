# Bancada de teste dos atuadores (etapa 2)

Versão 0.5, 7 de dezembro de 2026. Acompanha a [especificação](01-especificacao.md). O que comprar está em [compras da etapa 2](04-compras-etapa-2.md).

Serve para testar um RobStride 06 e um RobStride 00 antes de comprar os outros 18. Cada atuador tem o seu jogo de peças, porque as furações são diferentes: o flange do RobStride 06 usa parafusos M4 e o do RobStride 00 usa M3. As imagens mostram a bancada do RobStride 06; a do 00 é igual, menor. Nada foi impresso nem montado ainda.

![Bancada montada, vista da frente](imagens/bancada.png)

![Bancada montada, vista de trás](imagens/bancada-tras.png)

## Como funciona

O suporte prende a carcaça do atuador na borda de uma mesa. A alavanca é parafusada no flange de saída e gira livre do lado de fora da mesa. Pendurando um peso conhecido num dos furos da alavanca, o torque é o peso vezes a distância do furo ao eixo.

| Furo da alavanca | Torque por quilo pendurado |
|---|---|
| 100 mm | 0,98 N·m |
| 150 mm | 1,47 N·m |
| 200 mm | 1,96 N·m |
| 250 mm | 2,45 N·m |

Pesos para o último furo (250 mm):

| Atuador | Torque nominal | Torque de pico |
|---|---|---|
| RobStride 06 | 4,5 kg (11 N·m) | 14,7 kg (36 N·m) |
| RobStride 00 | 2,0 kg (5 N·m) | 5,7 kg (14 N·m) |

A alavanca pesa até 130 g e também faz torque (até 0,15 N·m na horizontal); entra na conta quando a medida for fina.

## Peças para imprimir

Os arquivos ficam em [`cad/saida/bancada`](../cad/saida/bancada). Os STL e 3MF já estão na posição de impressão e foram desenhados para imprimir sem suporte; os STEP estão na posição de montagem. Os suportes imprimem deitados sobre a frente da chapa, para os furos do atuador saírem redondos.

| Peça | Arquivo | Tamanho na mesa de impressão (mm) | Material | Massa maciça | Para que serve |
|---|---|---|---|---|---|
| Gabarito do RobStride 06 | `gabarito_rs06` | 92 × 92 × 3 | PLA | 17 g | Conferir a furação da carcaça antes de imprimir o suporte |
| Espaçador do RobStride 06 | `espacador_rs06` | 36 × 36 × 8,5 | PETG | 9 g | Vai entre o flange e a alavanca; também confere a furação do flange |
| Alavanca do RobStride 06 | `alavanca_rs06` | 290 × 56 × 11 | PETG | 131 g | Parafusada no flange de saída |
| Suporte do RobStride 06 | `suporte_rs06` | 184 × 112 × 100 | PETG | 359 g | Chapa de 8 mm |
| Gabarito do RobStride 00 | `gabarito_rs00` | 61 × 61 × 3 | PLA | 7 g | Conferir a furação da carcaça |
| Espaçador do RobStride 00 | `espacador_rs00` | 36 × 36 × 9,5 | PETG | 10 g | Vai entre o flange e a alavanca; também confere a furação do flange |
| Alavanca do RobStride 00 | `alavanca_rs00` | 290 × 56 × 11 | PETG | 131 g | Parafusada no flange de saída |
| Suporte do RobStride 00 | `suporte_rs00` | 153 × 81 × 100 | PETG | 256 g | Chapa de 8,5 mm |

Impressão sugerida para a alavanca e os suportes: 5 paredes, preenchimento de 40% ou mais, camada de 0,2 mm. A massa real fica abaixo da maciça. O tempo de impressão sai do fatiador. Nenhuma peça foi fatiada ainda; se o fatiador pedir suporte em algum ponto, me avise.

Ordem recomendada: imprimir primeiro o gabarito e o espaçador de cada atuador (minutos cada), encostar no atuador e ver se todos os furos coincidem. Só depois imprimir o suporte e a alavanca. O ângulo dos furos e a posição dos pinos foram medidos no desenho do manual, não cotados nele.

## Parafusos e material de apoio

| Item | Qtd | Uso |
|---|---|---|
| M3 × 10, cabeça cilíndrica com sextavado interno | 8 | Carcaça do RobStride 06 no suporte |
| M4 × 25, com arruela | 6 | Alavanca e espaçador no flange do RobStride 06 |
| M3 × 8, cabeça cilíndrica com sextavado interno | 6 | Carcaça do RobStride 00 no suporte |
| M3 × 25, com arruela | 6 | Alavanca e espaçador no flange do RobStride 00 |
| Pino de 3 × 20 mm | 3 | Opcional, no flange do RobStride 00 |
| Pino de 4 × 20 mm | 3 | Opcional, no flange do RobStride 06; tira a folga entre a alavanca e o flange |
| Parafuso de madeira de 4,5 mm | 6 | Suporte na tábua |
| Tábua de 18 mm, cerca de 35 × 26 cm | 1 | Base |
| Grampo de marceneiro | 2 | Tábua na mesa |

O comprimento dos parafusos importa. Os furos dos atuadores são cegos. No RobStride 06: 8,5 mm nos M3 e 6 mm nos M4; a rosca usada é de 5,4 mm nos M3 e de 4,7 mm nos M4. No RobStride 00: 5 mm nos M3 do flange, com 4,0 mm de rosca usada. Parafuso mais comprido encosta no fundo do furo e pode danificar o atuador.

O manual do RobStride 00 não dá a profundidade dos furos M3 da carcaça. O suporte foi desenhado para o M3 × 8 pegar só 3,5 mm de rosca. Antes de apertar, meça a profundidade do furo com a haste do paquímetro: se der menos de 4 mm, me avise antes de montar.

## Montagem

1. Parafusar o suporte na tábua, com a frente da chapa rente à borda, e prender a tábua na borda da mesa com os grampos.
2. Encostar a face de saída do atuador na parte de trás da chapa e pôr os parafusos M3 pela frente. As cabeças ficam embutidas nos rebaixos.
3. Pôr o espaçador e a alavanca sobre o flange e apertar os seis parafusos com arruela (M4 no RobStride 06, M3 no RobStride 00).
4. Girar a alavanca à mão uma volta inteira antes de ligar, para ver que nada encosta.

## O que medir

Os critérios para passar de etapa estão na seção 12 da especificação:

- Torque: pelo menos 80% do pico de catálogo por 3 segundos.
- Temperatura: abaixo de 70 °C no torque nominal por 10 minutos.
- Posição: a mesma leitura depois de desligar e ligar.
- Comunicação: resposta a 250 Hz pelo driver em C#.
- Torque parado do RobStride 00: por quanto tempo ele segura 3,6, 5 e 7 N·m sem girar, preso no suporte de plástico. O manual dá sem limite, 110 s e 43 s, com dissipador de alumínio.
- Massa e medidas do atuador, na balança e no paquímetro.
- No RobStride 00: profundidade dos furos M3 da carcaça, quanto o plugue com o cabo passa da lateral (o modelo reserva 12 mm) e se o flange tem folga quando se força a alavanca de lado.
- Quantos conectores cada atuador tem. Os desenhos dos manuais mostram um só nos dois modelos; com um só, o cabo do robô precisa de uma derivação em cada atuador.
- Qual dos dois adaptadores CAN vai para o robô: o da RobStride ou o do tipo CANable.
- Consumo da fonte no torque de pico, que o manual não informa.
- Com que torque o primeiro suporte de teste quebra (peça ainda a desenhar).

## Programa de bancada

O programa fica em [`robo/src/Humanoide.Bancada`](../robo/README.md). Ele ainda não foi testado com um atuador de verdade; o que está e o que não está conferido está no README dele. Os comandos abaixo supõem o adaptador da RobStride na porta COM5 e o RobStride 06 no endereço 1.

Para gerar o executável, rode `dotnet build -c Release` na pasta `robo`; ele sai em `robo/src/Humanoide.Bancada/bin/Release/net11.0/bancada.exe`. Trocando `--serial COM5` por `--simulado`, todos os comandos rodam sem nada ligado.

Antes de tudo, use o programa do fabricante para dar um endereço diferente a cada atuador (por exemplo, 1 para o RobStride 06 e 2 para o RobStride 00).

| Medida | Comando |
|---|---|
| Quem está no barramento | `bancada --serial COM5 procurar` |
| Tensão, posição e temperatura, com o motor desligado | `bancada --serial COM5 estado --motores 1:rs06` |
| Posição depois de desligar e ligar | o comando `estado`, antes e depois |
| Comunicação a 250 Hz | `bancada --serial COM5 laco --motores 1:rs06 --segundos 60` |
| Torque de 80% do pico por 3 s (11,7 kg no último furo) | `bancada --serial COM5 segurar --motores 1:rs06 --torque-max 30 --kp 300 --kd 5 --segundos 3 --csv pico.csv --confirmo` |
| Temperatura no torque nominal por 10 minutos (4,5 kg) | `bancada --serial COM5 segurar --motores 1:rs06 --torque-max 13 --kp 300 --kd 5 --segundos 600 --temp-max 70 --csv nominal.csv --confirmo` |

Como o comando `segurar` funciona: com a alavanca apoiada na horizontal e o peso já pendurado, ele liga o motor e segura a posição em que a alavanca está. Tire o apoio depois que o motor ligar. O torque que o motor faz é o do peso, e o programa mostra o torque que o atuador diz estar fazendo, para comparar com a conta do peso.

- Se o limite de torque for menor que o do peso, a alavanca desce, e o programa desliga o motor quando a velocidade passa de 3 rad/s. Mantenha o apoio logo abaixo da alavanca.
- Comece sem peso, depois com 1 kg, e só então suba. A rigidez de 300 N·m/rad é um ponto de partida para o RobStride 06; para o RobStride 00, comece com 60.
- Para o RobStride 00 parado (3,6, 5 e 7 N·m), os pesos no último furo são 1,5, 2,0 e 2,9 kg.
- O comando `torque` aplica um torque fixo sem segurar posição. Só serve com a alavanca encostada num batente; solta, ela dispara e o programa corta.

## Segurança

- A alavanca com peso tem energia para machucar. Ninguém fica no plano em que ela gira, e os primeiros testes são sem peso e com limite baixo de corrente.
- Testes com frenagem forte só com a bateria ligada, não com fonte de bancada (seção 7.2 da especificação). Com a fonte, desça os pesos devagar.
- Primeira ligação de cada atuador com fusível de 5 A e o botão de emergência ao alcance da mão.
- No torque de pico a tensão calculada na raiz da alavanca é de 12 MPa, cerca de um quarto do que o PETG impresso aguenta. É conta de projeto, ainda sem ensaio.
