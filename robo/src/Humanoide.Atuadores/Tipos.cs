namespace Humanoide.Atuadores;

/// <summary>
/// Comando do modo de operação: o atuador calcula
/// torque = Kp × (posição pedida − posição) + Kd × (velocidade pedida − velocidade) + torque direto.
/// </summary>
public struct Comando
{
    /// <summary>Posição pedida, em radianos.</summary>
    public float Posicao;

    /// <summary>Velocidade pedida, em rad/s.</summary>
    public float Velocidade;

    /// <summary>Rigidez, em N·m/rad.</summary>
    public float Kp;

    /// <summary>Amortecimento, em N·m·s/rad.</summary>
    public float Kd;

    /// <summary>Torque somado direto, em N·m.</summary>
    public float Torque;
}

/// <summary>Estado em que o atuador diz estar (bits 22 e 23 do quadro de retorno).</summary>
public enum ModoAtuador : byte
{
    Parado = 0,
    Calibrando = 1,
    Rodando = 2,
}

/// <summary>Falhas resumidas que vêm em todo quadro de retorno (bits 16 a 21).</summary>
[Flags]
public enum Falhas : byte
{
    Nenhuma = 0,
    TensaoBaixa = 1 << 0,
    Sobrecorrente = 1 << 1,
    Sobretemperatura = 1 << 2,
    EncoderMagnetico = 1 << 3,
    SobrecargaTravado = 1 << 4,
    NaoCalibrado = 1 << 5,
}

/// <summary>Quadro de retorno (tipo 2), já convertido para unidades físicas.</summary>
public struct Retorno
{
    public byte Motor;
    public byte Mestre;

    /// <summary>Posição da saída, em radianos, de −12,57 a 12,57.</summary>
    public float Posicao;

    /// <summary>Velocidade da saída, em rad/s.</summary>
    public float Velocidade;

    /// <summary>Torque estimado pelo atuador, em N·m.</summary>
    public float Torque;

    /// <summary>Temperatura, em °C.</summary>
    public float Temperatura;

    public Falhas Falhas;
    public ModoAtuador Modo;
}

/// <summary>Índices dos parâmetros lidos e escritos pelos quadros 17 e 18 (seção 4.1.13 do manual).</summary>
public static class Parametro
{
    /// <summary>0 operação, 1 posição com perfil, 2 velocidade, 3 corrente, 5 posição direta. Um byte.</summary>
    public const ushort ModoDeControle = 0x7005;
    public const ushort CorrentePedida = 0x7006;
    public const ushort VelocidadePedida = 0x700A;

    /// <summary>Limite de torque, em N·m.</summary>
    public const ushort LimiteDeTorque = 0x700B;
    public const ushort PosicaoPedida = 0x7016;
    public const ushort LimiteDeVelocidade = 0x7017;
    public const ushort LimiteDeCorrente = 0x7018;

    /// <summary>Posição da saída, em radianos. Só leitura.</summary>
    public const ushort Posicao = 0x7019;

    /// <summary>Corrente filtrada, em A. Só leitura.</summary>
    public const ushort Corrente = 0x701A;

    /// <summary>Velocidade da saída, em rad/s. Só leitura.</summary>
    public const ushort Velocidade = 0x701B;

    /// <summary>Tensão de alimentação, em V. Só leitura.</summary>
    public const ushort Tensao = 0x701C;

    /// <summary>Tempo sem comando até o atuador se desligar sozinho; 20000 vale 1 s e 0 desliga a proteção. Inteiro de 32 bits.</summary>
    public const ushort TempoLimiteSemComando = 0x7028;

    /// <summary>0: ao ligar, posição de 0 a 2π; 1: de −π a π. Um byte.</summary>
    public const ushort FaixaDoZero = 0x7029;
}
