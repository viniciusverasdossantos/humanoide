using System.Diagnostics;
using Humanoide.Atuadores.Barramentos;

namespace Humanoide.Atuadores;

/// <summary>
/// Operações de pergunta e resposta, uma de cada vez: procurar, ligar, desligar, ler e escrever parâmetros.
/// É para preparar os atuadores antes do laço de controle, não para usar dentro dele.
/// </summary>
public sealed class ClienteAtuadores
{
    private readonly IBarramentoCan _barramento;
    private readonly byte _mestre;

    public ClienteAtuadores(IBarramentoCan barramento, byte mestre = Protocolo.MestrePadrao)
    {
        _barramento = barramento;
        _mestre = mestre;
    }

    /// <summary>Quanto esperar por cada resposta, em milissegundos.</summary>
    public int EsperaMs { get; set; } = 50;

    /// <summary>Pergunta em cada endereço da faixa e devolve quem respondeu.</summary>
    public List<(byte Id, ulong NumeroUnico)> Procurar(byte de = 1, byte ate = 127, int esperaPorEnderecoMs = 5)
    {
        var achados = new List<(byte, ulong)>();
        Esvaziar();
        for (int id = de; id <= ate; id++)
        {
            _barramento.Enviar(Protocolo.PedirIdentidade(_mestre, (byte)id));
            long limite = Prazo(esperaPorEnderecoMs);
            while (Receber(out var q, limite))
            {
                if (Protocolo.TentarLerIdentidade(q, out byte motor, out ulong numero) && !achados.Exists(a => a.Item1 == motor))
                    achados.Add((motor, numero));
            }
        }

        return achados;
    }

    public bool Habilitar(Atuador a) => EnviarEEsperarRetorno(a, Protocolo.Habilitar(_mestre, a.Id));

    public bool Parar(Atuador a, bool limparFalha = false) => EnviarEEsperarRetorno(a, Protocolo.Parar(_mestre, a.Id, limparFalha));

    public bool MarcarZero(Atuador a) => EnviarEEsperarRetorno(a, Protocolo.MarcarZero(_mestre, a.Id));

    public bool EscreverParametro(Atuador a, ushort indice, float valor) =>
        EnviarEEsperarRetorno(a, Protocolo.EscreverParametro(_mestre, a.Id, indice, valor));

    public bool EscreverParametroInteiro(Atuador a, ushort indice, uint valor) =>
        EnviarEEsperarRetorno(a, Protocolo.EscreverParametroInteiro(_mestre, a.Id, indice, valor));

    public bool LerParametro(Atuador a, ushort indice, out float valor)
    {
        bool ok = LerParametroCru(a, indice, out uint cru);
        valor = BitConverter.UInt32BitsToSingle(cru);
        return ok;
    }

    public bool LerParametroCru(Atuador a, ushort indice, out uint valor)
    {
        valor = 0;
        Esvaziar();
        _barramento.Enviar(Protocolo.LerParametro(_mestre, a.Id, indice));
        long limite = Prazo(EsperaMs);
        while (Receber(out var q, limite))
        {
            if (Protocolo.TentarLerParametro(q, out byte motor, out ushort i, out uint v, out bool leuCerto) && motor == a.Id && i == indice)
            {
                valor = v;
                return leuCerto;
            }

            Guardar(a, q);
        }

        return false;
    }

    /// <summary>
    /// Liga a proteção do atuador contra falta de comando: sem quadro por <paramref name="segundos"/>, ele se desliga sozinho.
    /// </summary>
    public bool DefinirTempoLimiteSemComando(Atuador a, double segundos) =>
        EscreverParametroInteiro(a, Parametro.TempoLimiteSemComando, (uint)Math.Round(segundos * 20000));

    private bool EnviarEEsperarRetorno(Atuador a, in QuadroCan pedido)
    {
        Esvaziar();
        _barramento.Enviar(pedido);
        long limite = Prazo(EsperaMs);
        while (Receber(out var q, limite))
        {
            if (Guardar(a, q)) return true;
        }

        return false;
    }

    private static bool Guardar(Atuador a, in QuadroCan q)
    {
        if (Protocolo.TentarLerMotorDoRetorno(q, out byte motor) && motor == a.Id && Protocolo.TentarLerRetorno(q, a.Modelo, out var r))
        {
            a.Estado = r;
            a.TemEstado = true;
            return true;
        }

        if (Protocolo.TentarLerFalha(q, out motor, out var falhas, out _) && motor == a.Id) a.FalhasDetalhadas = falhas;
        return false;
    }

    private void Esvaziar()
    {
        while (_barramento.TentarReceber(out _, 0))
        {
        }
    }

    private static long Prazo(int ms) => Stopwatch.GetTimestamp() + ms * Stopwatch.Frequency / 1000;

    private bool Receber(out QuadroCan q, long limite)
    {
        long resto = limite - Stopwatch.GetTimestamp();
        int ms = resto <= 0 ? 0 : (int)(resto * 1000 / Stopwatch.Frequency) + 1;
        return _barramento.TentarReceber(out q, ms);
    }
}
