# Simulador e treino da caminhada

Versão 0.7, 9 de dezembro de 2026. Acompanha a [especificação](01-especificacao.md) e detalha a seção 8.2 dela.

Na versão 0.7 a tarefa de caminhada foi escrita e ensaiada no mjlab, sem treinar (seção 5.10). Na versão 0.6 o limite do quadril com a coxa na horizontal ficou aceito (seção 4.1). Na versão 0.5 a etapa S2 foi feita: o modelo respondeu as três perguntas do projeto que não pedem treino. As respostas estão na seção 4.1. Na versão 0.4 a etapa S1 tinha sido feita: o modelo do simulador existe e foi conferido contra o CAD (seção 3.9). As cinco decisões da seção 2 foram aprovadas nas versões 0.2 e 0.3.

Das cinco etapas da seção 8, a S1 e a S2 foram feitas, e a S3 está preparada até onde dá sem alugar máquina. Nenhum treino foi feito. Os números marcados como "ponto de partida" são estimativas minhas ou valores copiados de robôs parecidos, para ajustar nos primeiros treinos.

## 1. Resumo

O caminho tem quatro partes:

1. **Modelo**: um programa lê o CAD e escreve o robô no formato do MuJoCo, com as massas, as juntas e os limites.
2. **Conferência do projeto**: antes de treinar, o simulador responde perguntas que a especificação deixou em aberto, como se o robô se equilibra de lado com as pernas a 100 mm.
3. **Treino**: milhares de cópias do robô aprendem a andar ao mesmo tempo, numa placa de vídeo alugada. O resultado é uma rede neural num arquivo ONNX.
4. **Entrega ao C#**: o programa do robô carrega esse arquivo, e um teste prova que ele faz andar o robô simulado antes de existir robô de verdade.

As partes 1 e 2 não dependem de nenhuma peça comprada. Elas podem ser feitas antes de encomendar os outros 18 atuadores, e é nessa hora que valem mais: se a simulação mostrar que as pernas precisam ficar mais afastadas, muda só o CAD.

Palavras usadas daqui em diante:

- **Rede**: a rede neural que decide, 50 vezes por segundo, para onde cada junta das pernas deve ir.
- **Recompensa**: a nota que o treino dá a cada instante. A rede é ajustada para somar a maior nota possível.
- **Variação**: mudar de propósito, em cada cópia do robô, o peso, o atrito e outros valores, para a rede não depender de um número que no robô real será outro.

## 2. Decisões

São cinco escolhas que mudam o trabalho. Todas foram aprovadas em 9 de dezembro de 2026.

| # | Decisão | Escolha | Por quê | Situação |
|---|---|---|---|---|
| 1 | Ferramenta de treino | **mjlab**, no lugar do MuJoCo Playground que a especificação cita | O Playground foi reescrito em 2026 e a versão atual não traz mais a tarefa de andar para humanoide (seção 5.1) | Aprovada |
| 2 | Juntas que a rede comanda | Só as 12 das pernas na primeira versão; os braços ficam parados em repouso | É o caso mais simples que já anda. Os braços entram depois | Aprovada |
| 3 | Velocidade do corpo como entrada da rede | Não dar | O robô não tem sensor que meça isso (seção 5.3) | Aprovada |
| 4 | Velocidades pedidas no primeiro treino | Até 0,5 m/s para a frente, 0,3 para trás, 0,2 de lado e 1 rad/s girando | Começo modesto para um robô de 90 cm com tornozelo no limite (seção 5.2) | Aprovada |
| 5 | Pastas novas no repositório | `sim/` para o modelo e `treino/` para o treino | Seguem o padrão de `cad/`, `spec/` e `robo/` | Aprovada |

Com a decisão 1 aprovada, a seção 8.2 da especificação precisa trocar "MuJoCo Playground" por "mjlab". Ela ainda não foi alterada.

## 3. Modelo do simulador

### 3.1 De onde ele sai

Um programa novo, `cad/exportar_mujoco.py`, monta o robô com o mesmo código que gera o esqueleto ([`cad/humanoide/esqueleto.py`](../cad/humanoide/esqueleto.py)) e escreve o modelo. O modelo nunca é editado à mão: mudou o CAD, roda o programa de novo.

O CAD já tem quase tudo o que o simulador pede:

| O que o simulador precisa | Onde está no CAD hoje |
|---|---|
| Em que parte do corpo fica cada peça | Cada peça tem o membro e o número de juntas entre ela e o tronco |
| Posição e direção de cada eixo | Tabelas `JUNTAS_PERNA` e `JUNTAS_BRACO` |
| Massa de cada peça | Atuadores com a massa do manual; o resto repartido por volume a partir de [`spec/dimensionamento.py`](../spec/dimensionamento.py) |
| Forma de cada peça | O sólido de cada uma |
| Limites de movimento | Só na tabela da seção 4 da especificação e nas poses de teste. O programa novo passa a ter a tabela num lugar só |

### 3.2 Corpos e juntas

As peças que não se mexem uma em relação à outra viram um corpo só. O modelo fica com 21 corpos e 20 juntas com motor:

| Parte | Corpos | Juntas com motor |
|---|---|---|
| Tronco, com pelve, cintura, peito, bateria, mini PC, pescoço e cabeça | 1 | Nenhuma |
| Cada perna | 6 | Quadril de lado, quadril da frente, giro, joelho, tornozelo de lado e tornozelo da frente |
| Cada braço, com o antebraço, o punho e a mão numa peça só | 4 | Ombro da frente, ombro de lado, giro do braço e cotovelo |

O que fica travado nesta versão: o giro dos dois punhos, as duas mãos e as duas juntas do pescoço. O peso deles entra na conta, mas eles não se mexem. São os seis servos pequenos, que não influem na caminhada.

O tornozelo de lado é movido por uma manivela e uma biela que formam um paralelogramo: o pé inclina o mesmo ângulo que o atuador gira. No simulador isso vira uma junta simples no pino, a 103 mm do chão, com o motor ligado direto nela. A manivela e a biela entram como peso da canela. A folga das rótulas, cerca de 0,6° no pé, entra como variação (seção 5.6).

Convenções, iguais às do CAD:

- **Eixos**: X para a frente, Y para a esquerda, Z para cima. No simulador as medidas vão em metros e radianos.
- **Sentido dos ângulos**: o mesmo ângulo dá o mesmo movimento nas duas pernas e nos dois braços. Para isso os eixos X e Z do lado direito são invertidos, como o CAD já faz.
- **Zero**: robô em pé, pernas retas e braços pendurados retos.

Limites das pernas no modelo, em graus, no sentido que o CAD usa:

| Junta | Mínimo | Máximo | Sentido positivo |
|---|---|---|---|
| Quadril, lado | −20 | 30 | Perna para fora |
| Quadril, frente | −100 | 30 | Coxa para trás |
| Quadril, giro | −30 | 30 | Ponta do pé para fora |
| Joelho | 0 | 120 | Dobrar |
| Tornozelo, lado | −20 | 20 | Borda de fora do pé para cima |
| Tornozelo, frente | −45 | 35 | Ponta do pé para baixo |

Os braços usam os limites da seção 4 da especificação.

### 3.3 Massa e inércia

Para cada corpo o programa soma a massa das peças, acha o centro de massa e calcula a inércia a partir do sólido de cada peça, supondo a massa espalhada por igual dentro dela.

O que isso tem de impreciso:

- **Massas estimadas**: fora os atuadores, as massas são estimativas de projeto. Elas mudam quando as peças forem impressas e pesadas.
- **Peças ocas**: uma peça impressa tem parede e preenchimento, e o modelo a trata como maciça e mais leve por igual. O total fica certo; a distribuição dentro da peça, não.
- **Cabos e parafusos**: os 0,5 kg deles são repartidos pelo corpo, sem posição exata.

Por isso o treino varia as massas em 10% para mais e para menos (seção 5.6), e o programa é rodado de novo a cada peça pesada.

### 3.4 Atuadores

No robô, cada RobStride recebe num comando só a posição desejada, a velocidade, a rigidez, o amortecimento e um torque extra, e faz a conta lá dentro. No simulador cada junta ganha um motor que faz a mesma conta: torque = rigidez × (posição pedida − posição real) − amortecimento × velocidade, cortado no limite de torque.

| | RobStride 06 | RobStride 00 | De onde vem |
|---|---|---|---|
| Juntas | Quadril de lado, quadril da frente e joelho | Giro do quadril, tornozelos e braços | Especificação, seção 4 |
| Torque máximo | 36 N·m | 14 N·m | Manual |
| Velocidade máxima a 36 V | 38 rad/s | 25 rad/s | Especificação, seção 5.1 |
| Rigidez | 40 N·m/rad | 20 N·m/rad | Ponto de partida |
| Amortecimento | 1,5 N·m·s/rad | 1,0 N·m·s/rad | Ponto de partida |
| Inércia do rotor vista na saída | A descobrir; o modelo usa 0,0076 kg·m² | A descobrir; o modelo usa 0,0056 kg·m² | Manual, fabricante ou bancada. Os valores provisórios são do Berkeley Humanoid no Playground |
| Atrito interno | A descobrir; o modelo usa 0,3 N·m | A descobrir; o modelo usa 0,3 N·m | Bancada. Provisório, da mesma origem |
| Queda do torque com a velocidade | A descobrir | A descobrir | Curva do manual ou bancada |
| Atraso entre o comando e a resposta | A descobrir | A descobrir | Bancada; o programa de teste já mede |

A rigidez e o amortecimento são da mesma ordem dos que o MuJoCo Playground usa no Berkeley Humanoid, que tem porte parecido (35 N·m/rad e 1,5 N·m·s/rad). O mjlab calcula esses dois valores a partir da inércia do rotor, para a junta responder em 10 Hz; quando a inércia for conhecida, a conta é refeita.

Os quatro valores "a descobrir" são a maior fonte de diferença entre o simulador e o robô. Até a bancada medir, o treino usa valores de robôs parecidos com variação larga (seção 5.6). A seção 7 lista o que a bancada precisa medir.

### 3.5 Contato e colisão

- **Pés no chão**: cada sola é uma caixa com as medidas do sapato. Atrito de 0,8, o mesmo da conta de torque, variado no treino.
- **Uma perna contra a outra**: os pés ficam a 21 mm um do outro com os sapatos, e a especificação diz que o software tem de evitar os encontros. Por isso cada um dos seis corpos de cada perna tem uma caixa de colisão, que só encosta nas caixas da outra perna, e o treino desconta nota quando elas se tocam.
- **Braços**: ficam em repouso e sem colisão com as pernas nesta versão.
- **Resto do corpo**: sem colisão com o chão. O episódio acaba quando o robô inclina mais de 70°.

Cada caixa é a menor caixa em que cabe tudo o que o corpo tem, com a carenagem e o sapato, medida com as juntas em zero. Ela é maior que a peça nos cantos, então acusa toque um pouco antes do robô real. A malha detalhada serve só para desenhar o robô na tela.

### 3.6 Sensores

O simulador entrega só o que o robô real terá:

| Sensor no robô | O que entra na rede |
|---|---|
| Central inercial BNO085, na pelve | Velocidade de giro do corpo e direção da gravidade |
| Encoders dos atuadores | Posição e velocidade de cada junta |

O robô não tem sensor de contato nos pés nem sensor de velocidade. No treino esses dados existem, mas vão só para a parte que dá a nota, que não vai para o robô (seção 5.3).

### 3.7 Arquivos

| Arquivo | O que é |
|---|---|
| `cad/exportar_mujoco.py` | O programa que gera tudo o que está em `sim/modelo`. Leva cerca de 2 minutos e meio |
| `sim/modelo/humanoide.xml` | O robô no formato do MuJoCo |
| `sim/modelo/cena.xml` | O robô sobre um piso, para abrir no visualizador |
| `sim/modelo/malhas/` | 32 malhas simplificadas, uma por corpo e por cor, para desenhar. O lado direito usa as do esquerdo, espelhadas. Somam 2,8 MB |
| `sim/modelo/juntas.json` | Nome, ordem, limites, atuador, rigidez e amortecimento de cada junta. É a lista que o treino e o programa em C# leem, para os dois usarem a mesma ordem |
| `sim/modelo/referencia_cad.json` | O que o CAD calcula com as próprias funções: massa, centro de massa, eixos e posição das solas nas poses de teste |
| `sim/conferir_modelo.py` | Os testes da seção 3.8 |
| `sim/saida/relatorio.md` | Resultado dos testes, gerado |
| `sim/perguntas_do_projeto.py` | As contas e simulações da etapa S2 (seção 4.1). Leva cerca de 1 minuto |
| `sim/saida/perguntas.md` | Resultado delas, gerado |
| `sim/requirements.txt` | A versão do MuJoCo usada |

Para gerar, conferir e ver, na raiz do repositório:

```powershell
.venv\Scripts\python cad\exportar_mujoco.py
```

```powershell
.venv\Scripts\python sim\conferir_modelo.py
```

```powershell
.venv\Scripts\python sim\perguntas_do_projeto.py
```

```powershell
.venv\Scripts\python -m mujoco.viewer --mjcf sim\modelo\cena.xml
```

### 3.8 Como saber que o modelo está certo

O modelo passa quando:

- **Massa**: o total bate com o do CAD (16,77 kg) com diferença menor que 1 g.
- **Centro de massa**: em pé, fica a menos de 1 mm do que o CAD calcula (5 mm atrás do tornozelo, 491 mm de altura).
- **Eixos**: a posição e a direção das 20 juntas são as do CAD.
- **Poses**: nas 18 poses de teste das pernas, a posição do centro de cada sola bate com a do CAD em menos de 1 mm.
- **Em pé**: com as juntas presas na pose de partida (seção 5.4) pela rigidez de teste, o robô fica em pé por 10 segundos sem cair. A rigidez de teste é 5 vezes a de partida: 200 e 100 N·m/rad, dentro do que os atuadores aceitam.
- **Torques parados**: o simulador reproduz a conta de mão da especificação com diferença de até 15%. Três casos: joelho com o robô nas duas pernas e os joelhos a 30° (3,4 N·m), quadril de lado no apoio em uma perna (6,6 N·m) e ombro com 300 g na mão e o braço na horizontal (3,0 N·m).

Os valores entre parênteses são os de hoje, com o CAD da versão 0.25 da especificação. O teste não guarda esses números: ele lê a massa, o centro de massa e os eixos do CAD, e os torques de `spec/dimensionamento.py`, na hora em que roda. Assim ele continua valendo quando o CAD mudar.

O último teste serve para os dois lados: se der diferença grande, ou o modelo está errado ou a conta de mão está.

O teste em pé mudou na versão 0.4. Até a 0.3 ele pedia que o robô ficasse em pé com a rigidez de partida, e isso não acontece: o motivo está na seção 3.9. O teste serve para ver se o modelo, o contato com o chão e os motores funcionam juntos, e a rigidez de teste basta para isso.

### 3.9 Resultado da etapa S1

Feita em 9 de dezembro de 2026, com o CAD da versão 0.25 da especificação e o MuJoCo 4.1.0. O relatório completo está em [`sim/saida/relatorio.md`](../sim/saida/relatorio.md).

![O modelo no simulador, na pose de partida: de frente, de lado e as caixas de colisão das pernas](imagens/simulador.png)

| Teste | Resultado |
|---|---|
| Massa | Passou: 16,766 kg, igual ao CAD |
| Centro de massa | Passou: diferença menor que 0,001 mm, com as juntas em zero e em pé |
| Eixos das 20 juntas | Passou: posição e direção iguais às do CAD |
| 18 poses das pernas | Passou: diferença menor que 0,001 mm no centro das solas |
| Em pé por 10 s, com a rigidez de teste | Passou: o tronco inclina 2,2° e desce 1,6 mm |
| Torques parados | Não passou: dois casos dentro de 15% e um fora |

O que a conferência mostrou:

- **A conta de mão do quadril de lado está 28% baixa.** No apoio em uma perna, o simulador dá 8,37 N·m e `spec/dimensionamento.py` dá 6,54. A conta de mão põe o peso do resto do corpo no meio do robô, a 50 mm do eixo. Só que a outra perna está pendurada do outro lado, e o centro desse resto fica 14 mm para lá: o braço de alavanca é de 64 mm. Com isso a folga da linha "Quadril, lado" da seção 6.2 da especificação cai de 2,8x para cerca de 2,15x. Continua passando, mas a conta precisa ser corrigida, e é por isso que o sexto teste fica em "não passou" até lá.
- **Os outros dois torques batem.** Joelho com o robô nas duas pernas: 3,54 N·m contra 3,39 (+5%). Ombro com 300 g e o braço na horizontal: 2,97 contra 3,00 (−1%).
- **Com a rigidez de partida o robô não fica em pé parado.** Preso só pelos 40 e 20 N·m/rad da seção 3.4, ele cai para trás em 0,65 s: o joelho cede cerca de 5° sob o peso, o tronco vai junto e nada corrige. Com 2 vezes a rigidez cai em 0,91 s; com 3 vezes fica em pé, inclinado 6°; com 5 vezes, inclinado 2,2°. Isso não impede a caminhada, porque a rede corrige a pose 50 vezes por segundo. Mas quer dizer que, sem a rede, o robô real só fica em pé parado com rigidez maior ou com um torque extra que compense o peso, o que o comando do atuador permite. Vale para a etapa 4 da especificação.

O que não foi feito ou conferido:

- **Outras ferramentas**: na data desta etapa o modelo só tinha sido aberto no MuJoCo 4.1.0 comum. Depois ele abriu sem mudança no mjlab 1.6.1, com o MuJoCo e o MuJoCo Warp 3.11 (seção 5.10).
- **Valores dos atuadores**: rigidez, amortecimento, inércia do rotor e atrito são provisórios (seção 3.4).
- **Velocidade máxima das juntas**: está em `juntas.json`, mas o motor do modelo ainda não corta nela. O corte entra com o motor do mjlab, na etapa S3.
- **Central inercial**: o CAD ainda não diz onde ela fica. O modelo a põe no meio da pelve, na altura dos eixos que abrem as pernas.
- **Inércia**: sai dos sólidos com a massa espalhada por igual (seção 3.3). Não há como conferir antes de existir peça.
- **Limites dos braços, punhos, mãos e pescoço**: os dos braços vêm do CAD e não entram em nenhum teste de pose. As outras juntas estão travadas.

## 4. O que o simulador responde antes do treino

Estas perguntas estão na seção 13 da especificação à espera da simulação. Algumas só fecham depois do primeiro treino.

| Pergunta | Como responder | Se a resposta for ruim |
|---|---|---|
| Com as pernas a 100 mm, o robô se equilibra de lado e anda sem um pé bater no outro? | Empurrões de lado com o robô parado e, depois do treino, contagem de toques entre os pés | A distância entre as pernas volta a subir; a especificação já prevê 120 mm |
| O limite do quadril com a coxa na horizontal atrapalha ao sentar e agachar? | Movimentos de sentar e agachar com as juntas comandadas à mão | Rever a ordem das juntas do quadril ou aceitar o limite |
| O tornozelo da frente, que não segura o peso na ponta de um pé, dá conta de andar? | Torque de pico e torque médio do tornozelo durante a caminhada treinada | Trocar o atuador do tornozelo ou limitar a velocidade |
| O torque médio fica abaixo do que os atuadores aguentam sem esquentar? | Torque médio de cada junta em 5 minutos andando, contra 11 N·m no RobStride 06 e 3,6 N·m no 00 | Postura mais ereta, passo mais curto ou andar por menos tempo |
| Os 180 W estimados para andar estão certos? | Potência mecânica das juntas na caminhada, mais as perdas | Refazer a conta de autonomia |
| Quanto esforço de lado chega ao rolamento do atuador de giro do quadril? | Força e momento na junta durante a caminhada e num tranco | Decide se a coxa ganha rolamento de apoio |

### 4.1 Resultado da etapa S2

Feita em 9 de dezembro de 2026, com o modelo da seção 3.9. As tabelas completas estão em [`sim/saida/perguntas.md`](../sim/saida/perguntas.md), geradas por `sim/perguntas_do_projeto.py`.

As contas são paradas, de peso e geometria. As simulações são com o robô preso pela rigidez de teste (5 vezes a de partida) e sem controle de equilíbrio. Nada aqui vem de o robô andar: o que depende da caminhada está na lista do fim desta seção.

**Pernas a 100 mm: parado, o robô se equilibra de lado, e 120 mm ajudaria pouco.**

| Medida, com os sapatos | 100 mm (projeto) | 120 mm |
|---|---|---|
| Largura da base | 205 mm | 225 mm |
| Vão entre os sapatos | 21 mm | 41 mm |
| Inclinação de lado até tombar | 11,8° | 12,9° |
| Empurrão de lado que aguenta sem dar passo | 0,46 m/s | 0,50 m/s |
| Empurrão para a frente e para trás | 0,34 e 0,23 m/s | 0,34 e 0,23 m/s |
| Equilibrado em uma perna: inclinação das pernas | 9,6° | 11,3° |
| Equilibrado em uma perna: menor vão entre as pernas | 14 mm | 33 mm |
| Equilibrado em uma perna: torque no quadril de lado | 9,8 N·m | 11,7 N·m |

- O empurrão é uma velocidade dada de repente ao corpo todo. O valor de lado do simulador é igual ao da conta de corpo rígido, o que confere um com o outro.
- Passar para 120 mm dá 9% a mais de empurrão de lado e 20 mm a mais de vão. Em troca, ficar parado em uma perna passa a pedir 11,7 N·m do quadril de lado, acima dos 11 N·m que o RobStride 06 segura sem esquentar.
- Andando, o centro de massa balança pouco de lado: cerca de 17 mm para cada lado a 2,5 passos por segundo e 13 mm a 3 passos por segundo, pela conta do pêndulo invertido. Cabe com folga na base.
- Mesmo a 100 mm, ficar parado em uma perna usa 9,8 dos 11 N·m contínuos do quadril de lado, com a pelve nivelada. Andando cada perna apoia perto de metade do tempo, então a média é menor; quem dá o número é o treino.
- O treino dá empurrões de até 0,5 m/s (seção 5.6). Acima de 0,46 m/s de lado, de 0,34 para a frente e de 0,23 para trás o robô só não cai se der um passo, e é isso que a rede tem de aprender.

Conclusão: o simulador não dá motivo para voltar a 120 mm. Falta a segunda metade da pergunta, se um pé bate no outro andando, que só o treino responde.

**Limite do quadril com a coxa na horizontal: não atrapalha agachar reto; impede virar os pés no agachamento fundo e sentado.**

| Joelho | Quadril para a frente | Tornozelo | Tronco para a frente | Torque no joelho, por perna | Giro que sobra | Junta mais exigida para girar o pé a 1 rad/s | Para ir de lado a 0,1 m/s |
|---|---|---|---|---|---|---|---|
| 30° | 39° | 11° | 20° | 1,2 N·m | 78% | 1,2 rad/s | 0,26 rad/s |
| 60° | 63° | 22° | 26° | 3,9 N·m | 45% | 1,9 rad/s | 0,31 rad/s |
| 75° | 74° | 28° | 27° | 5,1 N·m | 28% | 3,3 rad/s | 0,34 rad/s |
| 90° | 83° | 34° | 27° | 6,4 N·m | 12% | 12,6 rad/s | 0,66 rad/s |
| 105° | 92° | 39° | 26° | 7,5 N·m | 3% | 6,8 rad/s | 0,97 rad/s |
| 120° | 98° | 45° | 23° | 8,5 N·m | 14% | 2,7 rad/s | 0,93 rad/s |

- São poses paradas, com os pés planos e o centro de massa 20 mm à frente do tornozelo. Como o robô não tem junta na cintura, o tronco inclina de 20° a 27° para a frente dobrando o quadril, e por isso a coxa chega à horizontal em relação ao tronco com o joelho perto de 100°.
- O agachamento até o joelho a 120° cabe nos limites, mas no fim deles: o quadril vai a 98° de 100° e o tornozelo a 45° de 45°.
- O movimento simulado, 3 s descendo, 2 s no fundo e 3 s subindo, não cai em nenhuma das três profundidades testadas (60°, 90° e 120°). No mais fundo o joelho chega a 9,9 N·m por perna, abaixo dos 11 N·m contínuos do RobStride 06.
- Com o joelho de 90° para cima sobra menos de 15% do giro: a 90°, virar o pé a 1 rad/s pede 12,6 rad/s de uma junta do quadril, e os atuadores vão a 24,6 e 37,7 rad/s. Com a coxa exatamente na horizontal não vira nada.
- Deslocar o peso de lado continua fácil em qualquer profundidade: no máximo 1 rad/s de junta para 0,1 m/s.
- Sentado com o tronco reto e a coxa a 90°, o pé não vira; a 75° ainda sobra 26% do giro.

Conclusão: o limite fica aceito e a ordem das juntas do quadril não muda. Decisão aprovada em 9 de dezembro de 2026. A regra para o software é não mandar virar os pés nem o corpo com o joelho dobrado além de 75°. Falta levar a decisão para a seção 13 da especificação, onde o ponto ainda aparece em aberto.

**Atuador de giro do quadril: a conta de mão está do lado seguro, mas a decisão do rolamento continua dependendo do fabricante.**

| Caso, com o peso todo sobre um pé | Flexão no eixo, parado | Com o fator 2 do passo | Força ao longo do eixo, com o fator 2 |
|---|---|---|---|
| Perna na vertical, joelhos a 30°, apoio no meio do pé | 3,9 N·m | 7,7 N·m | 279 N |
| Equilibrado em uma perna | 5,4 N·m | 10,7 N·m | 284 N |
| O mesmo, apoio na borda de dentro do pé | 12,9 N·m | 25,8 N·m | 284 N |
| O mesmo, apoio na ponta do pé | 19,2 N·m | 38,3 N·m | 284 N |

- A especificação dá 15 N·m e 329 N no passo normal e 47 N·m no caso extremo (seção 13). O primeiro caso da tabela é o mesmo do passo normal, e o simulador dá 7,7 N·m e 279 N.
- A diferença na flexão vem de a conta de mão usar o torque do joelho inteiro como flexão no atuador de giro. O atuador fica no meio da coxa, onde a linha do peso passa a 22 mm do eixo, e não a 48 mm como no joelho. Na força, a conta de mão não desconta o peso da perna que fica abaixo.
- Nenhum caso parado passa dos 47 N·m do caso extremo, nem com o fator 2.

Conclusão: os números da especificação podem ficar como estão, porque erram para o lado seguro. Se a coxa ganha rolamento de apoio continua dependendo de o fabricante dizer quanto o eixo de saída aguenta de lado, e do tranco medido na caminhada.

O que não foi feito ou conferido nesta etapa:

- **O que depende de andar**: toques entre os pés, torque de pico e médio do tornozelo e das outras juntas, potência, e o esforço no atuador de giro durante o passo e num tranco. Tudo isso sai da etapa S3.
- **Pernas a 120 mm**: no modelo só o quadril e a perna foram afastados 10 mm para cada lado. A pelve não foi redesenhada, então massa e largura dela ficaram as de hoje.
- **Equilíbrio em uma perna**: é uma pose só, com a pelve nivelada e as duas pernas inclinadas juntas. Inclinar o tronco para o lado do apoio baixaria o torque do quadril; não procurei a melhor pose.
- **Agachar**: o tornozelo dobra na proporção do joelho, por escolha minha. O modelo não tem colisão entre o tronco e as coxas, então não sei se as cascas se tocam com o tronco inclinado. Sentar não foi simulado como movimento, só como pose.
- **Rigidez**: os empurrões e o agachamento usam a rigidez de teste. Com a de partida o robô não fica em pé parado (seção 3.9).

## 5. Treino da caminhada

### 5.1 Ferramenta

A especificação cita o MuJoCo Playground. Conferi a situação dele em dezembro de 2026:

- A versão atual é a 1.1, de 23 de novembro de 2026. Da 1.0 em diante ele foi reescrito: trocou a biblioteca JAX por PyTorch e passou a rodar a física no MuJoCo Warp.
- Os robôs que ela traz são três braços e o Unitree G1 imitando movimentos gravados. Não achei tarefa de andar seguindo um joystick.
- As tarefas de andar da versão antiga (Berkeley Humanoid, Unitree G1, Booster T1) continuam no repositório, numa pasta de arquivo chamada `rss2025`, e deixaram de ser publicadas como pacote.

Opções:

| | mjlab | Playground 1.1 | Playground antigo (`rss2025`) |
|---|---|---|---|
| Tarefa de andar para humanoide | Sim, para o Unitree G1, em piso plano e irregular | Não achei | Sim, três humanoides |
| Física | MuJoCo Warp | MuJoCo Warp | MJX ou Warp |
| Algoritmo de treino | PPO, da biblioteca RSL-RL | O mesmo | PPO, da biblioteca Brax |
| Exporta ONNX | Sim, a cada gravação, com a lista de juntas dentro do arquivo | Não achei na documentação | Não conferi |
| Robô próprio | Há um repositório de exemplo com o passo a passo | Não achei documentado | Copiando a pasta de um robô |
| Manutenção | Versão 1.6.1, documentação atualizada em 6 de dezembro de 2026 | Ativa | Arquivada |

A escolha é o mjlab. Ele usa a mesma física que a especificação escolheu, tem a tarefa pronta para adaptar e entrega o ONNX no formato que o C# vai ler. As tarefas antigas do Playground ficam como referência de números: o Berkeley Humanoid de lá tem 12 juntas nas pernas e porte parecido com o nosso.

O que isso exige:

- **Para treinar**: Linux e placa NVIDIA da série RTX 20 ou mais nova. A GTX 1070 do seu PC não serve, como a especificação já dizia. O treino roda em máquina alugada.
- **Para ver o resultado no seu PC**: o mjlab roda sem placa de vídeo no Linux e no Windows pelo WSL, mais devagar; a documentação avisa que no Windows os testes são preliminares. Para só abrir o modelo e mexer as juntas, o visualizador do próprio MuJoCo roda direto no Windows.

### 5.2 Tarefa

O robô recebe três números, como os de um joystick: velocidade para a frente, velocidade de lado e velocidade de giro. Ele tem de andar seguindo esses números, e ficar parado em pé quando os três são zero.

| Comando | Faixa no primeiro treino |
|---|---|
| Para a frente e para trás | −0,3 a 0,5 m/s |
| De lado | −0,2 a 0,2 m/s |
| Giro | −1,0 a 1,0 rad/s |
| Parado | Em pelo menos 10% do tempo |

As faixas são ponto de partida, menores que o 1 m/s que o Playground usa no Berkeley Humanoid. Os motivos: o tornozelo da frente trabalha perto do limite, e os pés ficam a 21 mm um do outro, o que deixa pouco espaço para o passo de lado. Se o primeiro treino andar com folga de torque, as faixas sobem.

Fica só piso plano nesta versão. Piso irregular, degrau e levantar do chão vêm depois.

### 5.3 O que a rede lê

São 45 números a cada decisão:

| Entrada | Tamanho | De onde vem no robô | Ruído no treino |
|---|---|---|---|
| Velocidade de giro do corpo | 3 | Central inercial | ±0,2 rad/s |
| Direção da gravidade | 3 | Central inercial | ±0,05 |
| Posição das 12 juntas das pernas, contada da pose de partida | 12 | Encoders | ±0,01 rad, mais um erro fixo por junta |
| Velocidade das 12 juntas | 12 | Encoders | ±1,5 rad/s |
| Última decisão da rede | 12 | Memória do programa | Nenhum |
| Comando do joystick | 3 | Aplicativo de operação | Nenhum |

Os valores de ruído são os da tarefa do G1 no mjlab.

A tarefa do mjlab também dá à rede a velocidade do corpo. Tirei essa entrada porque o robô não tem sensor para ela: a central inercial mede giro e inclinação, e calcular a velocidade a partir das pernas pede outro programa, que não existe. A parte do treino que dá a nota continua vendo a velocidade verdadeira, a altura, o contato dos pés e as forças; essa parte não vai para o robô.

O risco dessa escolha é o robô seguir pior a velocidade pedida. Se isso acontecer, o próximo passo é dar à rede as últimas leituras em vez de só a atual, para ela estimar a velocidade sozinha.

### 5.4 O que a rede comanda

A rede devolve 12 números, um por junta das pernas. Cada um vira uma posição:

posição pedida = pose de partida + escala × número da rede

- **Escala**: 0,225 rad nas juntas com RobStride 06 e 0,175 rad nas com RobStride 00. É a regra do mjlab, um quarto do torque máximo dividido pela rigidez.
- **Limite**: a posição pedida é cortada em 95% do limite de cada junta.
- **Ritmo**: a rede decide a 50 Hz. O laço de 250 Hz do robô repete o último pedido até chegar o seguinte.
- **Braços**: ficam na pose de repouso (ombro 6° aberto, cotovelo 12° dobrado), presos pela rigidez dos atuadores.

Pose de partida, que é a que a rede pede quando devolve zero:

| Junta | Ângulo |
|---|---|
| Quadril, frente | −15° (coxa para a frente) |
| Joelho | 30° |
| Tornozelo, frente | −15° (pé plano no chão) |
| As outras três de cada perna | 0° |

Nessa pose o quadril desce de 455 para cerca de 441 mm, o pé fica plano e o joelho faz 3,4 N·m, com folga de 3,2x (seção 6.2 da especificação).

### 5.5 Recompensas

Parto da lista que o mjlab usa para o G1. A coluna da direita diz o que muda para o nosso robô.

| O que dá ou tira nota | Peso no G1 | No nosso robô |
|---|---|---|
| Seguir a velocidade pedida para a frente e de lado | +2,0 | Igual |
| Seguir a velocidade de giro pedida | +2,0 | Igual |
| Manter o tronco de pé | +1,0 | Igual |
| Ficar perto da pose de partida, com mais liberdade quanto mais rápido | +1,0 | Tolerância por junta a definir |
| Tronco balançando | −0,05 | Igual |
| Corpo girando sem controle | −0,02 | Igual |
| Junta encostando no limite | −1,0 | Igual |
| Decisões que mudam aos trancos | −0,1 | Igual |
| Pé que não levanta o bastante no passo | −2,0 | Altura alvo de 5 cm no lugar de 10 |
| Altura do pé no meio do passo | −0,25 | Altura alvo de 5 cm |
| Pé escorregando no chão | −0,1 | Igual |
| Pé batendo forte no chão | −0,00001 | Igual |
| Uma perna tocando a outra | −1,0 | Igual; é o termo que cuida dos 21 mm entre os pés |
| Torque acima de 80% do máximo do atuador | Não tem | Novo, peso a definir |

A altura de 5 cm é uma estimativa minha: o G1 tem 1,3 m e levanta o pé 10 cm; o nosso tem perna de 395 mm e sapato de 41 mm.

Se o passo sair irregular, a alternativa é o relógio de passo das tarefas antigas do Playground: a rede recebe um sinal que marca o ritmo, de 1,25 a 1,5 passo por segundo no Berkeley Humanoid, e ganha nota por levantar cada pé na hora certa.

### 5.6 Variações

Cada cópia do robô no treino é um pouco diferente das outras.

| O que varia | Faixa | De onde vem a faixa |
|---|---|---|
| Atrito dos pés com o chão | 0,4 a 1,0 | Berkeley Humanoid no Playground |
| Massa de cada corpo | ±10% | O mesmo |
| Massa do tronco | ±1 kg | O mesmo; cobre bateria diferente e erro de estimativa |
| Centro de massa do tronco | ±2,5 cm para a frente e de lado, ±3 cm na altura | G1 no mjlab |
| Carga numa das mãos | 0 a 300 g | Carga útil da especificação |
| Erro de zero de cada junta | ±0,03 rad | Ponto de partida, entre o mjlab (0,015) e o Playground (0,05); cobre a folga da biela do tornozelo |
| Rigidez e amortecimento | ±10% | O Booster T1 no Playground varia a rigidez nessa faixa; estendi ao amortecimento |
| Inércia do rotor | ×0,7 a ×1,3 | Larga porque o valor não é conhecido; estreita depois da bancada |
| Atrito interno das juntas | ×0,5 a ×1,5 | O mesmo |
| Atraso do comando | 0 a 20 ms | Ponto de partida, a medir na bancada |
| Velocidade máxima das juntas | ±15% | Bateria cheia (42 V) e quase vazia |
| Empurrões | A cada 3 a 6 s, até 0,5 m/s em qualquer direção | Ponto de partida; o mjlab usa 0,5 m/s a cada 1 a 3 s |
| Pose dos braços | Qualquer uma perto do repouso | Para a caminhada não depender dos braços parados |
| Posição e direção ao começar | Sorteadas | mjlab |

### 5.7 Limites do projeto que o treino respeita

- **Torque**: o motor do simulador corta em 36 e 14 N·m. O treino desconta nota acima de 80% disso, para sobrar reserva no robô.
- **Velocidade das juntas**: corte em 38 e 25 rad/s, variado como na tabela.
- **Aquecimento**: o simulador não calcula temperatura. Em cada avaliação o relatório mostra o torque médio de cada junta, para comparar com 11 N·m no RobStride 06 e 3,6 N·m no 00. Esses dois números são com dissipador de alumínio; presos em plástico os atuadores aguentam menos, e a bancada vai dizer quanto.
- **Encontro das pernas**: seção 3.5.

### 5.8 Algoritmo e custo

| Item | Valor de partida |
|---|---|
| Algoritmo | PPO |
| Rede | Três camadas, de 512, 256 e 128 neurônios |
| Robôs simulados ao mesmo tempo | 4.096 |
| Duração de cada tentativa | 20 s de simulação |
| Tamanho do treino | Cerca de 1.500 rodadas, que dão os 150 milhões de passos do Berkeley Humanoid no Playground |

Tempo e custo: não achei tempo de treino publicado para o mjlab. O artigo do Playground dá menos de 15 minutos para o Berkeley Humanoid em piso plano com duas RTX 4090. A especificação conta de 1 a 2 horas por treino numa RTX 4090 alugada, a US$ 0,34 a 0,89 por hora. Acertar recompensas pede dezenas de treinos, então a conta fica em algumas dezenas de dólares. O primeiro treino dá o número real.

Cada treino grava, junto com a rede, a versão do código, a versão do modelo e todos os valores usados, para dar para repetir.

### 5.9 Como saber que a caminhada serve

Mil tentativas de 20 segundos, com todas as variações e os empurrões ligados. Passa quando:

- **Não cai**: em pelo menos 95% das tentativas.
- **Segue o comando**: a 0,3 m/s para a frente, a velocidade média fica entre 0,2 e 0,4 m/s.
- **Fica parado**: com comando zero, não anda mais que 10 cm em 20 s.
- **Torque**: em nenhuma junta o torque passa de 80% do máximo em mais de 1% do tempo.
- **Pernas**: nenhum toque entre uma perna e a outra em 99% das tentativas.

Os números desta lista são proposta minha.

### 5.10 O que está pronto para o primeiro treino

Feito em 9 de dezembro de 2026, sem alugar máquina. A tarefa está escrita na pasta `treino/` e foi ensaiada no seu PC, no processador, com poucos robôs. Nenhuma rede foi treinada: os ensaios só mostram que as peças funcionam juntas.

| Arquivo | O que é |
|---|---|
| `treino/humanoide_treino/robo.py` | O robô para o mjlab. Lê `sim/modelo/humanoide.xml` e `sim/modelo/juntas.json`; não repete nenhum número do projeto |
| `treino/humanoide_treino/tarefa.py` | A tarefa das seções 5.2 a 5.7, com os valores de partida como constantes no começo |
| `treino/humanoide_treino/termos.py` | Duas peças que o mjlab não tem: manter os braços parados sem a rede mandar neles, e o desconto por torque acima de 80% do máximo |
| `treino/humanoide_treino/treino_cfg.py` | A configuração do treino da seção 5.8 |
| `treino/conferir_tarefa.py` | O ensaio da tarefa, sem treinar |
| `treino/treinar.py` e `treino/ver.py` | Treinar e ver o resultado |
| `treino/requirements.txt` | A versão do mjlab usada |
| `treino/.venv` | Ambiente Python só do treino, com 1,5 GB. Não entra no repositório e não mexe no ambiente do CAD |

Para repetir o ensaio, na raiz do repositório:

```powershell
treino\.venv\Scripts\python treino\conferir_tarefa.py
```

O que o ensaio mostrou:

- **O modelo abre no mjlab.** Era a pendência da seção 3.9. O mjlab 1.6.1 usa o MuJoCo 3.11 e o MuJoCo Warp 3.11, e o arquivo gerado para o MuJoCo 4.1 abriu sem mudança. A massa lida lá é a mesma, 16,766 kg.
- **Os dois simuladores concordam.** Com a rede devolvendo zero, o robô inclina 9,4° em 0,6 s no mjlab; no teste da seção 3.9, no MuJoCo comum, eram 10° em 0,65 s. Os pés apoiam com 82 N cada, que é metade do peso.
- **A rede lê 45 números e escreve 12**, com as 12 juntas das pernas na ordem de `juntas.json`.
- **Os braços ficam no repouso** sem a rede mandar neles, com um sorteio de até 0,2 rad a cada tentativa.
- **O laço de treino roda.** Duas rodadas com 16 robôs terminaram sem erro e gravaram a rede.
- **A rede sai em ONNX como a seção 6 espera**: entrada `obs` de 45, saída `actions` de 12, com a ordem das juntas, a pose de partida, a rigidez, o amortecimento e a escala gravados no arquivo.
- **Roda no Windows, sem WSL**, quando é só para conferir e ver. O visualizador pelo navegador subiu; não olhei a imagem.

O que da seção 5 ainda não está na tarefa:

- **Velocidade máxima das juntas** (seções 5.6 e 5.7): o motor de posição do mjlab corta o torque em 36 e 14 N·m, mas não corta a velocidade. O mjlab tem outro motor, com curva de torque por velocidade; trocar muda também como a rigidez é calculada, e deixei para decidir com o primeiro treino na mão.
- **Carga na mão**: entra como 0 a 300 g a mais no antebraço direito, no centro de massa dele, e não na ponta da mão.
- **Empurrões**: só na horizontal, até 0,5 m/s. O G1 no mjlab também leva empurrão para cima e de giro.
- **Peso do desconto de torque**: pus −1,0, o mesmo de uma perna tocar a outra. É chute, para acertar nos primeiros treinos.
- **Tolerância da pose por junta**: são as do G1, sem ajuste.

O que não foi conferido:

- **Placa de vídeo**: o ensaio rodou no processador. O seu PC tem uma GTX 1070, que é de uma geração anterior à que o mjlab pede para treinar, e o PyTorch instalado é a versão sem placa. No processador o ensaio fez perto de 80 passos de robô por segundo; um treino pede dezenas de milhares.
- **Linux**: tudo rodou no Windows. A máquina alugada é Linux, e a instalação lá ainda não foi ensaiada. O seu PC tem WSL com Ubuntu, que serve para ensaiar isso antes de pagar.
- **Se a tarefa ensina a andar**: isso só o treino mostra.
- **Modelo em dia**: o modelo em `sim/modelo` é o do CAD da versão 0.25. Se o CAD mudar, é preciso gerar de novo com `cad/exportar_mujoco.py` e repetir os testes das seções 3.8 e 4.1 antes de treinar.

Passo a passo na máquina alugada:

1. Copiar o repositório, ou só as pastas `sim/modelo` e `treino`.
2. Criar o ambiente e instalar: `pip install -r treino/requirements.txt`.
3. Ensaiar: `python treino/conferir_tarefa.py`.
4. Treinar: `python treino/treinar.py Humanoide-Caminhada-Plano --env.scene.num-envs 4096`.
5. Trazer de volta a pasta `treino/saida`, que tem a rede em ONNX, os pontos de retomada e as curvas do treino.

Os resultados ficam só no disco. O mjlab vem configurado para mandar tudo para o serviço Weights & Biases; na nossa tarefa isso está desligado.

## 6. Entrega ao programa em C#

### 6.1 Arquivos

| Arquivo | Conteúdo |
|---|---|
| `politica.onnx` | A rede. Entrada `obs`, com os 45 números da seção 5.3 sem nenhum ajuste; saída `actions`, com os 12 da seção 5.4. O ajuste de escala das entradas vai dentro do arquivo |
| `politica.json` | Ordem das entradas, ordem das juntas, pose de partida, escalas, rigidez, amortecimento, ritmo e identificação do treino |
| `casos.json` | Mil pares de entrada e saída, gravados no treino, para teste |

O mjlab já guarda parte desses dados dentro do ONNX, mas arredondados em três casas. Por isso o `politica.json` é quem vale.

### 6.2 Testes

1. **Mesma conta**: o programa em C# carrega a rede com o ONNX Runtime e reproduz as mil saídas de `casos.json` com diferença menor que 0,00001.
2. **Andar no simulador**: o mesmo programa em C# que vai no robô comanda o robô simulado. Para isso entra uma ligação nova no driver, ao lado das três que já existem em [`robo`](../robo/README.md): do outro lado dela, um programa em Python roda o MuJoCo e responde como se fosse os 20 atuadores e a central inercial. Passa quando o robô simulado anda pelo C# como andou no treino.

O segundo teste pega os erros que não aparecem no treino: junta em ordem trocada, sinal invertido, unidade errada e atraso do laço. É o último passo antes do robô de verdade.

## 7. O que a bancada precisa medir para o simulador

A [bancada](03-bancada-de-teste.md) da etapa 2 já testa torque, temperatura e resposta a 250 Hz. Para o simulador, peço mais quatro medidas em cada um dos dois atuadores. Todas usam a alavanca que já está no projeto:

| Medida | Como |
|---|---|
| Inércia do rotor e atrito interno | Soltar a alavanca de um ângulo conhecido, com o motor desligado, e gravar a posição até parar |
| Resposta à rigidez e ao amortecimento | Pedir um degrau de posição de 0,2 rad com os valores da seção 3.4 e gravar posição e torque |
| Atraso | O tempo de ida e volta que o programa de teste já mede, mais o tempo até a posição começar a mudar depois do comando |
| Torque em velocidade alta | Torque máximo que o atuador dá girando a várias velocidades, a 36 V |

Com as gravações, um ajuste acha os valores do simulador que reproduzem a curva medida. Depois disso as faixas largas da seção 5.6 estreitam e o treino é refeito.

## 8. Etapas e critério para passar de cada uma

| Etapa | O que fica pronto | Passa quando | Depende de hardware |
|---|---|---|---|
| S1. Modelo | `cad/exportar_mujoco.py` e os arquivos de `sim/` | Os testes da seção 3.8 passam | Não |
| S2. Perguntas do projeto | Respostas da seção 4 que não pedem treino | Cada pergunta tem um número e uma conclusão escrita | Não |
| S3. Primeira caminhada | Tarefa no mjlab e a primeira rede | Critérios da seção 5.9 | Não; pede máquina alugada |
| S4. Entrega ao C# | Os três arquivos e os dois testes da seção 6 | Os dois testes passam | Não |
| S5. Ajuste com a bancada | Simulador com os valores medidos e rede treinada de novo | Critérios da seção 5.9 com as faixas estreitas | Sim: etapa 2 da especificação |

A S1 e a S2 foram feitas em 9 de dezembro de 2026; os resultados estão nas seções 3.9 e 4.1. Da S3 está pronta a tarefa, ensaiada sem treinar (seção 5.10); falta a máquina alugada. As outras não começaram.

S1 e S2 cabem antes da compra dos 18 atuadores que faltam. S3 e S4 podem andar enquanto o robô é montado. S5 fecha antes de a metade inferior dar o primeiro passo (etapa 4 da especificação).

## 9. Fora deste documento

- Braços e mãos: cinemática e movimentos de pegar.
- Andar movendo os braços, com as 20 juntas comandadas pela rede.
- Piso irregular, degraus e levantar do chão.
- Driver dos servos e leitura da central inercial no robô.
- Aplicativo de operação, conversa e visão.
- Parada de emergência e o que o robô faz ao cair.

## 10. Riscos

- **Simulador diferente do robô**: é o risco principal. Os valores dos atuadores só ficam conhecidos na bancada, e as massas, depois de imprimir. As variações cobrem parte disso; a etapa S5 cobre o resto.
- **Rede sem a velocidade do corpo**: pode seguir mal o comando (seção 5.3).
- **Pernas próximas**: a rede pode aprender um passo que funciona no simulador com 21 mm de folga e bate no robô real, onde há folga nas juntas. Daí o critério de zero toques e a pergunta da seção 4.
- **Tornozelo no limite**: se a caminhada depender de torque que o tornozelo não tem, a saída é mudar o projeto, não o treino.
- **Ferramenta que muda**: o Playground foi reescrito em um ano. Para o mesmo não nos pegar no mjlab, o treino fixa a versão de tudo, e a parte nossa fica pequena e separada da ferramenta.
- **Formas simples de colisão**: caixas e cápsulas não são as peças reais. Um toque entre cascas pode passar sem o simulador ver.

## 11. Pontos em aberto

- Inércia do rotor, atrito, curva de torque e atraso dos dois atuadores (seção 7).
- Tolerância por junta na recompensa da pose e peso do desconto de torque (seção 5.5).
- Tempo real de um treino e, com ele, o custo.
- Ver uma rede treinada no seu PC: a tarefa roda no Windows sem WSL, mas no processador; falta ver se a velocidade basta para assistir.
- Formato exato da ligação entre o C# e o simulador (seção 6.2): imitar os quadros CAN dos atuadores, o que exercita o driver inteiro, ou trocar posições e torques direto, que é mais simples.
- Medida do sapato para a caixa de colisão da sola, que ainda sai da prévia da carenagem.
- Tirar o limite do quadril com a coxa na horizontal dos pontos em aberto da especificação e pôr a regra do joelho além de 75° nas regras do software (seção 4.1).
- Quanto tempo o robô pode ficar parado em uma perna: a pose usa 9,8 dos 11 N·m contínuos do quadril de lado, e o torque contínuo com o atuador preso em plástico ainda não foi medido (seção 4.1).
- Colisão entre o tronco e as coxas no agachamento fundo, que o modelo não tem.
- Corrigir a conta do quadril de lado em `spec/dimensionamento.py` e a linha dela na seção 6.2 da especificação (seção 3.9).
- Como o robô real fica em pé parado sem a rede: rigidez maior nas pernas ou torque que compense o peso (seção 3.9).
- Lugar da central inercial na pelve, para o CAD e para o modelo.
- Motor com corte de velocidade no mjlab, no lugar do motor de posição (seção 5.10).
- Ensaiar a instalação no Linux, pelo WSL, antes de alugar a máquina.

## 12. Fontes

- [MuJoCo Playground, página do projeto](https://playground.mujoco.org/)
- [MuJoCo Playground, repositório](https://github.com/google-deepmind/mujoco_playground)
- [MuJoCo Playground, artigo](https://arxiv.org/html/2502.08844v1)
- [Tarefa de andar do Berkeley Humanoid no Playground antigo](https://github.com/google-deepmind/mujoco_playground/tree/main/rss2025)
- [reaf-sim, documentação](https://reaf-sim.readthedocs.io/en/latest/)
- [mjlab, repositório](https://github.com/mujocolab/mjlab)
- [mjlab, instalação e requisitos](https://mujocolab.github.io/mjlab/main/source/installation.html)
- [mjlab, treino com RSL-RL](https://mujocolab.github.io/mjlab/main/source/training/rsl_rl.html)
- [mjlab, atuadores](https://mujocolab.github.io/mjlab/main/source/actuators.html)
- [mjlab, perguntas frequentes](https://mujocolab.github.io/mjlab/main/source/faq.html)
- [mjlab, exemplo de robô próprio](https://github.com/mujocolab/anymal_c_velocity)
