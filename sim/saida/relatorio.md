# Conferência do modelo do simulador

Gerado por `sim/conferir_modelo.py`. Não edite à mão.

Modelo: 21 corpos, 20 juntas com motor, MuJoCo 4.1.0. Referência do CAD de 2026-12-09; conferência de 2026-12-09.

## 1. Massa

Passou.

| Medida | Simulador | CAD | Diferença |
|---|---|---|---|
| Massa total | 16.766 kg | 16.766 kg | 0.00 g |

## 2. Centro de massa

Passou.

| Pose | Simulador | CAD | Diferença |
|---|---|---|---|
| Juntas em zero | (-5.9, -0.0, 491.1) mm | (-5.9, -0.0, 491.1) mm | 0.000 mm |
| Em pé, braços em repouso | (-4.7, -0.0, 491.3) mm | (-4.7, -0.0, 491.3) mm | 0.000 mm |

## 3. Eixos das juntas

Passou.

| Medida | Simulador | CAD |  |
|---|---|---|---|
| 20 juntas: pior posição e pior direção | 0.0000 mm e 0.0000° | 0 |  |

## 4. Poses de teste das pernas

Passou.

Posição do centro de cada sola no simulador contra a do CAD, com o tronco parado.

| Pose | Maior diferença nas solas | Passou | Nota |
|---|---|---|---|
| Coxa 100° para a frente | 0.000 mm | sim |  |
| Sentado: coxas 100° para a frente, joelhos a 120° | 0.000 mm | sim |  |
| Coxa 30° para trás | 0.000 mm | sim |  |
| Perna aberta 30° | 0.000 mm | sim |  |
| Peso numa perna só: uma fecha 20°, a outra abre 20° | 0.000 mm | sim |  |
| Giro de 30° para fora | 0.000 mm | sim |  |
| Giro de 30° para dentro, com a perna aberta 10° | 0.000 mm | sim |  |
| Joelho a 120° | 0.000 mm | sim |  |
| Pé 45° para cima, borda de fora 20° para cima | 0.000 mm | sim |  |
| Perna aberta 20°, pé 45° para cima, borda de dentro 20° para cima | 0.000 mm | sim |  |
| Pé 35° para baixo, borda de fora 20° para cima | 0.000 mm | sim |  |
| Perna aberta 20°, pé 35° para baixo, borda de dentro 20° para cima | 0.000 mm | sim |  |
| Balanço para o lado: as duas pernas inclinadas 20°, pés planos no chão | 0.000 mm | sim |  |
| Agachado: coxas 75° à frente, joelhos a 120°, pés 45° para cima | 0.000 mm | sim |  |
| Passo largo: uma perna 40° à frente com joelho a 30°, a outra 30° para trás | 0.000 mm | sim |  |
| Passo para o lado virando: abre 20°, coxa 60° à frente, giro 20° para fora, joelho a 90° | 0.000 mm | sim |  |
| Perna aberta 30°, 30° para trás, giro 30° para fora | 0.000 mm | sim |  |
| Perna aberta 30°, coxa 100° à frente, giro 30° para dentro, joelho a 60° | 0.000 mm | sim |  |

## 5. Em pé por 10 s

Passou.

Pose de partida, com cada junta presa na posição pela rigidez do atuador e sem controle de equilíbrio. Passa se o robô fica em pé com a rigidez de teste, 5x a de partida. Com a rigidez de partida ele cai, e isso é esperado: o joelho cede sob o peso, o tronco vai para trás e nada corrige. No robô quem corrige é a rede.

| Rigidez | Resultado | Maior inclinação | Tronco desceu | Centro de massa, à frente do tornozelo |
|---|---|---|---|---|
| 1x (partida) | cai em 0.65 s |  |  |  |
| 2x | cai em 0.91 s |  |  |  |
| 3x | fica em pé | 6.0° | 4.1 mm | -27.0 mm |
| 5x (teste) | fica em pé | 2.2° | 1.6 mm | -6.3 mm |

## 6. Torques parados

**Não passou.**

Peso das massas do modelo em volta do eixo da junta, contra `spec/dimensionamento.py`. Tolerância de 15%.

| Caso | Simulador | Conta de mão | Diferença | Passou | Nota |
|---|---|---|---|---|---|
| Joelho, nas duas pernas, joelhos a 30° | 3.54 N·m | 3.39 N·m | +5% | sim | no teste em pé, com a pose já cedida: 4.14 N·m |
| Quadril de lado, apoio em uma perna | 8.37 N·m | 6.54 N·m | +28% | NÃO |  |
| Ombro, braço na horizontal com 300 g | 2.97 N·m | 3.00 N·m | -1% | sim |  |

## Torque de cada junta no fim do teste em pé, com a rigidez de 5x

| Junta | Torque (N·m) |
|---|---|
| quadril_lado_e | +0.03 |
| quadril_frente_e | -0.67 |
| quadril_giro_e | +0.01 |
| joelho_e | -4.14 |
| tornozelo_lado_e | -0.08 |
| tornozelo_frente_e | -0.55 |
| quadril_lado_d | +0.03 |
| quadril_frente_d | -0.67 |
| quadril_giro_d | +0.01 |
| joelho_d | -4.14 |
| tornozelo_lado_d | -0.08 |
| tornozelo_frente_d | -0.55 |
| ombro_frente_e | -0.07 |
| ombro_lado_e | +0.20 |
| braco_giro_e | +0.01 |
| cotovelo_e | +0.10 |
| ombro_frente_d | -0.07 |
| ombro_lado_d | +0.20 |
| braco_giro_d | +0.01 |
| cotovelo_d | +0.10 |
