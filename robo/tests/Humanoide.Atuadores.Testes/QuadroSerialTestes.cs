using Humanoide.Atuadores;
using Humanoide.Atuadores.Barramentos;

namespace Humanoide.Atuadores.Testes;

public class QuadroSerialTestes
{
    [Fact]
    public void Codificar_SegueOFormatoDoAdaptador()
    {
        // Escrever o parâmetro 0x7005 no motor 1: identificador 0x1200FD01.
        var q = new QuadroCan(0x1200FD01, new byte[] { 0x05, 0x70, 0, 0, 1, 0, 0, 0 });
        var b = new byte[QuadroSerial.TamanhoMaximo];
        int n = QuadroSerial.Codificar(q, b);
        Assert.Equal(
            new byte[] { 0x41, 0x54, 0x90, 0x07, 0xE8, 0x0C, 0x08, 0x05, 0x70, 0, 0, 1, 0, 0, 0, 0x0D, 0x0A },
            b[..n]);
    }

    [Fact]
    public void Decodificar_DesfazOCodificar()
    {
        var q = Protocolo.Comando(ModeloAtuador.RobStride06, 7, new Comando { Posicao = 1.5f, Kp = 40, Kd = 2, Torque = -3 });
        var b = new byte[QuadroSerial.TamanhoMaximo];
        int n = QuadroSerial.Codificar(q, b);
        Assert.True(QuadroSerial.TentarDecodificar(b.AsSpan(0, n), out var lido, out int consumidos));
        Assert.Equal(n, consumidos);
        Assert.Equal(q, lido);
    }

    [Fact]
    public void Decodificar_PulaLixoEEsperaOResto()
    {
        var q = Protocolo.Habilitar(0xFD, 2);
        var quadro = new byte[QuadroSerial.TamanhoMaximo];
        int n = QuadroSerial.Codificar(q, quadro);
        byte[] fluxo = [.. "OK\r\n"u8, .. quadro.AsSpan(0, n), .. quadro.AsSpan(0, 5)];

        Assert.True(QuadroSerial.TentarDecodificar(fluxo, out var lido, out int consumidos));
        Assert.Equal(q, lido);
        Assert.Equal(4 + n, consumidos);

        // Sobrou meio quadro: não devolve nada e não joga fora o que já chegou.
        Assert.False(QuadroSerial.TentarDecodificar(fluxo.AsSpan(consumidos), out _, out int descartaveis));
        Assert.Equal(0, descartaveis);
    }

    [Fact]
    public void Decodificar_DescartaLixoSemCabecalho()
    {
        Assert.False(QuadroSerial.TentarDecodificar("OK\r\n"u8, out _, out int consumidos));
        Assert.Equal(4, consumidos);
        Assert.False(QuadroSerial.TentarDecodificar("xyzA"u8, out _, out consumidos));
        Assert.Equal(3, consumidos);   // guarda o "A", que pode ser o começo de um cabeçalho
    }

    [Fact]
    public void Decodificar_DadosComATNoMeioNaoConfundem()
    {
        var q = new QuadroCan(0x0200017F, new byte[] { 0x41, 0x54, 0x41, 0x54, 0x0D, 0x0A, 0x41, 0x54 });
        var b = new byte[QuadroSerial.TamanhoMaximo * 2];
        int n = QuadroSerial.Codificar(q, b);
        n += QuadroSerial.Codificar(q, b.AsSpan(n));
        Assert.True(QuadroSerial.TentarDecodificar(b.AsSpan(0, n), out var a, out int c1));
        Assert.True(QuadroSerial.TentarDecodificar(b.AsSpan(c1, n - c1), out var d, out _));
        Assert.Equal(q, a);
        Assert.Equal(q, d);
    }
}
