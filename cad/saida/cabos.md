# Cabos do braço

Gerado por `cad/cabos.py`. Vale para o braço esquerdo; o direito é espelhado. O que está aqui é o caminho desenhado e conferido no modelo. Nada foi montado: fio de verdade tem rigidez, e só o teste com as peças impressas mostra se ele se acomoda como no desenho.

## Fios

- Fios soltos de silicone, e não um cabo com capa: lado a lado eles passam em frestas em que um cabo redondo não passa.
- Energia e CAN: 4 fios 20 AWG, 1,8 mm cada (estimativa).
- Servos do punho e da mão: 3 fios 26 AWG, 1,3 mm cada (estimativa).
- Os sete lado a lado medem 11,1 mm; em duas camadas, 7,2 x 3,1 mm; juntos e redondos, com malha, cerca de 6,5 mm.
- A bitola de 20 AWG para a energia é uma escolha a conferir com a corrente dos três atuadores do braço, que os manuais não dão por atuador.

## Frente do ombro: espiral no colar

- Caixa: do cubo de 36 mm até a parede de dentro do anel, de 63 mm, com 12,5 mm de fundura para 11,1 mm de fita.
- Fita: 382 mm dentro do colar, para 240° de curso. Enrolada no cubo ela dá 2,89 voltas e chega ao raio de 24,1 mm; encostada na parede dá 2,07 e chega ao raio de 27,1 mm. Sobram 54° além do curso.
- Menor raio de curva: 18 mm, no cubo.
- A fita entra no colar por um rasgo no disco do ombro, vinda de dentro do peito, e sai por um rasgo na aba, encostada no cubo. Nos dois rasgos ela muda de direção com uma dobra a 45°, como um cabo chato.

## Trechos, com as juntas em zero

| Trecho | Vai com | Comprimento | Atravessa alguma peça? |
|---|---|---|---|
| Peito ao colar (fita) | peito | 22 mm | não |
| Espiral do colar (fita) | suporte do ombro | 382 mm | não |
| Suporte do ombro: da aba à lingueta | suporte do ombro | 32 mm | não |
| Derivação do atuador lateral do ombro | suporte do ombro | 10 mm | não |
| Solto, lado do ombro | braço | 43 mm | não |
| Braço: por cima do atuador de giro | braço | 39 mm | não |
| Derivação do atuador de giro | braço | 27 mm | não |
| Braço: descida ao lado do atuador de giro (fios lado a lado) | braço | 60 mm | não |
| Solto, giro do braço | garfo do cotovelo | 39 mm | não |
| Garfo: entrada da canaleta | garfo do cotovelo | 6 mm | não |
| Garfo: canaleta, até a saída do cabo do cotovelo | garfo do cotovelo | 19 mm | não |
| Derivação do atuador do cotovelo | garfo do cotovelo | 34 mm | não |
| Garfo: cabo dos servos, por trás do cotovelo | garfo do cotovelo | 31 mm | não |
| Solto, cotovelo (esticado) | antebraço | 75 mm | não |

## Trechos presos, com as juntas no curso

Cada trecho preso foi girado junto com a peça dele, uma junta de cada vez, em quatro pontos do curso, e conferido contra as peças do outro lado da junta.

Nenhum encosta em peça nenhuma.

## Trechos soltos, ao longo do curso da junta

O trecho é conferido esticado, que é como ele fica nas pontas do curso. No meio do curso ele sobra e faz uma barriga, que o modelo não desenha.

| Junta | Curso | Esticado: menor e maior | Cortar com | Sobra no repouso | Sobra máxima | Atravessa alguma peça? |
|---|---|---|---|---|---|---|
| Ombro, lado | 2° a 110° | 42 e 68 mm | 71 mm | 29 mm | 29 mm | não |
| Braço, giro | -90° a 90° | 38 e 39 mm | 41 mm | 2 mm | 3 mm | não |
| Cotovelo | 0° a 120° | 75 e 133 mm | 138 mm | 60 mm | 63 mm | não |

## Cabos e cascas

A casca é tratada como uma parede de 1 mm por dentro do contorno de fora. Cada trecho foi conferido contra a casca da própria peça e contra a da peça vizinha, esta com a junta em sete pontos do curso. Onde a casca tem uma abertura, não há parede. As pontas de cada casca ficam de fora: na prévia elas são volumes fechados, e de verdade são abertas para a peça vizinha. É pela ponta de cima do antebraço que o cabo dos servos entra nele.

Nenhum trecho entra na parede de nenhuma casca.

## Pontos apertados

- **Descida ao lado do atuador de giro**: do lado do tronco, entre o atuador e a casca do braço, os fios descem lado a lado. Folga em cada ponto da largura (posição, folga): -5,6 mm, 2,8 mm; -3,3 mm, 2,5 mm; -1,1 mm, 2,3 mm; 1,1 mm, 2,2 mm; 3,3 mm, 2,2 mm; 5,6 mm, 2,4 mm. O fio grosso tem 1,8 mm e o fino, 1,3 mm: os finos vão no meio, onde a folga é menor.
- **Giro do braço**: embaixo do cubo do garfo os fios passam deitados, com 3,1 mm de altura, entre o atuador do cotovelo, que chega a 593,5 mm de altura, e o fundo do cubo, a 602,0 mm. Do lado do tronco eles sobem até o rasgo do piso por cima da reserva do plugue do cotovelo.
- **Plugue do cotovelo**: aponta 36° para trás a partir de cima. Reto para cima ele ficaria no caminho dos fios do giro; mais para trás, a reserva de 12 mm para o plugue e a curva do cabo sai da cotoveleira. Nesta direção ela cabe inteira, sem sobra: a medir com o atuador na mão.
- **Canaleta da cunha**: curva de 7 mm de raio no meio, fixa, para os fios soltos.

