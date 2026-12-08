using System.Diagnostics;
using System.Runtime.InteropServices;

namespace Humanoide.Atuadores;

/// <summary>
/// Espera até um instante com erro de dezenas de microssegundos: dorme enquanto falta muito e
/// gira em falso no fim. No Windows, pede ao sistema o relógio de 1 ms enquanto estiver aberto.
/// </summary>
public sealed class RelogioFino : IDisposable
{
    [DllImport("winmm.dll")]
    private static extern uint timeBeginPeriod(uint ms);

    [DllImport("winmm.dll")]
    private static extern uint timeEndPeriod(uint ms);

    private readonly bool _pediu;
    private readonly long _folga = Stopwatch.Frequency * 2 / 1000;

    public RelogioFino()
    {
        if (OperatingSystem.IsWindows()) _pediu = timeBeginPeriod(1) == 0;
    }

    public static long Agora => Stopwatch.GetTimestamp();

    /// <summary>Bloqueia até o relógio chegar a <paramref name="instante"/> (em ticks do Stopwatch).</summary>
    public void EsperarAte(long instante)
    {
        while (instante - Stopwatch.GetTimestamp() > _folga) Thread.Sleep(1);
        while (Stopwatch.GetTimestamp() < instante) Thread.SpinWait(20);
    }

    public void Dispose()
    {
        if (_pediu) timeEndPeriod(1);
    }
}
