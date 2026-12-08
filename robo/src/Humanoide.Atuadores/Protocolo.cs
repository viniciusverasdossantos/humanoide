namespace Humanoide.Atuadores;

/// <summary>
/// Protocolo de fábrica dos atuadores RobStride sobre CAN de 1 Mbps (manual, seção 4).
/// O identificador de 29 bits leva o tipo do quadro (bits 28 a 24), uma área de dados
/// (bits 23 a 8) e o endereço de destino (bits 7 a 0).
/// </summary>
public static class Protocolo
{
    public const byte TipoIdentidade = 0x00;
    public const byte TipoComando = 0x01;
    public const byte TipoRetorno = 0x02;
    public const byte TipoHabilitar = 0x03;
    public const byte TipoParar = 0x04;
    public const byte TipoMarcarZero = 0x06;
    public const byte TipoMudarId = 0x07;
    public const byte TipoLerParametro = 0x11;
    public const byte TipoEscreverParametro = 0x12;
    public const byte TipoFalha = 0x15;
    public const byte TipoSalvar = 0x16;

    /// <summary>Endereço do computador no barramento. É o que o manual usa nos exemplos.</summary>
    public const byte MestrePadrao = 0xFD;

    public static uint MontarId(byte tipo, ushort dados, byte destino) =>
        ((uint)(tipo & 0x1F) << 24) | ((uint)dados << 8) | destino;

    public static byte Tipo(in QuadroCan q) => (byte)((q.Id >> 24) & 0x1F);

    // ---- escalas -------------------------------------------------------------------------

    /// <summary>Converte um valor físico para 16 bits, como a função float_to_uint do manual.</summary>
    public static ushort ParaU16(float x, float min, float max)
    {
        if (float.IsNaN(x)) x = 0f;
        if (x > max) x = max;
        else if (x < min) x = min;
        return (ushort)((x - min) * 65535f / (max - min));
    }

    public static float DeU16(ushort v, float min, float max) => v * (max - min) / 65535f + min;

    // ---- quadros enviados ----------------------------------------------------------------

    private static QuadroCan Vazio(byte tipo, byte mestre, byte motor) =>
        new() { Id = MontarId(tipo, mestre, motor), Tamanho = 8 };

    /// <summary>Pergunta quem está no endereço <paramref name="motor"/> (tipo 0).</summary>
    public static QuadroCan PedirIdentidade(byte mestre, byte motor) => Vazio(TipoIdentidade, mestre, motor);

    /// <summary>Liga o motor (tipo 3). Ele responde com um quadro de retorno.</summary>
    public static QuadroCan Habilitar(byte mestre, byte motor) => Vazio(TipoHabilitar, mestre, motor);

    /// <summary>Desliga o motor (tipo 4). Com <paramref name="limparFalha"/>, também apaga a falha registrada.</summary>
    public static QuadroCan Parar(byte mestre, byte motor, bool limparFalha = false)
    {
        var q = Vazio(TipoParar, mestre, motor);
        if (limparFalha) q[0] = 1;
        return q;
    }

    /// <summary>Marca a posição atual como zero (tipo 6).</summary>
    public static QuadroCan MarcarZero(byte mestre, byte motor)
    {
        var q = Vazio(TipoMarcarZero, mestre, motor);
        q[0] = 1;
        return q;
    }

    /// <summary>Troca o endereço do atuador (tipo 7). Vale na hora.</summary>
    public static QuadroCan MudarId(byte mestre, byte motor, byte novoId) =>
        new() { Id = MontarId(TipoMudarId, (ushort)((novoId << 8) | mestre), motor), Tamanho = 8 };

    /// <summary>Comando do modo de operação (tipo 1). O torque direto vai dentro do identificador.</summary>
    public static QuadroCan Comando(ModeloAtuador m, byte motor, in Comando c)
    {
        var q = new QuadroCan
        {
            Id = MontarId(TipoComando, ParaU16(c.Torque, -m.TorqueMax, m.TorqueMax), motor),
            Tamanho = 8,
        };
        q.EscreverU16BE(0, ParaU16(c.Posicao, -m.PosicaoMax, m.PosicaoMax));
        q.EscreverU16BE(2, ParaU16(c.Velocidade, -m.VelocidadeMax, m.VelocidadeMax));
        q.EscreverU16BE(4, ParaU16(c.Kp, 0f, m.KpMax));
        q.EscreverU16BE(6, ParaU16(c.Kd, 0f, m.KdMax));
        return q;
    }

    /// <summary>Pede o valor de um parâmetro (tipo 17).</summary>
    public static QuadroCan LerParametro(byte mestre, byte motor, ushort indice)
    {
        var q = Vazio(TipoLerParametro, mestre, motor);
        q.EscreverU16LE(0, indice);
        return q;
    }

    /// <summary>Escreve um parâmetro de ponto flutuante (tipo 18). Perde-se ao desligar.</summary>
    public static QuadroCan EscreverParametro(byte mestre, byte motor, ushort indice, float valor)
    {
        var q = Vazio(TipoEscreverParametro, mestre, motor);
        q.EscreverU16LE(0, indice);
        q.EscreverFloatLE(4, valor);
        return q;
    }

    /// <summary>Escreve um parâmetro inteiro de 1, 2 ou 4 bytes (tipo 18). Perde-se ao desligar.</summary>
    public static QuadroCan EscreverParametroInteiro(byte mestre, byte motor, ushort indice, uint valor)
    {
        var q = Vazio(TipoEscreverParametro, mestre, motor);
        q.EscreverU16LE(0, indice);
        q.EscreverU32LE(4, valor);
        return q;
    }

    /// <summary>Grava na memória do atuador os parâmetros escritos (tipo 22).</summary>
    public static QuadroCan Salvar(byte mestre, byte motor)
    {
        var q = Vazio(TipoSalvar, mestre, motor);
        for (int i = 0; i < 8; i++) q[i] = (byte)(i + 1);
        return q;
    }

    // ---- quadros recebidos ---------------------------------------------------------------

    /// <summary>Lê um quadro de retorno (tipo 2) usando as escalas do modelo.</summary>
    public static bool TentarLerRetorno(in QuadroCan q, ModeloAtuador m, out Retorno r)
    {
        r = default;
        if (Tipo(q) != TipoRetorno || q.Tamanho < 8) return false;
        r.Mestre = (byte)q.Id;
        r.Motor = (byte)(q.Id >> 8);
        r.Falhas = (Falhas)((q.Id >> 16) & 0x3F);
        r.Modo = (ModoAtuador)((q.Id >> 22) & 0x3);
        r.Posicao = DeU16(q.LerU16BE(0), -m.PosicaoMax, m.PosicaoMax);
        r.Velocidade = DeU16(q.LerU16BE(2), -m.VelocidadeMax, m.VelocidadeMax);
        r.Torque = DeU16(q.LerU16BE(4), -m.TorqueMax, m.TorqueMax);
        r.Temperatura = q.LerU16BE(6) / 10f;
        return true;
    }

    /// <summary>De qual motor veio um quadro de retorno, sem converter o resto.</summary>
    public static bool TentarLerMotorDoRetorno(in QuadroCan q, out byte motor)
    {
        motor = (byte)(q.Id >> 8);
        return Tipo(q) == TipoRetorno;
    }

    /// <summary>Lê a resposta de um pedido de parâmetro (tipo 17). O valor vem cru, em 32 bits.</summary>
    public static bool TentarLerParametro(in QuadroCan q, out byte motor, out ushort indice, out uint valor, out bool leuCerto)
    {
        motor = (byte)(q.Id >> 8);
        leuCerto = ((q.Id >> 16) & 0xFF) == 0;
        indice = q.LerU16LE(0);
        valor = q.LerU32LE(4);
        return Tipo(q) == TipoLerParametro && q.Tamanho >= 8;
    }

    /// <summary>Lê a resposta de identidade (tipo 0): endereço e número único de 64 bits do atuador.</summary>
    public static bool TentarLerIdentidade(in QuadroCan q, out byte motor, out ulong numeroUnico)
    {
        motor = (byte)(q.Id >> 8);
        numeroUnico = q.LerU32LE(0) | ((ulong)q.LerU32LE(4) << 32);
        return Tipo(q) == TipoIdentidade && (byte)q.Id == 0xFE;
    }

    /// <summary>Lê o quadro de falha detalhada (tipo 21).</summary>
    public static bool TentarLerFalha(in QuadroCan q, out byte motor, out FalhasDetalhadas falhas, out uint avisos)
    {
        motor = (byte)(q.Id >> 8);
        falhas = (FalhasDetalhadas)q.LerU32LE(0);
        avisos = q.LerU32LE(4);
        return Tipo(q) == TipoFalha && q.Tamanho >= 8;
    }
}

/// <summary>Falhas do quadro tipo 21 (manual, seção 4.1.8).</summary>
[Flags]
public enum FalhasDetalhadas : uint
{
    Nenhuma = 0,
    Sobretemperatura = 1u << 0,
    ChipDoDriver = 1u << 1,
    TensaoBaixa = 1u << 2,
    TensaoAlta = 1u << 3,
    SobrecorrenteFaseB = 1u << 4,
    SobrecorrenteFaseC = 1u << 5,
    EncoderNaoCalibrado = 1u << 7,
    Identificacao = 1u << 8,
    PosicaoInicial = 1u << 9,
    SobrecargaTravado = 1u << 14,
    SobrecorrenteFaseA = 1u << 16,
}
