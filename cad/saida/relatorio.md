# Relatório de conferência do CAD

Gerado por `cad/gerar.py`. Não edite à mão.

## Robô inteiro (esqueleto de layout)

| Medida | Modelo | Especificação |
|---|---|---|
| Altura total (mm) | 900 | 900 |
| Largura total, braços em repouso (mm) | 395 | — |
| Profundidade total (mm) | 201 | — |
| Mais para trás / mais para a frente (mm) | -91 / 110 | — |
| Massa total (kg) | 16.77 | 16.77 |

### Centro de massa, em pé

| Eixo | Posição (mm) | Referência |
|---|---|---|
| X (frente) | -5 | apoio dos pés vai de -50 a +110; centro em +30 |
| Y (lado) | -0 | 0 = simétrico |
| Z (altura) | 491 | 55% da altura |

### Interferência entre atuadores, bateria e computador

Nenhuma, entre 24 componentes testados par a par, em pé.

### Espaço para os plugues dos atuadores

Livre para os 20 plugues, em pé. O conector do RobStride 00 fica na lateral, perto do fundo, e o do RobStride 06, na parede da tampa de trás: nos dois o plugue entra de lado. O modelo reserva 12 mm para o plugue e a curva do cabo (estimativa, a medir com o cabo na mão).

Livre também para os plugues dos 6 servos pequenos. Os dois conectores do STS3215 ficam lado a lado na tampa de baixo; pelo modelo do fabricante a face deles fica 7 mm para dentro do ressalto da tampa. O modelo reserva 2,6 mm além do ressalto para o plugue e a curva dos fios (estimativa, a medir com o cabo na mão): nos dois conectores dos servos do punho e do giro do pescoço, e em um só dos servos dos dedos e da inclinação da cabeça, que são os últimos da linha.

### Interferência entre chapas de estrutura e atuadores

Nenhuma, na pose neutra. O teste não cobre os servos pequenos.

### Pernas com as juntas dobradas

Colisão entre peças de elos diferentes da perna, e da perna com a pelve, o tronco e a outra perna. Onde a pose não fala da outra perna, ela está parada, em pé. Os braços ficam de fora.

| Pose | Resultado |
|---|---|
| Coxa 100° para a frente | livre |
| Sentado: coxas 100° para a frente, joelhos a 120° | livre |
| Coxa 30° para trás | livre |
| Perna aberta 30° | livre |
| Peso numa perna só: uma fecha 20°, a outra abre 20° | livre |
| Giro de 30° para fora | livre |
| Giro de 30° para dentro, com a perna aberta 10° | livre |
| Joelho a 120° | livre |
| Pé 45° para cima, borda de fora 20° para cima | livre |
| Perna aberta 20°, pé 45° para cima, borda de dentro 20° para cima | livre |
| Pé 35° para baixo, borda de fora 20° para cima | livre |
| Perna aberta 20°, pé 35° para baixo, borda de dentro 20° para cima | livre |
| Balanço para o lado: as duas pernas inclinadas 20°, pés planos no chão | livre |
| Agachado: coxas 75° à frente, joelhos a 120°, pés 45° para cima | livre |
| Passo largo: uma perna 40° à frente com joelho a 30°, a outra 30° para trás | livre |
| Passo para o lado virando: abre 20°, coxa 60° à frente, giro 20° para fora, joelho a 90° | livre |
| Perna aberta 30°, 30° para trás, giro 30° para fora | livre |
| Perna aberta 30°, coxa 100° à frente, giro 30° para dentro, joelho a 60° | livre |

Com a outra perna parada em pé, uma perna fecha 2° antes de encostar nela. Com os dois pés no chão, lado a lado, uma perna gira 29° para dentro antes de a ponta do pé encostar no outro pé. Com a perna na vertical, a borda de dentro do pé sobe menos que o limite da junta, porque a sola vai para cima do outro pé: o ângulo livre, com os sapatos, está em carenagem-poses.md.

### Braços

Pendurado reto, o braço não encosta em nada do esqueleto; o repouso do modelo é 6° de abertura do ombro, como na imagem de referência.

Em repouso, nenhuma colisão dos braços com o tronco, a pelve e as pernas.

### Chapas de estrutura de um lado do corpo

Massa se impressas maciças em PA-CF. A estimativa da especificação inclui também a carenagem, que ainda não foi modelada.

| Conjunto | Peças | Chapas maciças (g) | Estimativa da especificação (g) |
|---|---|---|---|
| Quadril e coxa | 3 | 515 | 650 |
| Canela e tornozelo | 4 | 214 | 300 |
| Pé | 3 | 188 | 200 |
| Ombro e braço | 3 | 297 | 370 |
| Antebraço | 2 | 150 | 155 |
| Garra | 5 | 103 | 105 |

## Bancada de teste

| Peça | Tamanho (mm) | Massa maciça em PETG (g) | Cabe na K2 Plus |
|---|---|---|---|
| gabarito_rs06 | 92 × 92 × 3 | 17 | sim |
| espacador_rs06 | 36 × 36 × 8 | 9 | sim |
| alavanca_rs06 | 290 × 56 × 11 | 131 | sim |
| suporte_rs06 | 184 × 100 × 112 | 359 | sim |
| gabarito_rs00 | 61 × 61 × 3 | 7 | sim |
| espacador_rs00 | 36 × 36 × 10 | 10 | sim |
| alavanca_rs00 | 290 × 56 × 11 | 131 | sim |
| suporte_rs00 | 153 × 100 × 81 | 256 | sim |

### Parafusos e cargas

| Atuador | Chapa (mm) | Rosca usada na carcaça (mm) | Rosca usada no flange (mm) | Peso a 250 mm, torque nominal (kg) | Peso a 250 mm, torque de pico (kg) | Tensão na alavanca no pico (MPa) |
|---|---|---|---|---|---|---|
| RobStride 06 | 8 | M3 × 10: 5.4 de 8.5 | M4 × 25: 4.7 de 6.0 | 4.5 | 14.7 | 12 |
| RobStride 00 | 8 | M3 × 8: 3.5 de 5.0 | M3 × 25: 4.0 de 5.0 | 2.0 | 5.7 | 5 |
