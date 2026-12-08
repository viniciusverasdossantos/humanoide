using System.Diagnostics;
using System.Runtime;
using Humanoide.Atuadores.Barramentos;

namespace Humanoide.Atuadores;

public enum MotivoDaParada
{
    TempoEsgotado,
    Cancelado,
    SemResposta,
    FalhaDoAtuador,
    Temperatura,
    Velocidade,
    Pedido,
}

/// <summary>O que o laço mediu enquanto rodou.</summary>
public sealed class ResultadoDoLaco
{
    public MotivoDaParada Motivo { get; internal set; }

    /// <summary>Atuador que causou a parada, quando houve um.</summary>
    public Atuador? Atuador { get; internal set; }

    public long Ciclos { get; internal set; }
    public double Segundos { get; internal set; }
    public double FrequenciaMedida => Segundos > 0 ? Ciclos / Segundos : 0;

    /// <summary>Ciclos que começaram mais de meio período atrasados.</summary>
    public long CiclosAtrasados { get; internal set; }

    /// <summary>Maior atraso no começo de um ciclo, em ms.</summary>
    public double MaiorAtrasoMs { get; internal set; }

    /// <summary>Respostas que não chegaram dentro do ciclo, somando todos os atuadores.</summary>
    public long RespostasPerdidas { get; internal set; }

    /// <summary>Tempo entre mandar os comandos e receber a última resposta do ciclo, em ms.</summary>
    public double IdaEVoltaMediaMs { get; internal set; }

    public double IdaEVoltaP99Ms { get; internal set; }
    public double IdaEVoltaMaximaMs { get; internal set; }

    /// <summary>Verdadeiro se nenhum ciclo atrasou e nenhuma resposta se perdeu.</summary>
    public bool Limpo => CiclosAtrasados == 0 && RespostasPerdidas == 0;
}

/// <summary>
/// Laço de tempo fixo: a cada ciclo chama o passo de controle, manda um comando para cada atuador
/// e recolhe os retornos. Não aloca memória dentro do laço. Roda na thread de quem chama.
/// </summary>
public sealed class LacoDeControle
{
    private const int FaixasDoHistograma = 400;      // de 25 em 25 µs, até 10 ms
    private const double MicrosPorFaixa = 25.0;

    private readonly IBarramentoCan _barramento;
    private readonly Atuador[] _atuadores;
    private readonly bool[] _pendente;
    private readonly long[] _histograma = new long[FaixasDoHistograma];
    private readonly byte _mestre;
    private volatile bool _pararPedido;

    public LacoDeControle(IBarramentoCan barramento, IReadOnlyList<Atuador> atuadores, double frequencia = 250, byte mestre = Protocolo.MestrePadrao)
    {
        if (frequencia is < 1 or > 2000) throw new ArgumentOutOfRangeException(nameof(frequencia));
        _barramento = barramento;
        _atuadores = atuadores.ToArray();
        _pendente = new bool[_atuadores.Length];
        _mestre = mestre;
        Frequencia = frequencia;
    }

    public double Frequencia { get; }

    /// <summary>Para tudo se algum atuador passar desta temperatura, em °C.</summary>
    public float TemperaturaMaxima { get; set; } = 80f;

    /// <summary>Para tudo se algum atuador passar desta velocidade, em rad/s.</summary>
    public float VelocidadeMaxima { get; set; } = float.PositiveInfinity;

    /// <summary>Para tudo se um atuador ficar este número de ciclos seguidos sem responder.</summary>
    public int CiclosSemRespostaMax { get; set; } = 10;

    /// <summary>Fração do período em que o laço espera pelas respostas antes de seguir.</summary>
    public double FracaoParaRespostas { get; set; } = 0.7;

    /// <summary>Desliga os atuadores quando o laço termina, por qualquer motivo.</summary>
    public bool PararAoSair { get; set; } = true;

    /// <summary>Pede que o laço termine no fim do ciclo atual. Pode ser chamado de outra thread ou de dentro do passo.</summary>
    public void Parar() => _pararPedido = true;

    /// <summary>
    /// Roda por <paramref name="segundos"/>. O <paramref name="passo"/> recebe o tempo desde o início,
    /// lê <see cref="Atuador.Estado"/> e escreve <see cref="Atuador.Comando"/>.
    /// </summary>
    public ResultadoDoLaco Executar(double segundos, Action<double> passo, CancellationToken cancelamento = default)
    {
        var r = new ResultadoDoLaco { Motivo = MotivoDaParada.TempoEsgotado };
        Array.Clear(_histograma);
        _pararPedido = false;
        foreach (var a in _atuadores) a.CiclosSemResposta = 0;

        long freq = Stopwatch.Frequency;
        long periodo = (long)(freq / Frequencia);
        long janela = (long)(periodo * FracaoParaRespostas);
        long somaIdaEVolta = 0, maiorIdaEVolta = 0, ciclosCompletos = 0, maiorAtraso = 0;

        var latenciaAnterior = GCSettings.LatencyMode;
        using var relogio = new RelogioFino();
        long inicio = Stopwatch.GetTimestamp();
        long proximo = inicio;
        long agora = inicio;

        try
        {
            GCSettings.LatencyMode = GCLatencyMode.SustainedLowLatency;
            while (true)
            {
                agora = Stopwatch.GetTimestamp();
                long atraso = agora - proximo;
                if (atraso > maiorAtraso) maiorAtraso = atraso;
                if (atraso > periodo / 2) r.CiclosAtrasados++;

                double t = (agora - inicio) / (double)freq;
                if (t >= segundos) break;
                if (cancelamento.IsCancellationRequested)
                {
                    r.Motivo = MotivoDaParada.Cancelado;
                    break;
                }

                if (_pararPedido)
                {
                    r.Motivo = MotivoDaParada.Pedido;
                    break;
                }

                passo(t);

                for (int i = 0; i < _atuadores.Length; i++)
                {
                    var a = _atuadores[i];
                    _pendente[i] = true;
                    _barramento.Enviar(Protocolo.Comando(a.Modelo, a.Id, a.Comando));
                }

                long envio = Stopwatch.GetTimestamp();
                long limite = envio + janela;
                int faltam = _atuadores.Length;
                while (faltam > 0)
                {
                    long resto = limite - Stopwatch.GetTimestamp();
                    if (resto <= 0) break;
                    int ms = (int)(resto * 1000 / freq);
                    if (!_barramento.TentarReceber(out var q, ms))
                    {
                        if (_barramento is BarramentoSimulado) break;
                        if (ms == 0) Thread.SpinWait(30);
                        continue;
                    }

                    if (Receber(q)) faltam--;
                }

                if (faltam == 0)
                {
                    long idaEVolta = Stopwatch.GetTimestamp() - envio;
                    somaIdaEVolta += idaEVolta;
                    if (idaEVolta > maiorIdaEVolta) maiorIdaEVolta = idaEVolta;
                    int faixa = (int)(idaEVolta * 1_000_000.0 / freq / MicrosPorFaixa);
                    _histograma[Math.Min(faixa, FaixasDoHistograma - 1)]++;
                    ciclosCompletos++;
                }

                r.Ciclos++;
                if (Conferir(r)) break;

                proximo += periodo;
                long depois = Stopwatch.GetTimestamp();
                if (depois > proximo) proximo = depois;   // estourou o período: recomeça a contar daqui
                else relogio.EsperarAte(proximo);
            }
        }
        finally
        {
            GCSettings.LatencyMode = latenciaAnterior;
            if (PararAoSair) DesligarTodos();
        }

        r.Segundos = (agora - inicio) / (double)freq;
        r.MaiorAtrasoMs = maiorAtraso * 1000.0 / freq;
        r.IdaEVoltaMaximaMs = maiorIdaEVolta * 1000.0 / freq;
        r.IdaEVoltaMediaMs = ciclosCompletos > 0 ? somaIdaEVolta * 1000.0 / freq / ciclosCompletos : 0;
        r.IdaEVoltaP99Ms = Percentil(0.99, ciclosCompletos);
        return r;
    }

    private bool Receber(in QuadroCan q)
    {
        if (Protocolo.TentarLerMotorDoRetorno(q, out byte motor))
        {
            for (int i = 0; i < _atuadores.Length; i++)
            {
                var a = _atuadores[i];
                if (a.Id != motor || !Protocolo.TentarLerRetorno(q, a.Modelo, out var estado)) continue;
                a.Estado = estado;
                a.TemEstado = true;
                if (!_pendente[i]) return false;
                _pendente[i] = false;
                a.CiclosSemResposta = 0;
                return true;
            }
        }
        else if (Protocolo.TentarLerFalha(q, out motor, out var falhas, out _))
        {
            for (int i = 0; i < _atuadores.Length; i++)
                if (_atuadores[i].Id == motor) _atuadores[i].FalhasDetalhadas = falhas;
        }

        return false;
    }

    /// <summary>Confere as condições de parada. Devolve verdadeiro se o laço tem de terminar.</summary>
    private bool Conferir(ResultadoDoLaco r)
    {
        for (int i = 0; i < _atuadores.Length; i++)
        {
            var a = _atuadores[i];
            if (_pendente[i])
            {
                a.CiclosSemResposta++;
                a.RespostasPerdidas++;
                r.RespostasPerdidas++;
                if (a.CiclosSemResposta >= CiclosSemRespostaMax) return Terminar(r, MotivoDaParada.SemResposta, a);
                continue;
            }

            if (a.Estado.Falhas != Falhas.Nenhuma) return Terminar(r, MotivoDaParada.FalhaDoAtuador, a);
            if (a.Estado.Temperatura > TemperaturaMaxima) return Terminar(r, MotivoDaParada.Temperatura, a);
            if (MathF.Abs(a.Estado.Velocidade) > VelocidadeMaxima) return Terminar(r, MotivoDaParada.Velocidade, a);
        }

        return false;
    }

    private static bool Terminar(ResultadoDoLaco r, MotivoDaParada motivo, Atuador a)
    {
        r.Motivo = motivo;
        r.Atuador = a;
        return true;
    }

    private void DesligarTodos()
    {
        // Duas vezes, porque um quadro perdido aqui deixaria um motor ligado.
        for (int vez = 0; vez < 2; vez++)
        {
            foreach (var a in _atuadores)
            {
                try
                {
                    _barramento.Enviar(Protocolo.Parar(_mestre, a.Id));
                }
                catch (IOException)
                {
                }
            }

            while (_barramento.TentarReceber(out var q, 2)) Receber(q);
        }
    }

    private double Percentil(double fracao, long total)
    {
        if (total == 0) return 0;
        long alvo = (long)Math.Ceiling(total * fracao);
        long soma = 0;
        for (int i = 0; i < FaixasDoHistograma; i++)
        {
            soma += _histograma[i];
            if (soma >= alvo) return (i + 1) * MicrosPorFaixa / 1000.0;
        }

        return FaixasDoHistograma * MicrosPorFaixa / 1000.0;
    }
}
