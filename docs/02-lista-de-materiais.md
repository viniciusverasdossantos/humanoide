# Lista de materiais — humanoide de 90 cm

Versão 0.8, 8 de dezembro de 2026. Acompanha a [especificação](01-especificacao.md). A compra da etapa 2 está detalhada em [compras da etapa 2](04-compras-etapa-2.md).

## Como ler os valores

- **Preços em dólar**: vistos nas lojas em 7 de dezembro de 2026, sem frete.
- **Câmbio**: R$ 6,00 por dólar. É uma suposição conservadora; a última cotação com data que encontrei foi R$ 5,98, em 23 de novembro de 2026.
- **Imposto de importação**: multipliquei o preço em dólar por 1,95. É o resultado de 60% de imposto de importação mais ICMS de 17 a 20% calculado por dentro. Em loja do programa Remessa Conforme há um desconto de US$ 30 por remessa acima de US$ 50, que não considerei.
- **Preços em reais das peças nacionais**: são estimativas minhas. Não consegui abrir Mercado Livre, Magalu nem Amazon para conferir.
- Compras acima de US$ 3.000 por remessa saem do regime simplificado. As compras por etapa abaixo ficam todas abaixo disso.

## Resumo

| Grupo | Valor |
|---|---|
| Peças importadas, com um atuador reserva de cada tamanho | US$ 3.725 |
| Peças importadas, com imposto | R$ 44 mil |
| Peças nacionais, filamento, ferramentas e nuvem | R$ 12 mil |
| **Total** | **R$ 55 mil** |

Sem os dois atuadores reserva, o total é de R$ 52 mil. Com dólar a R$ 5,20 e ICMS de 17%, cai para cerca de R$ 49 mil. A faixa realista é de R$ 49 a 58 mil.

## Peças importadas

| Item | Qtd | Unitário (US$) | Total (US$) | Loja |
|---|---|---|---|---|
| Atuador RobStride 06 | 6 | 210 | 1.260 | Seeed Studio, OpenELAB ou AliExpress |
| Atuador RobStride 00 (giro do quadril, tornozelos e braços) | 14 | 125 | 1.750 | Seeed Studio ou OpenELAB |
| Atuador RobStride 06, reserva | 1 | 210 | 210 | |
| Atuador RobStride 00, reserva | 1 | 125 | 125 | |
| Adaptador USB para CAN da RobStride | 1 | 15 | 15 | Seeed Studio; é o que funciona com o programa do fabricante |
| Adaptador USB para CAN tipo CANable | 4 | 20 | 80 | preço estimado; a bancada confirma o modelo |
| Placa de separação XT30 2+2 | 2 | 5 | 10 | Seeed Studio; para a bancada |
| Servo Feetech STS3215 12 V | 6 | 30 | 180 | OpenELAB ou AliExpress |
| Adaptador de servos Waveshare (A) | 1 | 5 | 5 | Waveshare |
| Central inercial BNO085 | 1 | 30 | 30 | Adafruit |
| Chave com pré-carga | 1 | 60 | 60 | preço estimado |
| **Total** | | | **3.725** | |

O RobStride 00 custa US$ 125 na Seeed Studio e € 139,95 com imposto europeu na OpenELAB. Algumas lojas mostram os atuadores em pré-venda, com entrega em cerca de 4 semanas.

## Peças nacionais (estimativas)

| Item | Valor (R$) |
|---|---|
| Mini PC Intel N100 ou N150, 16 GB, compacto (até 90 × 90 × 40 mm, para caber no tronco) | 2.200 |
| Bateria 10S (36 V) de cerca de 6 Ah com proteção, mais carregador | 1.800 |
| Câmera USB, microfone USB, alto-falante e amplificador | 600 |
| Botão de emergência, fusíveis, conversores de tensão, cabos e conectores XT30(2+2) e XT60 | 1.400 |
| Parafusos, insertos M3 e pinos | 800 |
| Ferragens dos dois tornozelos (lista abaixo) | 200 |
| Filamento: 2 kg de PA-CF, 12 kg de ASA e PETG-CF, 0,5 kg de TPU, 2 kg de PLA | 3.100 |
| Ferramentas que faltam: multímetro, paquímetro digital, fonte de bancada, alicate de crimpar, chaves | 1.100 |
| Visor de acrílico fumê, lixa, primer e tinta | 550 |
| Aluguel de GPU para treino e uso da API de conversa | 300 |
| **Total** | **12.050** |

Saíram da lista os rolamentos dos redutores impressos (R$ 3.000) e metade do PA-CF.

### Ferragens de cada tornozelo

Entraram na versão 0.16 da especificação, com o tornozelo de biela. As medidas e as cargas vêm de catálogos de fabricantes; o preço é estimativa minha, como o das outras peças nacionais. A conta de cada peça está em [`cad/saida/resistencia-pernas.md`](../cad/saida/resistencia-pernas.md).

| Peça | Qtd por tornozelo | Para quê |
|---|---|---|
| Terminal rotular fêmea M5, série de dimensões K da ISO 12240-4 (furo de 5 mm, rótula de 8 mm de largura, cabeça de 18 mm, 27 mm do centro à ponta) | 2 | As duas pontas da biela. Carga estática de catálogo de 5,2 kN ou mais; a biela leva 700 N no pico |
| Haste roscada M5 de 30 mm, com 2 porcas baixas | 1 | Une os dois terminais e regula o comprimento da biela, 63 mm entre centros |
| Parafuso M5 de cabeça chata (ISO 10642), classe 10.9: um de 20 mm e um de 25 mm, com porca autotravante | 2 | Prendem as rótulas na manivela e na orelha do berço |
| Arruela larga M5, de 15 mm de diâmetro | 2 | Fica embutida no plástico, sob cada rótula |
| Parafuso sextavado M8 × 75 de haste lisa (DIN 931), classe 10.9, com porca autotravante e 2 arruelas | 1 | Pino em que o pé inclina para o lado |
| Bucha de bronze sinterizado com aba, 8 × 12 × 12 mm | 2 | O pino gira nelas; ficam prensadas no olhal da canela |
| Parafuso M4 × 16 com porca e arruela | 4 | Prendem o suporte em L na chapa do pé |

Para os dois tornozelos é o dobro. Vale comprar um terminal rotular e uma bucha a mais, para medir a folga antes de montar.

## Compras por etapa

Cada etapa só começa quando a anterior passa no critério da especificação, então o dinheiro sai aos poucos.

| Etapa | O que comprar | Valor aproximado (R$) |
|---|---|---|
| 2. Teste de bancada | 1 RobStride 06, 1 RobStride 00, os dois adaptadores CAN, placas de separação, fonte de 36 V, ferramentas, cabos, filamento, e os parafusos, a tábua e os grampos da [bancada](03-bancada-de-teste.md) | 6.100 |
| 3. Uma perna | 2 RobStride 06, 2 RobStride 00, filamento, cabos, parafusos, ferragens de um tornozelo | 9.200 |
| 4. Metade inferior | 3 RobStride 06, 3 RobStride 00, 1 adaptador CAN, central inercial, chave com pré-carga, mini PC, bateria, parte elétrica, filamento, ferragens do outro tornozelo | 19.400 |
| 5. Tronco, braços e cabeça | 8 RobStride 00, 2 adaptadores CAN, 6 servos e adaptador, câmera e áudio, filamento, visor | 16.200 |
| Reservas | 1 RobStride 06 e 1 RobStride 00, junto com a etapa 4 ou 5 | 3.900 |
| 6. Software | Aluguel de GPU e uso da API de conversa | 300 |
| 7. Carenagem | Filamento branco e acabamento | 800 |
| **Total** | | **55.900** |

## Onde dá para cortar custo

| Opção | Economia aproximada | O que se perde |
|---|---|---|
| Não comprar os dois atuadores reserva | R$ 3,9 mil | Se um atuador falhar, o robô para até a reposição chegar (2 a 6 semanas) |
| Construir só a metade inferior primeiro e decidir os braços depois | Adia R$ 16 mil | Nada; é a ordem natural das etapas |
| Na etapa 4, comprar o kit da Seeed com 3 RobStride 06 e 3 RobStride 00 (US$ 929) em vez de seis avulsos (US$ 1.005) | R$ 900 | Nada; o kit ainda traz dois adaptadores CAN e uma placa de separação |

## Fontes de preço

- RobStride 06: https://www.seeedstudio.com/Robostride-06-Actuator-p-6668.html
- RobStride 00: https://www.seeedstudio.com/Robostride-00-Actuator-p-6664.html e https://openelab.io/products/robstride00-qdd-14n-m-integrated-joint-motor-module
- Adaptador da RobStride, placa de separação e kit de seis atuadores: https://www.seeedstudio.com/Robostride-CAN-USB-Driver-Board-p-6708.html, https://www.seeedstudio.com/XT30-2-2-Power-Separation-Board-p-6707.html e https://www.seeedstudio.com/reBot-Arm-B601-RS-Body-Motor-Kit-p-6867.html
- Feetech STS3215: https://openelab.io/products/feetech-sts3215-c018-servo-12v
- Waveshare, adaptador de servos: https://www.waveshare.com/product/modules/bus-servo-adapter-a.htm
- BNO085: https://www.adafruit.com/product/4754
- Regras de imposto para compras internacionais (Receita Federal): https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/preciso-pagar-impostos-nas-compras-internacionais/quanto-pagarei-de-imposto
- Empresas certificadas no Remessa Conforme: https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/empresas-certificadas-no-programa-remessa-conforme-prc
- Cotação do dólar em 23/11/2026: https://economicnewsbrasil.com.br/2026/11/23/cotacao-do-dolar-hoje-real-dxy/
