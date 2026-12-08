namespace Humanoide.Atuadores;

/// <summary>
/// Escalas que cada modelo usa para pôr posição, velocidade, torque e ganhos em 16 bits.
/// Os valores são os dos manuais do fabricante, versão 260713, seções 4.1.2 e 4.4.
/// </summary>
public sealed record ModeloAtuador(
    string Nome,
    float PosicaoMax,
    float VelocidadeMax,
    float TorqueMax,
    float KpMax,
    float KdMax,
    float TorqueNominal)
{
    /// <summary>RobStride 00: 14 N·m de pico, 33 rad/s.</summary>
    public static readonly ModeloAtuador RobStride00 = new("RobStride 00", 12.57f, 33f, 14f, 500f, 5f, 5f);

    /// <summary>RobStride 06: 36 N·m de pico, 50 rad/s.</summary>
    public static readonly ModeloAtuador RobStride06 = new("RobStride 06", 12.57f, 50f, 36f, 5000f, 100f, 11f);

    /// <summary>Aceita "rs00", "00", "rs06" ou "06".</summary>
    public static ModeloAtuador PorNome(string nome) => nome.Trim().ToLowerInvariant() switch
    {
        "rs00" or "00" or "robstride00" => RobStride00,
        "rs06" or "06" or "robstride06" => RobStride06,
        _ => throw new ArgumentException($"Modelo desconhecido: {nome}. Use rs00 ou rs06."),
    };

    public override string ToString() => Nome;
}
