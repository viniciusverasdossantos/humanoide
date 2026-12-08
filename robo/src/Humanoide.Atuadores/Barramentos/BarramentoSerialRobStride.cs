using System.Diagnostics;
using System.IO.Ports;

namespace Humanoide.Atuadores.Barramentos;

/// <summary>
/// Barramento pelo adaptador USB para CAN da RobStride, que aparece como porta serial
/// (COM5 no Windows, /dev/ttyUSB0 no Linux). Não foi testado com o adaptador ainda.
/// </summary>
public sealed class BarramentoSerialRobStride : IBarramentoCan
{
    private readonly SerialPort _porta;
    private readonly byte[] _saida = new byte[QuadroSerial.TamanhoMaximo];
    private readonly byte[] _entrada = new byte[4096];
    private int _usados;

    public BarramentoSerialRobStride(string porta, int velocidade = 921600)
    {
        _porta = new SerialPort(porta, velocidade, Parity.None, 8, StopBits.One)
        {
            ReadTimeout = 50,
            WriteTimeout = 200,
            ReadBufferSize = 65536,
        };
        _porta.Open();
        _porta.DiscardInBuffer();
        var entrar = QuadroSerial.EntrarNoModoAt;
        _porta.Write(entrar.ToArray(), 0, entrar.Length);
        Thread.Sleep(50);
        // A resposta ("OK") não é um quadro; o decodificador a descarta.
    }

    public void Enviar(in QuadroCan quadro)
    {
        int n = QuadroSerial.Codificar(quadro, _saida);
        _porta.Write(_saida, 0, n);
    }

    public bool TentarReceber(out QuadroCan quadro, int esperaMs)
    {
        long limite = Stopwatch.GetTimestamp() + esperaMs * Stopwatch.Frequency / 1000;
        while (true)
        {
            if (QuadroSerial.TentarDecodificar(_entrada.AsSpan(0, _usados), out quadro, out int consumidos))
            {
                Descartar(consumidos);
                return true;
            }

            Descartar(consumidos);

            int disponiveis = _porta.BytesToRead;
            if (disponiveis > 0)
            {
                int cabem = Math.Min(disponiveis, _entrada.Length - _usados);
                _usados += _porta.Read(_entrada, _usados, cabem);
                continue;
            }

            if (Stopwatch.GetTimestamp() >= limite) return false;
            Thread.SpinWait(200);
        }
    }

    private void Descartar(int n)
    {
        if (n <= 0) return;
        _usados -= n;
        if (_usados > 0) Buffer.BlockCopy(_entrada, n, _entrada, 0, _usados);
    }

    public void Dispose() => _porta.Dispose();
}
