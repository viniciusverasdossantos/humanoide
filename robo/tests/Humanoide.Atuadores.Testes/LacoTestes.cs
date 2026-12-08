using Humanoide.Atuadores;
using Humanoide.Atuadores.Barramentos;

namespace Humanoide.Atuadores.Testes;

/// <summary>Estes testes rodam o laço no relógio de verdade, por frações de segundo.</summary>
public class LacoTestes
{
    private static (BarramentoSimulado, Atuador, MotorSimulado) Novo(ModeloAtuador modelo)
    {
        var b = new BarramentoSimulado();
        var m = b.Adicionar(1, modelo);
        return (b, new Atuador(1, modelo), m);
    }

    [Fact]
    public void RodaNaFrequenciaPedidaEDesligaNoFim()
    {
        var (b, a, m) = Novo(ModeloAtuador.RobStride06);
        new ClienteAtuadores(b).Habilitar(a);
        var laco = new LacoDeControle(b, [a], 250);
        int passos = 0;
        var r = laco.Executar(0.4, _ => passos++);

        Assert.Equal(MotivoDaParada.TempoEsgotado, r.Motivo);
        Assert.InRange(r.Ciclos, 95, 101);
        Assert.Equal(r.Ciclos, passos);
        Assert.Equal(0, r.RespostasPerdidas);
        Assert.True(a.TemEstado);
        Assert.False(m.Habilitado);
    }

    [Fact]
    public void ParaQuandoOAtuadorSome()
    {
        var b = new BarramentoSimulado();
        var a = new Atuador(3, ModeloAtuador.RobStride00);
        var laco = new LacoDeControle(b, [a], 500) { CiclosSemRespostaMax = 5 };
        var r = laco.Executar(2, _ => { });
        Assert.Equal(MotivoDaParada.SemResposta, r.Motivo);
        Assert.Same(a, r.Atuador);
        Assert.Equal(5, r.Ciclos);
        Assert.Equal(5, r.RespostasPerdidas);
    }

    [Fact]
    public void ContaRespostasPerdidasSemParar()
    {
        var (b, a, _) = Novo(ModeloAtuador.RobStride00);
        b.PerderUmaACada = 4;
        var laco = new LacoDeControle(b, [a], 500);
        var r = laco.Executar(0.2, _ => { });
        Assert.Equal(MotivoDaParada.TempoEsgotado, r.Motivo);
        Assert.InRange(r.RespostasPerdidas, 20, 30);
        Assert.False(r.Limpo);
    }

    [Fact]
    public void ParaPorVelocidade()
    {
        var (b, a, m) = Novo(ModeloAtuador.RobStride00);
        new ClienteAtuadores(b).Habilitar(a);
        var laco = new LacoDeControle(b, [a], 500) { VelocidadeMaxima = 2f };
        var r = laco.Executar(2, _ => a.Comando.Torque = 5f);   // sem carga, dispara
        Assert.Equal(MotivoDaParada.Velocidade, r.Motivo);
        Assert.False(m.Habilitado);
    }

    [Fact]
    public void ParaPorFalhaDoAtuador()
    {
        var (b, a, m) = Novo(ModeloAtuador.RobStride06);
        m.Falhas = Falhas.Sobretemperatura;
        var r = new LacoDeControle(b, [a], 500).Executar(1, _ => { });
        Assert.Equal(MotivoDaParada.FalhaDoAtuador, r.Motivo);
    }

    [Fact]
    public void ParaPorTemperatura()
    {
        var (b, a, m) = Novo(ModeloAtuador.RobStride06);
        m.Temperatura = 75f;
        var r = new LacoDeControle(b, [a], 500) { TemperaturaMaxima = 70f }.Executar(1, _ => { });
        Assert.Equal(MotivoDaParada.Temperatura, r.Motivo);
    }

    [Fact]
    public void NaoAlocaMemoriaDentroDoLaco()
    {
        var (b, a, _) = Novo(ModeloAtuador.RobStride06);
        var laco = new LacoDeControle(b, [a], 1000);
        laco.Executar(0.05, _ => { });   // aquece o compilador
        long antes = GC.GetAllocatedBytesForCurrentThread();
        var r = laco.Executar(0.3, _ => a.Comando.Posicao = 0.1f);
        long alocado = GC.GetAllocatedBytesForCurrentThread() - antes;
        Assert.True(r.Ciclos > 250);
        // O que sobra é fixo por chamada (o resultado e o relógio), não por ciclo.
        Assert.True(alocado < 2000, $"Alocou {alocado} bytes em {r.Ciclos} ciclos.");
    }
}
