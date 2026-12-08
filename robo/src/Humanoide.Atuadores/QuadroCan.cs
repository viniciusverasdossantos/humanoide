using System.Buffers.Binary;

namespace Humanoide.Atuadores;

/// <summary>
/// Quadro CAN estendido (identificador de 29 bits) com até 8 bytes de dados.
/// É uma estrutura sem ponteiros, para circular pelo laço de controle sem alocar memória.
/// </summary>
public struct QuadroCan : IEquatable<QuadroCan>
{
    /// <summary>Identificador de 29 bits.</summary>
    public uint Id;

    /// <summary>Número de bytes de dados, de 0 a 8.</summary>
    public byte Tamanho;

    // O byte 0 dos dados fica nos 8 bits menos significativos.
    private ulong _dados;

    public QuadroCan(uint id, ReadOnlySpan<byte> dados)
    {
        if (dados.Length > 8) throw new ArgumentException("Um quadro CAN leva no máximo 8 bytes.", nameof(dados));
        Id = id & 0x1FFF_FFFF;
        Tamanho = (byte)dados.Length;
        _dados = 0;
        for (int i = 0; i < dados.Length; i++) this[i] = dados[i];
    }

    public byte this[int i]
    {
        readonly get => (byte)(_dados >> (8 * i));
        set => _dados = (_dados & ~(0xFFUL << (8 * i))) | ((ulong)value << (8 * i));
    }

    /// <summary>Copia os dados para <paramref name="destino"/> (pelo menos 8 bytes).</summary>
    public readonly void CopiarDados(Span<byte> destino) => BinaryPrimitives.WriteUInt64LittleEndian(destino, _dados);

    /// <summary>Valor de 16 bits com o byte mais significativo primeiro, a partir do byte <paramref name="i"/>.</summary>
    public readonly ushort LerU16BE(int i) => (ushort)((this[i] << 8) | this[i + 1]);

    public void EscreverU16BE(int i, ushort v)
    {
        this[i] = (byte)(v >> 8);
        this[i + 1] = (byte)v;
    }

    /// <summary>Valor de 16 bits com o byte menos significativo primeiro.</summary>
    public readonly ushort LerU16LE(int i) => (ushort)(this[i] | (this[i + 1] << 8));

    public void EscreverU16LE(int i, ushort v)
    {
        this[i] = (byte)v;
        this[i + 1] = (byte)(v >> 8);
    }

    /// <summary>Valor de 32 bits com o byte menos significativo primeiro.</summary>
    public readonly uint LerU32LE(int i) => (uint)(_dados >> (8 * i));

    public void EscreverU32LE(int i, uint v)
    {
        for (int k = 0; k < 4; k++) this[i + k] = (byte)(v >> (8 * k));
    }

    public readonly float LerFloatLE(int i) => BitConverter.UInt32BitsToSingle(LerU32LE(i));

    public void EscreverFloatLE(int i, float v) => EscreverU32LE(i, BitConverter.SingleToUInt32Bits(v));

    public readonly bool Equals(QuadroCan o) => Id == o.Id && Tamanho == o.Tamanho && _dados == o._dados;

    public override readonly bool Equals(object? obj) => obj is QuadroCan o && Equals(o);

    public override readonly int GetHashCode() => HashCode.Combine(Id, Tamanho, _dados);

    public static bool operator ==(QuadroCan a, QuadroCan b) => a.Equals(b);

    public static bool operator !=(QuadroCan a, QuadroCan b) => !a.Equals(b);

    public override readonly string ToString()
    {
        Span<byte> b = stackalloc byte[8];
        CopiarDados(b);
        return $"{Id:X8} [{Tamanho}] {Convert.ToHexString(b[..Tamanho])}";
    }
}
