using System.Diagnostics;

namespace Humanoide.Atuadores.Barramentos;

/// <summary>
/// Um atuador de mentira: responde aos mesmos quadros e se move como uma massa girando com atrito.
/// Serve para ensaiar os programas e os testes sem nada ligado; não substitui a medida na bancada.
/// </summary>
public sealed class MotorSimulado
{
    public MotorSimulado(byte id, ModeloAtuador modelo)
    {
        Id = id;
        Modelo = modelo;
        LimiteDeTorque = modelo.TorqueMax;
        NumeroUnico = 0x5243_0000_0000_0000UL | id;
    }

    public byte Id { get; set; }
    public ModeloAtuador Modelo { get; }
    public ulong NumeroUnico { get; set; }

    public float Posicao;
    public float Velocidade;
    public float Temperatura = 30f;
    public float Tensao = 36f;
    public float LimiteDeTorque;
    public bool Habilitado;
    public Falhas Falhas;

    /// <summary>Inércia vista na saída, em kg·m².</summary>
    public float Inercia = 0.02f;

    /// <summary>Atrito viscoso, em N·m·s/rad.</summary>
    public float Atrito = 0.05f;

    /// <summary>Torque de fora em função da posição, em N·m. Por exemplo, um peso na alavanca.</summary>
    public Func<float, float>? TorqueExterno;

    /// <summary>Tempo sem comando até desligar, na unidade do atuador (20000 = 1 s). 0 desliga a proteção.</summary>
    public uint TempoLimiteSemComando;

    /// <summary>Torque que o motor aplicou no último passo, em N·m.</summary>
    public float TorqueAplicado { get; private set; }

    internal Comando Comando;
    internal double SegundosSemComando;

    /// <summary>Com o motor desligado, a alavanca fica parada, como se estivesse encostada num apoio.</summary>
    public bool ApoiadoQuandoDesligado;

    /// <summary>
    /// Põe um peso de <paramref name="kg"/> a <paramref name="metros"/> do eixo, com a alavanca horizontal na posição zero
    /// e apoiada enquanto o motor está desligado.
    /// </summary>
    public void PendurarPeso(float kg, float metros)
    {
        TorqueExterno = posicao => -kg * 9.81f * metros * MathF.Cos(posicao);
        Inercia += kg * metros * metros;
        ApoiadoQuandoDesligado = true;
    }

    internal void Avancar(double segundos)
    {
        const float Passo = 0.00025f;
        SegundosSemComando += segundos;
        if (Habilitado && TempoLimiteSemComando != 0 && SegundosSemComando > TempoLimiteSemComando / 20000.0)
            Habilitado = false;

        if (!Habilitado && ApoiadoQuandoDesligado)
        {
            Velocidade = 0f;
            TorqueAplicado = 0f;
            return;
        }

        float resto = (float)Math.Min(segundos, 0.05);
        while (resto > 0f)
        {
            float dt = MathF.Min(Passo, resto);
            resto -= dt;

            float torque = 0f;
            if (Habilitado)
            {
                torque = Comando.Kp * (Comando.Posicao - Posicao) + Comando.Kd * (Comando.Velocidade - Velocidade) + Comando.Torque;
                torque = Math.Clamp(torque, -LimiteDeTorque, LimiteDeTorque);
            }

            float externo = TorqueExterno?.Invoke(Posicao) ?? 0f;
            Velocidade += (torque + externo - Atrito * Velocidade) / Inercia * dt;
            Velocidade = Math.Clamp(Velocidade, -Modelo.VelocidadeMax, Modelo.VelocidadeMax);
            Posicao = Math.Clamp(Posicao + Velocidade * dt, -Modelo.PosicaoMax, Modelo.PosicaoMax);
            TorqueAplicado = torque;

            // Aquece com o quadrado do torque e esfria para 25 °C; chega a uns 70 °C no torque nominal.
            float aquecimento = 45f * (torque / Modelo.TorqueNominal) * (torque / Modelo.TorqueNominal);
            Temperatura += (25f + aquecimento - Temperatura) * dt / 120f;
        }
    }
}

/// <summary>Barramento com atuadores simulados. As respostas ficam prontas assim que o comando é enviado.</summary>
public sealed class BarramentoSimulado : IBarramentoCan
{
    private readonly List<MotorSimulado> _motores = new();
    private readonly Queue<QuadroCan> _respostas = new(64);
    private readonly Func<long> _relogio;
    private readonly long _frequencia;
    private long _ultimo;
    private long _enviados;

    public BarramentoSimulado() : this(Stopwatch.GetTimestamp, Stopwatch.Frequency)
    {
    }

    /// <summary>Com relógio próprio, para os testes avançarem o tempo na mão.</summary>
    public BarramentoSimulado(Func<long> relogio, long ticksPorSegundo)
    {
        _relogio = relogio;
        _frequencia = ticksPorSegundo;
        _ultimo = relogio();
    }

    public IReadOnlyList<MotorSimulado> Motores => _motores;

    /// <summary>Some com uma resposta a cada tantas, para ensaiar perda de quadros. 0 não perde nenhuma.</summary>
    public int PerderUmaACada { get; set; }

    public MotorSimulado Adicionar(byte id, ModeloAtuador modelo)
    {
        var m = new MotorSimulado(id, modelo);
        _motores.Add(m);
        return m;
    }

    public void Enviar(in QuadroCan quadro)
    {
        AvancarTempo();
        byte destino = (byte)quadro.Id;
        byte mestre = (byte)(quadro.Id >> 8);
        MotorSimulado? m = null;
        for (int i = 0; i < _motores.Count; i++)
            if (_motores[i].Id == destino) m = _motores[i];
        if (m is null) return;

        switch (Protocolo.Tipo(quadro))
        {
            case Protocolo.TipoIdentidade:
                Responder(Identidade(m));
                return;

            case Protocolo.TipoComando:
                mestre = Protocolo.MestrePadrao;
                m.Comando.Torque = Protocolo.DeU16((ushort)(quadro.Id >> 8), -m.Modelo.TorqueMax, m.Modelo.TorqueMax);
                m.Comando.Posicao = Protocolo.DeU16(quadro.LerU16BE(0), -m.Modelo.PosicaoMax, m.Modelo.PosicaoMax);
                m.Comando.Velocidade = Protocolo.DeU16(quadro.LerU16BE(2), -m.Modelo.VelocidadeMax, m.Modelo.VelocidadeMax);
                m.Comando.Kp = Protocolo.DeU16(quadro.LerU16BE(4), 0f, m.Modelo.KpMax);
                m.Comando.Kd = Protocolo.DeU16(quadro.LerU16BE(6), 0f, m.Modelo.KdMax);
                m.SegundosSemComando = 0;
                break;

            case Protocolo.TipoHabilitar:
                if (m.Falhas == Falhas.Nenhuma) m.Habilitado = true;
                m.SegundosSemComando = 0;
                break;

            case Protocolo.TipoParar:
                m.Habilitado = false;
                m.Comando = default;
                if (quadro[0] == 1) m.Falhas = Falhas.Nenhuma;
                break;

            case Protocolo.TipoMarcarZero:
                m.Posicao = 0f;
                break;

            case Protocolo.TipoMudarId:
                m.Id = (byte)(quadro.Id >> 16);
                Responder(Identidade(m));
                return;

            case Protocolo.TipoLerParametro:
                Responder(ValorDoParametro(m, mestre, quadro.LerU16LE(0)));
                return;

            case Protocolo.TipoEscreverParametro:
                EscreverParametro(m, quadro.LerU16LE(0), quadro);
                break;

            case Protocolo.TipoSalvar:
                break;

            default:
                return;
        }

        Responder(Retorno(m, mestre));
    }

    public bool TentarReceber(out QuadroCan quadro, int esperaMs)
    {
        AvancarTempo();
        return _respostas.TryDequeue(out quadro);
    }

    public void Dispose()
    {
    }

    private void AvancarTempo()
    {
        long agora = _relogio();
        double segundos = (agora - _ultimo) / (double)_frequencia;
        _ultimo = agora;
        if (segundos <= 0) return;
        for (int i = 0; i < _motores.Count; i++) _motores[i].Avancar(segundos);
    }

    private void Responder(in QuadroCan q)
    {
        _enviados++;
        if (PerderUmaACada > 0 && _enviados % PerderUmaACada == 0) return;
        _respostas.Enqueue(q);
    }

    private static QuadroCan Identidade(MotorSimulado m)
    {
        var q = new QuadroCan { Id = Protocolo.MontarId(Protocolo.TipoIdentidade, m.Id, 0xFE), Tamanho = 8 };
        q.EscreverU32LE(0, (uint)m.NumeroUnico);
        q.EscreverU32LE(4, (uint)(m.NumeroUnico >> 32));
        return q;
    }

    private static QuadroCan Retorno(MotorSimulado m, byte mestre)
    {
        ushort area = (ushort)(m.Id | ((byte)m.Falhas << 8) | ((m.Habilitado ? 2 : 0) << 14));
        var q = new QuadroCan { Id = Protocolo.MontarId(Protocolo.TipoRetorno, area, mestre), Tamanho = 8 };
        q.EscreverU16BE(0, Protocolo.ParaU16(m.Posicao, -m.Modelo.PosicaoMax, m.Modelo.PosicaoMax));
        q.EscreverU16BE(2, Protocolo.ParaU16(m.Velocidade, -m.Modelo.VelocidadeMax, m.Modelo.VelocidadeMax));
        q.EscreverU16BE(4, Protocolo.ParaU16(m.TorqueAplicado, -m.Modelo.TorqueMax, m.Modelo.TorqueMax));
        q.EscreverU16BE(6, (ushort)MathF.Round(m.Temperatura * 10f));
        return q;
    }

    private static QuadroCan ValorDoParametro(MotorSimulado m, byte mestre, ushort indice)
    {
        bool conhecido = true;
        uint valor = indice switch
        {
            Parametro.Posicao => BitConverter.SingleToUInt32Bits(m.Posicao),
            Parametro.Velocidade => BitConverter.SingleToUInt32Bits(m.Velocidade),
            Parametro.Tensao => BitConverter.SingleToUInt32Bits(m.Tensao),
            Parametro.LimiteDeTorque => BitConverter.SingleToUInt32Bits(m.LimiteDeTorque),
            Parametro.TempoLimiteSemComando => m.TempoLimiteSemComando,
            Parametro.ModoDeControle => 0,
            _ => Desconhecido(out conhecido),
        };
        var q = new QuadroCan
        {
            Id = Protocolo.MontarId(Protocolo.TipoLerParametro, (ushort)(m.Id | (conhecido ? 0 : 0x0100)), mestre),
            Tamanho = 8,
        };
        q.EscreverU16LE(0, indice);
        q.EscreverU32LE(4, valor);
        return q;
    }

    private static uint Desconhecido(out bool conhecido)
    {
        conhecido = false;
        return 0;
    }

    private static void EscreverParametro(MotorSimulado m, ushort indice, in QuadroCan q)
    {
        switch (indice)
        {
            case Parametro.LimiteDeTorque:
                m.LimiteDeTorque = Math.Clamp(q.LerFloatLE(4), 0f, m.Modelo.TorqueMax);
                break;
            case Parametro.TempoLimiteSemComando:
                m.TempoLimiteSemComando = q.LerU32LE(4);
                break;
        }
    }
}
