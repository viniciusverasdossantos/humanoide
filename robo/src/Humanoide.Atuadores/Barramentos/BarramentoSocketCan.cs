using System.Runtime.InteropServices;

namespace Humanoide.Atuadores.Barramentos;

/// <summary>
/// Barramento pelo CAN nativo do Linux (SocketCAN), por exemplo "can0".
/// Antes de abrir, a interface tem de estar ligada a 1 Mbps:
/// <c>sudo ip link set can0 type can bitrate 1000000</c> e <c>sudo ip link set can0 up</c>.
/// Só compila a parte de Linux; não foi testado em hardware ainda.
/// </summary>
public sealed class BarramentoSocketCan : IBarramentoCan
{
    private const int AfCan = 29;
    private const int SockRaw = 3;
    private const int CanRaw = 1;
    private const uint BandeiraEstendido = 0x8000_0000;
    private const uint BandeiraRemoto = 0x4000_0000;
    private const uint BandeiraErro = 0x2000_0000;
    private const uint MascaraId = 0x1FFF_FFFF;
    private const short PollEntrada = 0x0001;

    [StructLayout(LayoutKind.Sequential)]
    private struct EnderecoCan
    {
        public ushort Familia;
        public int Interface;
        public ulong Resto1;
        public ulong Resto2;
    }

    [StructLayout(LayoutKind.Sequential)]
    private unsafe struct QuadroLinux
    {
        public uint Id;
        public byte Tamanho;
        public byte Enchimento;
        public byte Reservado0;
        public byte Reservado1;
        public fixed byte Dados[8];
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct Espera
    {
        public int Descritor;
        public short Eventos;
        public short Ocorridos;
    }

    [DllImport("libc", SetLastError = true)]
    private static extern int socket(int dominio, int tipo, int protocolo);

    [DllImport("libc", SetLastError = true)]
    private static extern uint if_nametoindex([MarshalAs(UnmanagedType.LPStr)] string nome);

    [DllImport("libc", SetLastError = true)]
    private static extern int bind(int descritor, ref EnderecoCan endereco, int tamanho);

    [DllImport("libc", SetLastError = true)]
    private static extern unsafe nint read(int descritor, QuadroLinux* quadro, nint tamanho);

    [DllImport("libc", SetLastError = true)]
    private static extern unsafe nint write(int descritor, QuadroLinux* quadro, nint tamanho);

    [DllImport("libc", SetLastError = true)]
    private static extern int poll(ref Espera espera, ulong quantos, int esperaMs);

    [DllImport("libc", SetLastError = true)]
    private static extern int close(int descritor);

    private int _descritor = -1;

    public BarramentoSocketCan(string nomeDaInterface)
    {
        if (!OperatingSystem.IsLinux())
            throw new PlatformNotSupportedException("O CAN nativo só existe no Linux. No Windows, use o adaptador serial.");

        uint indice = if_nametoindex(nomeDaInterface);
        if (indice == 0) throw new IOException($"Interface CAN não encontrada: {nomeDaInterface}.");

        _descritor = socket(AfCan, SockRaw, CanRaw);
        if (_descritor < 0) throw new IOException($"Não consegui abrir o soquete CAN (erro {Marshal.GetLastPInvokeError()}).");

        var endereco = new EnderecoCan { Familia = AfCan, Interface = (int)indice };
        if (bind(_descritor, ref endereco, Marshal.SizeOf<EnderecoCan>()) < 0)
        {
            int erro = Marshal.GetLastPInvokeError();
            close(_descritor);
            _descritor = -1;
            throw new IOException($"Não consegui ligar o soquete a {nomeDaInterface} (erro {erro}).");
        }
    }

    public unsafe void Enviar(in QuadroCan quadro)
    {
        var q = new QuadroLinux { Id = (quadro.Id & MascaraId) | BandeiraEstendido, Tamanho = quadro.Tamanho };
        for (int i = 0; i < quadro.Tamanho; i++) q.Dados[i] = quadro[i];
        if (write(_descritor, &q, sizeof(QuadroLinux)) != sizeof(QuadroLinux))
            throw new IOException($"Falha ao enviar pelo CAN (erro {Marshal.GetLastPInvokeError()}).");
    }

    public unsafe bool TentarReceber(out QuadroCan quadro, int esperaMs)
    {
        quadro = default;
        while (true)
        {
            var espera = new Espera { Descritor = _descritor, Eventos = PollEntrada };
            if (poll(ref espera, 1, esperaMs) <= 0) return false;

            QuadroLinux q;
            if (read(_descritor, &q, sizeof(QuadroLinux)) != sizeof(QuadroLinux)) return false;

            // Quadros de erro, remotos ou de 11 bits não são dos atuadores.
            if ((q.Id & (BandeiraErro | BandeiraRemoto)) != 0 || (q.Id & BandeiraEstendido) == 0)
            {
                esperaMs = 0;
                continue;
            }

            quadro.Id = q.Id & MascaraId;
            quadro.Tamanho = Math.Min(q.Tamanho, (byte)8);
            for (int i = 0; i < quadro.Tamanho; i++) quadro[i] = q.Dados[i];
            return true;
        }
    }

    public void Dispose()
    {
        if (_descritor >= 0) close(_descritor);
        _descritor = -1;
    }
}
