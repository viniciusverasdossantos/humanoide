# Software do robô (C#, .NET 11)

Por enquanto existe só o driver dos atuadores e o programa da bancada de teste (etapa 2).

**Nada aqui foi testado com um atuador de verdade.** Os atuadores ainda não foram comprados. O que foi conferido está na seção "O que está conferido".

## Projetos

| Pasta | O que é |
|---|---|
| `src/Humanoide.Atuadores` | Driver: protocolo de fábrica da RobStride, três tipos de ligação e o laço de controle |
| `src/Humanoide.Bancada` | Programa de linha de comando para os testes da [bancada](../docs/03-bancada-de-teste.md) |
| `tests/Humanoide.Atuadores.Testes` | Testes automáticos |

## Como usar

Na pasta `robo`:

```powershell
dotnet test
```

```powershell
dotnet run -c Release --project src/Humanoide.Bancada -- --simulado laco --motores 1:rs06,2:rs00
```

Rodando sem argumentos, o programa mostra a ajuda. As três ligações:

| Opção | Ligação | Sistema |
|---|---|---|
| `--simulado` | Atuadores de mentira, para ensaiar | Windows e Linux |
| `--serial COM5` | Adaptador USB para CAN da RobStride | Windows e Linux |
| `--can can0` | CAN nativo do Linux, com adaptador do tipo CANable | Linux |

## Como o driver funciona

- **Protocolo** (`Protocolo.cs`): monta e lê os quadros de 29 bits do manual do fabricante, seção 4. Os dois modelos usam os mesmos quadros com escalas diferentes (`ModeloAtuador.cs`).
- **Comando**: a cada ciclo vai um quadro com posição, velocidade, rigidez, amortecimento e torque. O atuador responde com posição, velocidade, torque, temperatura e falhas.
- **Laço** (`LacoDeControle.cs`): tempo fixo, 250 Hz por padrão, sem alocar memória dentro do ciclo. Mede o atraso de cada ciclo e o tempo de ida e volta das respostas.
- **Ligações** (`Barramentos/`): o CAN do Linux é chamado direto, sem biblioteca de terceiros.

Proteções:

- O laço desliga todos os motores ao terminar, por qualquer motivo, inclusive erro e Ctrl+C.
- Ele para sozinho se um atuador deixar de responder por 10 ciclos, acusar falha, passar da temperatura ou passar da velocidade configurada.
- O programa de bancada grava o limite de torque no atuador, lê de volta para conferir, e liga a proteção do próprio atuador contra falta de comando (0,2 s) antes de ligar o motor.
- Fora do simulado, os comandos que ligam o motor exigem `--confirmo`.

## O que está conferido

- **Quadros**: 35 testes automáticos. Dois comparam com o exemplo numérico do manual (leitura de parâmetro, seção 4.1.14); os outros conferem a montagem dos quadros contra a descrição do manual.
- **Laço**: roda a 250 Hz com seis atuadores simulados neste PC, com Windows. Em 20 s, 3 de 5.000 ciclos começaram mais de 2 ms atrasados (o pior, 3,3 ms). É o Windows tirando a vez do programa; o robô usa Ubuntu, onde isso ainda vai ser medido.
- **Proteções**: testadas no simulado (atuador que some, falha, temperatura, velocidade, limite de torque, falta de comando).

## O que não está conferido

- **Tudo o que depende do atuador**: se ele responde como o manual descreve, se o limite de torque vale no modo de operação, quanto tempo ele leva para responder.
- **Adaptador da RobStride** (`--serial`): o manual só dá o começo e o fim de cada quadro na porta serial. O miolo do formato veio de implementações abertas para esse adaptador e não foi testado.
- **CAN do Linux** (`--can`): compila, mas nunca rodou; não tenho Linux nem adaptador aqui.
- **Simulador**: é uma massa girando com atrito. Serve para ensaiar os programas; os números dele não dizem nada sobre o atuador real.

## Dependências

Uma só fora do .NET: `System.IO.Ports`, da Microsoft, para a porta serial. Usei a versão 4.7.0 porque já estava no cache deste PC e não quis baixar nada sem pedir. Ela é antiga; pode ser trocada pela atual.
