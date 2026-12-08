using Humanoide.Atuadores;

namespace Humanoide.Atuadores.Testes;

public class ProtocoloTestes
{
    private static byte[] Dados(QuadroCan q)
    {
        var b = new byte[8];
        q.CopiarDados(b);
        return b;
    }

    [Fact]
    public void LerParametro_IgualAoExemploDoManual()
    {
        // Manual, seção 4.1.14: ler loc_kp (0x701E) do motor 0x7F a partir do mestre 0xFD.
        var q = Protocolo.LerParametro(0xFD, 0x7F, 0x701E);
        Assert.Equal(0x1100FD7Fu, q.Id);
        Assert.Equal(8, q.Tamanho);
        Assert.Equal(new byte[] { 0x1E, 0x70, 0, 0, 0, 0, 0, 0 }, Dados(q));
    }

    [Fact]
    public void RespostaDeParametro_IgualAoExemploDoManual()
    {
        // Resposta do mesmo exemplo: 1E 70 00 00 00 00 F0 41, que é 30,0 em ponto flutuante.
        var q = new QuadroCan(0x11007FFD, new byte[] { 0x1E, 0x70, 0, 0, 0, 0, 0xF0, 0x41 });
        Assert.True(Protocolo.TentarLerParametro(q, out byte motor, out ushort indice, out uint valor, out bool leuCerto));
        Assert.Equal(0x7F, motor);
        Assert.Equal(0x701E, indice);
        Assert.True(leuCerto);
        Assert.Equal(30f, BitConverter.UInt32BitsToSingle(valor));
    }

    [Fact]
    public void Habilitar_Parar_Zero_TemOTipoCerto()
    {
        Assert.Equal(0x0300FD01u, Protocolo.Habilitar(0xFD, 1).Id);
        Assert.Equal(0x0400FD01u, Protocolo.Parar(0xFD, 1).Id);
        Assert.Equal(0, Protocolo.Parar(0xFD, 1)[0]);
        Assert.Equal(1, Protocolo.Parar(0xFD, 1, limparFalha: true)[0]);
        var zero = Protocolo.MarcarZero(0xFD, 1);
        Assert.Equal(0x0600FD01u, zero.Id);
        Assert.Equal(1, zero[0]);
    }

    [Fact]
    public void MudarId_PoeONovoEnderecoNosBits16a23()
    {
        Assert.Equal(0x0705FD01u, Protocolo.MudarId(0xFD, 1, 5).Id);
    }

    [Fact]
    public void Comando_NoMeioDaEscala()
    {
        // Tudo em zero: posição, velocidade e torque caem no meio dos 16 bits; os ganhos, em zero.
        var q = Protocolo.Comando(ModeloAtuador.RobStride06, 3, default);
        Assert.Equal(0x017FFF03u, q.Id);
        Assert.Equal(new byte[] { 0x7F, 0xFF, 0x7F, 0xFF, 0, 0, 0, 0 }, Dados(q));
    }

    [Fact]
    public void Comando_ExtremosDaEscala()
    {
        var m = ModeloAtuador.RobStride00;
        var q = Protocolo.Comando(m, 1, new Comando { Posicao = 99, Velocidade = -99, Kp = 9999, Kd = 9999, Torque = 99 });
        Assert.Equal(0x01FFFF01u, q.Id);                       // torque no máximo
        Assert.Equal(new byte[] { 0xFF, 0xFF, 0, 0, 0xFF, 0xFF, 0xFF, 0xFF }, Dados(q));
    }

    [Theory]
    [InlineData("rs00", 14f, 33f, 500f, 5f)]
    [InlineData("rs06", 36f, 50f, 5000f, 100f)]
    public void Modelos_TemAsEscalasDosManuais(string nome, float torque, float velocidade, float kp, float kd)
    {
        var m = ModeloAtuador.PorNome(nome);
        Assert.Equal(12.57f, m.PosicaoMax);
        Assert.Equal(torque, m.TorqueMax);
        Assert.Equal(velocidade, m.VelocidadeMax);
        Assert.Equal(kp, m.KpMax);
        Assert.Equal(kd, m.KdMax);
    }

    [Theory]
    [InlineData(-10f)]
    [InlineData(-0.3f)]
    [InlineData(0f)]
    [InlineData(7.25f)]
    public void Escala_VaiEVoltaComErroMenorQueUmDegrau(float x)
    {
        float degrau = 2 * 12.57f / 65535f;
        ushort v = Protocolo.ParaU16(x, -12.57f, 12.57f);
        Assert.InRange(Protocolo.DeU16(v, -12.57f, 12.57f), x - degrau, x + degrau);
    }

    [Fact]
    public void Escala_NaoNumeroViraZero()
    {
        Assert.Equal(Protocolo.ParaU16(0f, -14f, 14f), Protocolo.ParaU16(float.NaN, -14f, 14f));
    }

    [Fact]
    public void Retorno_SeparaMotorFalhasEModo()
    {
        // Motor 2, mestre 0xFD, modo "rodando" (2), falha de sobretemperatura (bit 18).
        uint id = (0x02u << 24) | (2u << 22) | (1u << 18) | (2u << 8) | 0xFD;
        var q = new QuadroCan(id, new byte[] { 0x7F, 0xFF, 0x7F, 0xFF, 0xFF, 0xFF, 0x01, 0x2C });
        Assert.True(Protocolo.TentarLerRetorno(q, ModeloAtuador.RobStride00, out var r));
        Assert.Equal(2, r.Motor);
        Assert.Equal(0xFD, r.Mestre);
        Assert.Equal(ModoAtuador.Rodando, r.Modo);
        Assert.Equal(Falhas.Sobretemperatura, r.Falhas);
        Assert.InRange(r.Posicao, -0.001f, 0.001f);
        Assert.InRange(r.Velocidade, -0.001f, 0.001f);
        Assert.Equal(14f, r.Torque, 3);
        Assert.Equal(30.0f, r.Temperatura, 3);
    }

    [Fact]
    public void Retorno_RecusaOutrosTipos()
    {
        Assert.False(Protocolo.TentarLerRetorno(Protocolo.Habilitar(0xFD, 1), ModeloAtuador.RobStride00, out _));
    }

    [Fact]
    public void EscreverParametro_PoeOValorNosBytes4a7()
    {
        var q = Protocolo.EscreverParametro(0xFD, 1, Parametro.LimiteDeTorque, 30f);
        Assert.Equal(0x1200FD01u, q.Id);
        Assert.Equal(new byte[] { 0x0B, 0x70, 0, 0, 0, 0, 0xF0, 0x41 }, Dados(q));
        var w = Protocolo.EscreverParametroInteiro(0xFD, 1, Parametro.TempoLimiteSemComando, 4000);
        Assert.Equal(new byte[] { 0x28, 0x70, 0, 0, 0xA0, 0x0F, 0, 0 }, Dados(w));
    }

    [Fact]
    public void Identidade_LeONumeroUnico()
    {
        var q = new QuadroCan(0x000005FE, new byte[] { 1, 2, 3, 4, 5, 6, 7, 8 });
        Assert.True(Protocolo.TentarLerIdentidade(q, out byte motor, out ulong numero));
        Assert.Equal(5, motor);
        Assert.Equal(0x0807060504030201UL, numero);
    }
}
