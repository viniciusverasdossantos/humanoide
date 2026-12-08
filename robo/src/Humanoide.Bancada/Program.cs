using System.Globalization;
using Humanoide.Atuadores;
using Humanoide.Atuadores.Barramentos;
using Humanoide.Bancada;

Console.OutputEncoding = System.Text.Encoding.UTF8;
CultureInfo.DefaultThreadCurrentCulture = CultureInfo.GetCultureInfo("pt-BR");
CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("pt-BR");

const string Ajuda = """
    Bancada de teste dos atuadores RobStride.

    Uso: bancada <ligação> <comando> [opções]

    Ligação (uma das três):
      --simulado            atuadores de mentira, para ensaiar sem nada ligado
      --serial COM5         adaptador USB para CAN da RobStride (no Linux, /dev/ttyUSB0)
      --can can0            CAN nativo do Linux

    Comandos:
      procurar              lista os atuadores que respondem nos endereços de 1 a 127
      estado                lê tensão, posição, velocidade e temperatura, sem ligar o motor
      zero                  marca a posição atual como zero
      laco                  mede o laço de controle com o motor desligado
      segurar               liga o motor e segura a posição em que ele está
      torque                liga o motor e aplica um torque constante

    Opções:
      --motores 1:rs06,2:rs00   endereço e modelo de cada atuador (rs00 ou rs06)
      --segundos N              duração (padrão: 10; no torque, 3)
      --hz N                    frequência do laço (padrão: 250)
      --torque-max N            limite de torque gravado no atuador, em N·m (padrão: 1)
      --kp N  --kd N            rigidez e amortecimento (segurar: 20 e 1; torque: 0 e 0,5)
      --nm N                    torque pedido no comando torque, em N·m
      --rampa N                 segundos para chegar ao torque pedido (padrão: 1)
      --vel-max N               desliga se a velocidade passar disto, em rad/s (padrão: 3)
      --temp-max N              desliga se a temperatura passar disto, em °C (padrão: 80)
      --csv arquivo.csv         grava as medidas a 50 amostras por segundo
      --peso N                  só no simulado: quilos pendurados a 250 mm do eixo
      --confirmo                obrigatório para segurar e torque fora do simulado
    """;

try
{
    var op = Opcoes.Ler(args);
    if (op.Comando.Length == 0 || op.Tem("ajuda"))
    {
        Console.WriteLine(Ajuda);
        return 0;
    }

    using var cancelar = new CancellationTokenSource();
    Console.CancelKeyPress += (_, e) =>
    {
        e.Cancel = true;
        cancelar.Cancel();
    };

    using IBarramentoCan barramento = AbrirBarramento(op);
    var cliente = new ClienteAtuadores(barramento);

    return op.Comando switch
    {
        "procurar" => Procurar(cliente),
        "estado" => Estado(cliente, op),
        "zero" => Zero(cliente, op),
        "laco" or "laço" => Laco(barramento, cliente, op, cancelar.Token),
        "segurar" => Mover(barramento, cliente, op, cancelar.Token, comTorque: false),
        "torque" => Mover(barramento, cliente, op, cancelar.Token, comTorque: true),
        _ => throw new ArgumentException($"Comando desconhecido: {op.Comando}. Rode sem argumentos para ver a ajuda."),
    };
}
catch (Exception e) when (e is ArgumentException or IOException or UnauthorizedAccessException or PlatformNotSupportedException)
{
    Console.Error.WriteLine("Erro: " + e.Message);
    return 2;
}

static IBarramentoCan AbrirBarramento(Opcoes op)
{
    if (op.Tem("simulado"))
    {
        var sim = new BarramentoSimulado();
        var motores = op.Tem("motores") || op.Tem("motor")
            ? op.Motores()
            : [new Atuador(1, ModeloAtuador.RobStride06), new Atuador(2, ModeloAtuador.RobStride00)];
        foreach (var a in motores)
        {
            var m = sim.Adicionar(a.Id, a.Modelo);
            if (op.Tem("peso")) m.PendurarPeso((float)op.Numero("peso", 0), 0.25f);
        }

        Console.WriteLine("Ligação: simulada. Os números abaixo não vêm de um atuador de verdade.");
        return sim;
    }

    if (op.Texto("serial") is { } porta)
    {
        try
        {
            return new BarramentoSerialRobStride(porta);
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            throw new IOException($"Não consegui abrir a porta {porta}. Confira o nome no Gerenciador de Dispositivos e se outro programa está usando a porta.");
        }
    }

    if (op.Texto("can") is { } nome) return new BarramentoSocketCan(nome);
    throw new ArgumentException("Faltou a ligação: --simulado, --serial COM5 ou --can can0.");
}

static int Procurar(ClienteAtuadores cliente)
{
    var achados = cliente.Procurar();
    if (achados.Count == 0)
    {
        Console.WriteLine("Nenhum atuador respondeu. Confira a alimentação, os fios de CAN e o resistor de 120 Ω.");
        return 1;
    }

    foreach (var (id, numero) in achados) Console.WriteLine($"Endereço {id}: número único {numero:X16}");
    return 0;
}

static int Estado(ClienteAtuadores cliente, Opcoes op)
{
    int erros = 0;
    foreach (var a in op.Motores())
    {
        // Parar sem limpar falha não mexe em nada e devolve um quadro de retorno.
        if (!cliente.Parar(a))
        {
            Console.WriteLine($"{a.Nome}: sem resposta.");
            erros++;
            continue;
        }

        string tensao = cliente.LerParametro(a, Parametro.Tensao, out float v) ? $"{v:F1} V" : "não respondeu";
        string limite = cliente.LerParametro(a, Parametro.LimiteDeTorque, out float lt) ? $"{lt:F1} N·m" : "não respondeu";
        Console.WriteLine($"{a.Nome}: {Descrever(a.Estado)}; tensão {tensao}; limite de torque {limite}");
    }

    return erros == 0 ? 0 : 1;
}

static int Zero(ClienteAtuadores cliente, Opcoes op)
{
    var a = op.Motores()[0];
    if (!cliente.MarcarZero(a))
    {
        Console.WriteLine($"{a.Nome}: sem resposta.");
        return 1;
    }

    Console.WriteLine($"{a.Nome}: zero marcado. {Descrever(a.Estado)}");
    return 0;
}

static int Laco(IBarramentoCan barramento, ClienteAtuadores cliente, Opcoes op, CancellationToken cancelar)
{
    var motores = op.Motores();
    foreach (var a in motores)
    {
        if (cliente.Parar(a)) continue;
        Console.WriteLine($"{a.Nome}: sem resposta.");
        return 1;
    }

    // Comando todo zerado com o motor desligado: só mede a comunicação.
    foreach (var a in motores) a.Comando = default;
    var laco = new LacoDeControle(barramento, motores, op.Numero("hz", 250));
    double segundos = op.Numero("segundos", 10);
    Console.WriteLine($"Medindo o laço a {laco.Frequencia:F0} Hz por {segundos:F0} s com {motores.Count} atuador(es), motores desligados...");
    var r = ComPrioridade(() => laco.Executar(segundos, _ => { }, cancelar));
    Relatar(r, laco.Frequencia);
    return r.Limpo && r.Motivo == MotivoDaParada.TempoEsgotado ? 0 : 1;
}

static int Mover(IBarramentoCan barramento, ClienteAtuadores cliente, Opcoes op, CancellationToken cancelar, bool comTorque)
{
    var a = op.Motores()[0];
    bool simulado = barramento is BarramentoSimulado;
    double segundos = op.Numero("segundos", comTorque ? 3 : 10);
    float nm = (float)op.Numero("nm", 0);
    float rampa = (float)Math.Max(0.05, op.Numero("rampa", 1));
    float kp = (float)op.Numero("kp", comTorque ? 0 : 20);
    float kd = (float)op.Numero("kd", comTorque ? 0.5 : 1);
    float torqueMax = (float)op.Numero("torque-max", comTorque ? Math.Abs(nm) * 1.1 + 0.2 : 1);
    torqueMax = Math.Clamp(torqueMax, 0.1f, a.Modelo.TorqueMax);

    if (comTorque && !op.Tem("nm")) throw new ArgumentException("Faltou o torque: --nm 5");
    if (comTorque && Math.Abs(nm) > torqueMax) throw new ArgumentException($"O torque pedido ({nm} N·m) passa do limite ({torqueMax:F1} N·m).");

    Console.WriteLine(comTorque
        ? $"{a.Nome}: torque de {nm:F1} N·m por {segundos:F0} s, subindo em {rampa:F1} s; limite de {torqueMax:F1} N·m."
        : $"{a.Nome}: segurar a posição por {segundos:F0} s com rigidez {kp:F0} N·m/rad; limite de {torqueMax:F1} N·m.");
    if (!simulado && !op.Tem("confirmo"))
    {
        Console.WriteLine("Isto liga o motor. Confira que ninguém está no plano da alavanca e repita com --confirmo.");
        return 3;
    }

    if (!cliente.Parar(a, limparFalha: true))
    {
        Console.WriteLine("Sem resposta do atuador.");
        return 1;
    }

    if (!cliente.EscreverParametro(a, Parametro.LimiteDeTorque, torqueMax) ||
        !cliente.LerParametro(a, Parametro.LimiteDeTorque, out float gravado) || Math.Abs(gravado - torqueMax) > 0.05f)
    {
        Console.WriteLine("Não consegui gravar e conferir o limite de torque. Não liguei o motor.");
        return 1;
    }

    // Se o computador travar, o atuador se desliga sozinho em 0,2 s.
    if (!cliente.DefinirTempoLimiteSemComando(a, 0.2))
    {
        Console.WriteLine("Não consegui ligar a proteção contra falta de comando. Não liguei o motor.");
        return 1;
    }

    float posicaoInicial = a.Estado.Posicao;
    a.Comando = new Comando { Posicao = posicaoInicial, Kp = kp, Kd = kd };
    var laco = new LacoDeControle(barramento, [a], op.Numero("hz", 250))
    {
        VelocidadeMaxima = (float)op.Numero("vel-max", 3),
        TemperaturaMaxima = (float)op.Numero("temp-max", 80),
    };
    var registro = new Registro(segundos, 50);
    int passoDoRegistro = Math.Max(1, (int)(laco.Frequencia / 50));
    long ciclo = 0;
    int proximoAviso = 1;
    double somaTorque = 0, maiorTemperatura = 0, maiorErro = 0;
    long amostras = 0;

    if (!cliente.Habilitar(a))
    {
        Console.WriteLine("O atuador não confirmou que ligou.");
        cliente.Parar(a);
        return 1;
    }

    var r = ComPrioridade(() => laco.Executar(segundos, t =>
    {
        float subida = MathF.Min(1f, (float)t / rampa);
        a.Comando.Posicao = posicaoInicial;
        a.Comando.Kp = kp;   // o alvo é a posição em que o motor já está, então não há tranco ao ligar
        a.Comando.Kd = kd;
        a.Comando.Torque = comTorque ? nm * subida : 0f;

        if (a.TemEstado && t >= rampa)
        {
            somaTorque += a.Estado.Torque;
            amostras++;
            maiorErro = Math.Max(maiorErro, Math.Abs(a.Estado.Posicao - posicaoInicial));
        }

        maiorTemperatura = Math.Max(maiorTemperatura, a.Estado.Temperatura);
        if (ciclo++ % passoDoRegistro == 0) registro.Anotar(t, a.Comando, a.Estado);
        if (t >= proximoAviso)
        {
            proximoAviso++;
            Console.WriteLine($"  {t,5:F0} s  {Descrever(a.Estado)}");
        }
    }, cancelar));

    cliente.Parar(a);
    Console.WriteLine();
    Console.WriteLine(r.Motivo switch
    {
        MotivoDaParada.TempoEsgotado => "Terminou no tempo previsto. Motor desligado.",
        MotivoDaParada.Cancelado => "Interrompido pelo teclado. Motor desligado.",
        MotivoDaParada.SemResposta => "PAROU: o atuador deixou de responder. Motor desligado.",
        MotivoDaParada.FalhaDoAtuador => $"PAROU: o atuador acusou falha ({a.Estado.Falhas}; detalhe: {a.FalhasDetalhadas}). Motor desligado.",
        MotivoDaParada.Temperatura => $"PAROU: temperatura acima de {laco.TemperaturaMaxima:F0} °C. Motor desligado.",
        MotivoDaParada.Velocidade => $"PAROU: velocidade acima de {laco.VelocidadeMaxima:F1} rad/s. Motor desligado.",
        _ => "Parou. Motor desligado.",
    });
    if (amostras > 0)
    {
        Console.WriteLine($"Depois da rampa: torque médio {somaTorque / amostras:F2} N·m; maior desvio de posição {maiorErro * 180 / Math.PI:F1}°; maior temperatura {maiorTemperatura:F1} °C.");
    }

    Relatar(r, laco.Frequencia);
    if (op.Texto("csv") is { } caminho)
    {
        registro.Gravar(caminho);
        Console.WriteLine($"Medidas gravadas em {Path.GetFullPath(caminho)} ({registro.Amostras} amostras).");
    }

    return r.Motivo == MotivoDaParada.TempoEsgotado ? 0 : 1;
}

static ResultadoDoLaco ComPrioridade(Func<ResultadoDoLaco> rodar)
{
    var antes = Thread.CurrentThread.Priority;
    try
    {
        Thread.CurrentThread.Priority = ThreadPriority.Highest;
        return rodar();
    }
    finally
    {
        Thread.CurrentThread.Priority = antes;
    }
}

static void Relatar(ResultadoDoLaco r, double hz)
{
    double periodoMs = 1000.0 / hz;
    Console.WriteLine($"Laço: {r.Ciclos} ciclos em {r.Segundos:F1} s ({r.FrequenciaMedida:F1} Hz).");
    Console.WriteLine($"  Ida e volta: média {r.IdaEVoltaMediaMs:F2} ms; 99% abaixo de {r.IdaEVoltaP99Ms:F2} ms; máxima {r.IdaEVoltaMaximaMs:F2} ms (o período é de {periodoMs:F1} ms).");
    Console.WriteLine($"  Maior atraso no começo de um ciclo: {r.MaiorAtrasoMs:F2} ms; ciclos atrasados: {r.CiclosAtrasados}; respostas perdidas: {r.RespostasPerdidas}.");
}

static string Descrever(in Retorno e)
{
    string falhas = e.Falhas == Falhas.Nenhuma ? "sem falha" : $"FALHA: {e.Falhas}";
    return $"posição {e.Posicao * 180 / MathF.PI,7:F1}°  velocidade {e.Velocidade,6:F2} rad/s  torque {e.Torque,6:F2} N·m  {e.Temperatura:F1} °C  {e.Modo.ToString().ToLowerInvariant()}  {falhas}";
}
