# Compras da etapa 2 — teste de bancada

Versão 0.2, 7 de dezembro de 2026. Acompanha a [bancada de teste](03-bancada-de-teste.md) e a [lista de materiais](02-lista-de-materiais.md).

É tudo o que precisa estar na mesa para testar um RobStride 06 e um RobStride 00. Nada foi comprado. Risque da lista o que você já tem; as ferramentas são as mais prováveis.

## Resumo

| Compra | Onde | Valor |
|---|---|---|
| Atuadores, adaptador oficial e placas de ligação | Seeed Studio, importado | US$ 360 mais frete; cerca de R$ 4.600 com imposto |
| Segundo adaptador CAN | AliExpress ou parecido, importado | cerca de US$ 20; R$ 180 com imposto |
| Fonte e parte elétrica | Brasil | R$ 830 |
| Ferramentas | Brasil | R$ 545 |
| Parafusos, tábua, grampos e pesos | Brasil | R$ 235 |
| Filamento | Brasil | R$ 100 |
| **Total** | | **cerca de R$ 6.500** |

O que é dado e o que é estimativa:

- **Preços da Seeed**: vistos nas páginas da loja em 7 de dezembro de 2026.
- **Frete da Seeed**: não vi; a loja só mostra no fechamento do pedido. Usei US$ 35.
- **Imposto**: mesma conta da lista de materiais (preço mais frete, vezes 1,95, a R$ 6,00 por dólar). No fechamento do pedido, veja se a Seeed cobra o imposto na hora ou se ele vem depois pela transportadora.
- **Segundo adaptador**: até US$ 50, em loja do programa Remessa Conforme, o imposto é menor (preço vezes 1,45).
- **Preços no Brasil**: vi três nas lojas (fonte, paquímetro e filamento, indicados nas tabelas). Os outros são estimativas minhas.

Faça primeiro o pedido da Seeed. Algumas lojas mostram os atuadores em pré-venda, com cerca de 4 semanas de prazo; a página da Seeed não informa o estoque. O resto chega em dias.

## 1. Seeed Studio

| Item | Qtd | Unitário (US$) | Total (US$) | Observação |
|---|---|---|---|---|
| [RobStride 06](https://www.seeedstudio.com/Robostride-06-Actuator-p-6668.html) | 1 | 210 | 210 | Vem com um cabo XT30(2+2) |
| [RobStride 00](https://www.seeedstudio.com/Robostride-00-Actuator-p-6664.html) | 1 | 125 | 125 | Vem com um cabo XT30(2+2) |
| [Adaptador USB para CAN da RobStride](https://www.seeedstudio.com/Robostride-CAN-USB-Driver-Board-p-6708.html) | 1 | 15 | 15 | Vem sem cabo; entrada USB-C e borne de 3 parafusos |
| [Placa de separação XT30 2+2](https://www.seeedstudio.com/XT30-2-2-Power-Separation-Board-p-6707.html) | 2 | 5 | 10 | Uma por atuador |
| **Total** | | | **360** | |

Para que serve cada um:

- **Adaptador da RobStride**: é o único que funciona com o programa do fabricante, que roda em Windows. É por ele que se troca o número de cada atuador no barramento, se marca a posição zero e se atualiza o firmware. Sem ele não dá para configurar os atuadores.
- **Placa de separação**: recebe o cabo do atuador e separa a energia (conector XT30) dos dois fios de CAN (conector pequeno de 2 vias). Evita cortar o cabo que vem na caixa. É a placa que a Seeed põe no kit do braço dela que usa estes mesmos atuadores, mas a página diz que foi feita para motores de outra marca; por isso, antes de ligar, confira com o multímetro qual pino é CAN-H e qual é CAN-L, comparando com o desenho do manual (seção 2.2).

## 2. Segundo adaptador CAN

| Item | Qtd | Valor (US$) | Observação |
|---|---|---|---|
| Adaptador USB para CAN do tipo CANable, com firmware candleLight | 1 | cerca de 20 | Preço estimado; vi anúncios de US$ 19 a 24 em lojas de fora |

O adaptador da RobStride conversa com o computador por uma porta serial, com um formato próprio. O software do robô foi planejado para usar o CAN nativo do Linux (seção 8 da especificação), e para isso o adaptador precisa aparecer no sistema como interface CAN. Os do tipo CANable com o firmware candleLight aparecem assim, sem instalar driver.

- **O que procurar no anúncio**: "CANable" (1.0 ou 2.0), "candleLight" ou "gs_usb", CAN de 1 Mbps, resistor de 120 Ω com chave ou jumper.
- **Se vier com outro firmware** (o mais comum é o slcan): dá para trocar pelo navegador, no site do projeto CANable.
- **Não serve**: o adaptador azul "USB-CAN Analyzer", que também usa porta serial.
- A Seeed vendia um adaptador desse tipo a US$ 15, mas a página dele está marcada como descontinuada.

O robô usa quatro adaptadores, um por membro. A bancada decide qual dos dois modelos vai para ele; os outros três só são comprados nas etapas 4 e 5.

## 3. Fonte e parte elétrica (Brasil)

| Item | Qtd | Valor (R$) | Observação |
|---|---|---|---|
| Fonte chaveada de 36 V e 600 W (16,6 A), de marca conhecida | 1 | 600 | Modelo de referência: Mean Well LRS-600-36 |
| Cabo de força com plugue | 1 | 20 | |
| Botão de emergência (cogumelo com trava), contato normalmente fechado, 10 A e 250 V, em caixa | 1 | 60 | Vai na entrada da fonte, do lado da tomada |
| Porta-fusível de lâmina para cabo, com fusíveis de 5 A e de 20 A | 1 | 25 | Entre a fonte e o atuador |
| Conectores de emenda de alavanca (tipo Wago 221), de 3 vias | 10 | 40 | Para ligar sem solda |
| Cabo flexível de 1,5 mm², vermelho e preto | 2 m de cada | 20 | |
| Rabicho XT30 fêmea com cabo | 2 | 25 | Encaixa na saída de energia da placa de separação |
| Rabicho JST-GH de 1,25 mm, 2 vias | 2 | 20 | Para o conector de CAN da placa; a página não diz se a placa vem com ele |
| Resistor de 120 Ω | 2 | 2 | Terminação da ponta do barramento, se o atuador não tiver uma |
| Cabo USB-C de dados | 1 | 20 | Para o adaptador da RobStride |
| **Total** | | **832** | |

Sobre a fonte:

- **36 V**: é a tensão da bateria do robô, então o teste vale para o robô. Os atuadores aceitam de 24 a 60 V.
- **600 W**: o manual não informa a resistência do enrolamento, então não dá para calcular o consumo no torque de pico. Minha estimativa para o RobStride 06 a 80% do pico, parado, é de 300 a 600 W. A Seeed recomenda uma fonte de 48 V e 12,5 A (600 W) para o braço dela, que tem três RobStride 06 e três ou quatro RobStride 00.
- **Preço**: vi uma fonte de 36 V e 600 W de outra marca a R$ 591 no Magazine Luiza. A Mean Well LRS-600-36 custa cerca de US$ 60 nos Estados Unidos; não achei o preço dela no Brasil. A Seeed recomenda não usar fonte sem marca.
- **Chave 115/230 V**: essas fontes têm uma chave de tensão de entrada na lateral. Confira a posição antes de ligar na tomada.
- **Frenagem**: quando o atuador freia uma carga, ele devolve energia e a tensão sobe. A fonte não absorve e se desliga sozinha por sobretensão. Na bancada, desça os pesos devagar. Testes de frenagem forte ficam para quando houver bateria (etapa 4).

Ordem da ligação: tomada, botão de emergência, fonte, fusível, emendas, rabichos XT30, placas de separação, cabos dos atuadores. Os dois fios de CAN de cada placa vão juntos para o borne do adaptador.

Na primeira vez que ligar cada atuador, use o fusível de 5 A. O de 20 A só entra nos testes de torque.

Se você não tem prática com ligação em 127 ou 220 V, troque o botão de emergência por uma régua de tomadas com chave ao alcance da mão.

## 4. Ferramentas (Brasil)

| Item | Valor (R$) | Para quê |
|---|---|---|
| Multímetro digital com teste de continuidade | 120 | Conferir polaridade e pinos antes de ligar |
| Paquímetro digital de aço, 150 mm, com haste de profundidade | 150 | Medir os atuadores e a profundidade dos furos |
| Balança de cozinha, 5 kg com divisão de 1 g | 40 | Massa dos atuadores e das peças |
| Balança de gancho digital, 50 kg | 45 | Pesar o que vai pendurado na alavanca |
| Jogo de chaves Allen, 1,5 a 6 mm | 50 | Parafusos M3 (chave de 2,5 mm) e M4 (3 mm) |
| Termômetro infravermelho | 80 | Temperatura da carcaça nos testes de 10 minutos |
| Alicate decapador | 45 | |
| Óculos de proteção | 15 | |
| **Total** | **545** | |

Paquímetros digitais de 150 mm aparecem de R$ 65 a R$ 265 nas lojas; os mais baratos têm reclamações de imprecisão. O atuador também informa a própria temperatura pelo CAN; o termômetro serve para conferir por fora.

## 5. Bancada (Brasil)

A tabela de parafusos, com a quantidade exata de cada um, está na [bancada de teste](03-bancada-de-teste.md).

| Item | Valor (R$) |
|---|---|
| Parafusos M3 com sextavado interno de 8, 10 e 25 mm, e arruelas M3 | 50 |
| 6 parafusos M4 × 25 com arruelas | 15 |
| Pinos de 3 × 20 e de 4 × 20 mm (opcionais) | 15 |
| 6 parafusos de madeira de 4,5 mm | 5 |
| Tábua de 18 mm, cerca de 35 × 26 cm | 30 |
| 2 grampos de marceneiro | 70 |
| Balde de 20 L com alça, mosquetão e corda | 50 |
| **Total** | **235** |

O balde com água ou areia, pesado na balança de gancho, serve de peso. No último furo da alavanca, o RobStride 06 pede 11,7 kg para 80% do pico e 14,7 kg para o pico; o RobStride 00, 4,6 e 5,7 kg.

## 6. Filamento (Brasil)

| Item | Valor (R$) |
|---|---|
| PETG, 1 kg | 100 |

As peças das duas bancadas somam 900 g se fossem maciças; com 40% de preenchimento, um rolo sobra. Vi PETG de 1 kg de R$ 90 a R$ 110. Os dois gabaritos usam 25 g de PLA, de qualquer rolo que você tenha.

## O que não entra agora

- **Computador com Ubuntu**: o programa do fabricante roda em Windows, e os primeiros testes são por ele. O teste do driver em C# a 250 Hz precisa de um computador com Ubuntu. Serve qualquer um que você tenha; a outra saída é adiantar o mini PC da etapa 4 (R$ 2.200 na lista de materiais), que se compra no Brasil quando os atuadores chegarem.
- **Bateria, chave com pré-carga e conversores**: etapa 4.
- **Alicate de crimpar e conectores avulsos**: só quando for fazer os cabos do robô.

## Para as próximas etapas

- **Kit de seis atuadores**: a Seeed vende um kit com 3 RobStride 06 e 3 RobStride 00 por US$ 929, com um adaptador da RobStride, um adaptador CAN, uma placa de separação e cabos. Seis atuadores avulsos custam US$ 1.005. É a quantidade da etapa 4.
- **Um conector só por atuador**: os desenhos dos manuais mostram um único conector no RobStride 00 e no RobStride 06. Se for isso mesmo, o cabo não segue por dentro de um atuador para o seguinte, e cada um vai precisar de uma derivação no cabo. Confira com a peça na mão.

## Fontes

- RobStride 06, RobStride 00, adaptador e placa de separação: páginas da Seeed Studio ligadas na tabela da seção 1.
- Adaptador tipo CANable da Seeed, descontinuado: https://www.seeedstudio.com/CANABLE-p-6709.html
- Firmware candleLight e troca de firmware: https://canable.io/
- Kit de seis atuadores: https://www.seeedstudio.com/reBot-Arm-B601-RS-Body-Motor-Kit-p-6867.html
- Fonte, ligação e adaptador usados no braço da Seeed: https://wiki.seeedstudio.com/rebot_b601_rs_getting_started/
- Comandos do CAN no Linux: https://wiki.seeedstudio.com/robstride_control/
- Mean Well LRS-600-36, preço nos Estados Unidos: https://www.bravoelectro.com/lrs-600-36.html
- Fonte de 36 V no Brasil: https://www.magazineluiza.com.br/busca/fonte+36v
- Paquímetros: https://www.lojadomecanico.com.br/produto/145611/3/204/paquimetro-digital-plastico-150mm-6-pol-001-mm-vonder-3525150153- e https://www.buscape.com.br/instrumentos-de-medicao/paquimetro-digital-150-mm-mtx
- PETG: https://www.terabyteshop.com.br/produto/44801/filamento-3d-brothers-petg-premium-175mm-1kg-com-carretel-branco-3db-petg-branco-1kg
- Manual do RobStride 00, versão 260713, seções 2.2, 2.3 e 3.1 (conector, cabo e adaptador).
