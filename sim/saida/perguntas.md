# Perguntas do projeto respondidas com o simulador

Gerado por `sim/perguntas_do_projeto.py`. Não edite à mão.

Modelo de 16.77 kg, centro de massa a 491 mm do chão em pé. MuJoCo 4.1.0, 2026-12-09.

As contas são paradas, de peso e geometria. Os empurrões são com o robô em pé na pose de partida, preso pela rigidez de teste (5x a de partida) e sem controle de equilíbrio. Nada aqui vem de o robô andar.

## 1. Equilíbrio de lado

Medidas com os sapatos. O limite sem dar passo é a velocidade de lado da qual um corpo rígido desta altura ainda volta, se o apoio for até a borda do pé.

| Distância entre as pernas | Largura da base | Vão entre os sapatos | Inclinação de lado até tombar | Limite sem dar passo |
|---|---|---|---|---|
| 100 mm (projeto) | 205 mm | 21 mm | 11.8° | 0.46 m/s |
| 120 mm | 225 mm | 41 mm | 12.9° | 0.50 m/s |

Empurrão que o robô aguenta sem cair, dado como uma velocidade aplicada de repente ao corpo todo, e o apoio em uma perna: quanto as pernas inclinam para o peso ficar sobre o meio de um pé, o menor vão entre as caixas de colisão das duas pernas nessa pose, com o outro pé fora do chão, e o torque no quadril de lado, com a pelve nivelada.

| Distância entre as pernas | Empurrão de lado | Empurrão para a frente | Empurrão para trás | Inclinação das pernas | Menor vão entre as pernas | Quadril de lado |
|---|---|---|---|---|---|---|
| 100 mm (projeto) | 0.46 m/s | 0.34 m/s | 0.23 m/s | 9.6° | 14 mm | 9.8 N·m |
| 120 mm | 0.50 m/s | 0.34 m/s | 0.23 m/s | 11.3° | 33 mm | 11.7 N·m |

Balanço do centro de massa de um lado para o outro ao andar, pelo modelo do pêndulo invertido, com cada pé pisando onde ele fica em pé:

| Ritmo | Tempo de cada passo | Balanço de lado |
|---|---|---|
| 2.5 passos por segundo | 0.40 s | ±17 mm |
| 3 passos por segundo | 0.33 s | ±13 mm |

## 2. Agachar, sentar e o limite do quadril

Poses paradas nas duas pernas, com os pés planos e o centro de massa 20 mm à frente do tornozelo. O tornozelo dobra na proporção do joelho. O robô não tem junta na cintura: para o peso ficar sobre os pés, o tronco inclina dobrando o quadril. Torques por perna.

As três últimas colunas medem o limite do quadril. O giro que sobra é quanto do giro da coxa ainda vira o pé. As outras duas são a velocidade da junta mais exigida para girar o pé a 1 rad/s em volta da vertical e para deslocar a pelve de lado a 0,1 m/s, com o pé plantado.

| Joelho | Quadril para a frente | Tornozelo para cima | Tronco para a frente | Altura do quadril | Torque no joelho | Torque no quadril | Giro que sobra | Para girar o pé | Para ir de lado |
|---|---|---|---|---|---|---|---|---|---|
| 30° | 39° | 11° | 20° | 441 mm | 1.2 N·m | 2.7 N·m | 78% | 1.2 rad/s | 0.26 rad/s |
| 60° | 63° | 22° | 26° | 399 mm | 3.9 N·m | 3.5 N·m | 45% | 1.9 rad/s | 0.31 rad/s |
| 75° | 74° | 28° | 27° | 369 mm | 5.1 N·m | 3.7 N·m | 28% | 3.3 rad/s | 0.34 rad/s |
| 90° | 83° | 34° | 27° | 333 mm | 6.4 N·m | 3.8 N·m | 12% | 12.6 rad/s | 0.66 rad/s |
| 105° | 92° | 39° | 26° | 293 mm | 7.5 N·m | 3.6 N·m | 3% | 6.8 rad/s | 0.97 rad/s |
| 120° | 98° | 45° | 23° | 250 mm | 8.5 N·m | 3.2 N·m | 14% | 2.7 rad/s | 0.93 rad/s |

O movimento simulado: 3 s descendo, 2 s parado no fundo e 3 s subindo, passando pelas poses da tabela acima, com a rigidez de teste (5x a de partida) e sem controle de equilíbrio. Torques de pico por perna. O pé vai de 54 mm atrás a 114 mm à frente do tornozelo.

| Joelho no fundo | Resultado | Joelho | Quadril | Tornozelo | Maior erro do joelho | Centro de massa, à frente do tornozelo |
|---|---|---|---|---|---|---|
| 60° | desce e sobe sem cair | 4.0 N·m | 4.1 N·m | 3.4 N·m | 1.2° | +20 a +36 mm |
| 90° | desce e sobe sem cair | 6.9 N·m | 4.3 N·m | 3.4 N·m | 2.0° | +20 a +36 mm |
| 120° | desce e sobe sem cair | 9.9 N·m | 4.2 N·m | 3.4 N·m | 3.0° | +18 a +36 mm |

Sentado, com o peso no assento, o tronco reto, os joelhos a 90° e os pés planos no chão. A coxa a 90° é a coxa na horizontal.

| Coxa para a frente | Giro que sobra | Para girar o pé | Para ir de lado |
|---|---|---|---|
| 60° | 50% | 4.5 rad/s | 0.66 rad/s |
| 75° | 26% | 7.6 rad/s | 0.66 rad/s |
| 85° | 9% | 20.0 rad/s | 0.66 rad/s |
| 90° | 0% | não consegue | 0.43 rad/s |

## 3. Esforço de lado no atuador de giro do quadril

O peso todo do robô sobre um pé, parado. A flexão é o momento que entorta o eixo de saída do atuador de giro, que fica dentro da coxa. As colunas "no passo" multiplicam pelo fator 2 que a especificação usa para o impacto do passo.

| Caso | Flexão, parado | Flexão, no passo | Força ao longo do eixo, parado | Força ao longo do eixo, no passo | Torque em volta do eixo |
|---|---|---|---|---|---|
| Perna na vertical, joelhos a 30°, apoio no meio do pé | 3.9 N·m | 7.7 N·m | 139 N | 279 N | 0.3 N·m |
| Equilibrado em uma perna, pernas inclinadas 9.6° | 5.4 N·m | 10.7 N·m | 142 N | 284 N | 0.0 N·m |
| O mesmo, apoio na borda de dentro do pé | 12.9 N·m | 25.8 N·m | 142 N | 284 N | 0.0 N·m |
| O mesmo, apoio na borda de fora do pé | 2.2 N·m | 4.4 N·m | 142 N | 284 N | 0.0 N·m |
| O mesmo, apoio na ponta do pé | 19.2 N·m | 38.3 N·m | 142 N | 284 N | 3.1 N·m |
