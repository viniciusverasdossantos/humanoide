using Humanoide.Atuadores;
using Humanoide.Atuadores.Barramentos;

namespace Humanoide.Atuadores.Testes;

public class SimuladoTestes
{
    /// <summary>Relógio que só anda quando o teste manda; 1 tick = 1 µs.</summary>
    private sealed class Relogio
    {
        public long Micros;
        public long Ler() => Micros;
    }

    private static (BarramentoSimulado, Relogio) Novo()
    {
        var r = new Relogio();
        return (new BarramentoSimulado(r.Ler, 1_000_000), r);
    }

    [Fact]
    public void Procurar_AchaSoQuemExiste()
    {
        var (b, _) = Novo();
        b.Adicionar(1, ModeloAtuador.RobStride06);
        b.Adicionar(9, ModeloAtuador.RobStride00);
        var achados = new ClienteAtuadores(b).Procurar(1, 20, 0);
        Assert.Equal(new byte[] { 1, 9 }, achados.Select(a => a.Id).ToArray());
    }

    [Fact]
    public void LimiteDeTorque_GravaELeDeVolta()
    {
        var (b, _) = Novo();
        b.Adicionar(1, ModeloAtuador.RobStride06);
        var a = new Atuador(1, ModeloAtuador.RobStride06);
        var c = new ClienteAtuadores(b);
        Assert.True(c.EscreverParametro(a, Parametro.LimiteDeTorque, 2.5f));
        Assert.True(c.LerParametro(a, Parametro.LimiteDeTorque, out float lido));
        Assert.Equal(2.5f, lido);
        Assert.False(c.LerParametro(a, 0x7FFF, out _));
    }

    [Fact]
    public void AtuadorAusente_NaoResponde()
    {
        var (b, _) = Novo();
        var a = new Atuador(4, ModeloAtuador.RobStride00);
        Assert.False(new ClienteAtuadores(b) { EsperaMs = 1 }.Habilitar(a));
        Assert.False(a.TemEstado);
    }

    [Fact]
    public void SegurarPeso_OTorqueMedidoBateComOPeso()
    {
        var (b, relogio) = Novo();
        var m = b.Adicionar(1, ModeloAtuador.RobStride06);
        m.PendurarPeso(2f, 0.25f);                 // 4,9 N·m com a alavanca horizontal
        var a = new Atuador(1, ModeloAtuador.RobStride06);
        var c = new ClienteAtuadores(b);
        Assert.True(c.Habilitar(a));

        a.Comando = new Comando { Posicao = 0, Kp = 200, Kd = 5 };
        for (int i = 0; i < 500; i++)
        {
            relogio.Micros += 4000;
            b.Enviar(Protocolo.Comando(a.Modelo, a.Id, a.Comando));
            Assert.True(b.TentarReceber(out var q, 0));
            Assert.True(Protocolo.TentarLerRetorno(q, a.Modelo, out a.Estado));
        }

        Assert.Equal(ModoAtuador.Rodando, a.Estado.Modo);
        Assert.InRange(a.Estado.Torque, 4.7f, 5.1f);
        Assert.InRange(a.Estado.Posicao, -0.04f, 0f);   // cede 4,9 / 200 rad
    }

    [Fact]
    public void LimiteDeTorque_SeguraOTorqueAplicado()
    {
        var (b, relogio) = Novo();
        var m = b.Adicionar(1, ModeloAtuador.RobStride00);
        var a = new Atuador(1, ModeloAtuador.RobStride00);
        var c = new ClienteAtuadores(b);
        c.EscreverParametro(a, Parametro.LimiteDeTorque, 1f);
        c.Habilitar(a);
        relogio.Micros += 4000;
        b.Enviar(Protocolo.Comando(a.Modelo, a.Id, new Comando { Torque = 10 }));
        relogio.Micros += 4000;
        b.Enviar(Protocolo.Comando(a.Modelo, a.Id, new Comando { Torque = 10 }));
        Assert.Equal(1f, m.TorqueAplicado, 3);
    }

    [Fact]
    public void SemComando_OAtuadorSeDesligaSozinho()
    {
        var (b, relogio) = Novo();
        var m = b.Adicionar(1, ModeloAtuador.RobStride00);
        var a = new Atuador(1, ModeloAtuador.RobStride00);
        var c = new ClienteAtuadores(b);
        Assert.True(c.DefinirTempoLimiteSemComando(a, 0.2));
        Assert.Equal(4000u, m.TempoLimiteSemComando);
        Assert.True(c.Habilitar(a));
        relogio.Micros += 100_000;
        b.TentarReceber(out _, 0);
        Assert.True(m.Habilitado);
        relogio.Micros += 150_000;
        b.TentarReceber(out _, 0);
        Assert.False(m.Habilitado);
    }
}
