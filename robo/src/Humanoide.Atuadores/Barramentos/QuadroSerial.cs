namespace Humanoide.Atuadores.Barramentos;

/// <summary>
/// Formato que o adaptador USB para CAN da RobStride usa na porta serial.
/// O manual só informa o começo (41 54, "AT") e o fim (0D 0A) de cada quadro (seção 3.1).
/// O miolo segue as implementações abertas para esse adaptador e ainda não foi conferido
/// com o adaptador na mão: 4 bytes com o identificador deslocado 3 bits e o bit 2 ligado
/// (quadro estendido), 1 byte com o tamanho e os dados.
/// </summary>
public static class QuadroSerial
{
    public const int TamanhoMaximo = 2 + 4 + 1 + 8 + 2;

    /// <summary>Comando que põe o adaptador no modo de quadros: "AT+AT\r\n".</summary>
    public static ReadOnlySpan<byte> EntrarNoModoAt => "AT+AT\r\n"u8;

    /// <summary>Escreve o quadro em <paramref name="destino"/> e devolve quantos bytes usou.</summary>
    public static int Codificar(in QuadroCan q, Span<byte> destino)
    {
        uint id = (q.Id << 3) | 0x04;
        destino[0] = 0x41;
        destino[1] = 0x54;
        destino[2] = (byte)(id >> 24);
        destino[3] = (byte)(id >> 16);
        destino[4] = (byte)(id >> 8);
        destino[5] = (byte)id;
        destino[6] = q.Tamanho;
        for (int i = 0; i < q.Tamanho; i++) destino[7 + i] = q[i];
        destino[7 + q.Tamanho] = 0x0D;
        destino[8 + q.Tamanho] = 0x0A;
        return 9 + q.Tamanho;
    }

    /// <summary>
    /// Procura um quadro completo em <paramref name="dados"/>. <paramref name="consumidos"/> diz quantos
    /// bytes do começo podem ser descartados, tenha achado um quadro ou não.
    /// </summary>
    public static bool TentarDecodificar(ReadOnlySpan<byte> dados, out QuadroCan quadro, out int consumidos)
    {
        quadro = default;
        int i = 0;
        while (true)
        {
            // Procura o cabeçalho "AT".
            while (i + 1 < dados.Length && !(dados[i] == 0x41 && dados[i + 1] == 0x54)) i++;
            if (i + 7 > dados.Length)
            {
                // Falta chegar o resto. Guarda a partir de um possível "A" no fim.
                consumidos = i + 1 < dados.Length || (i < dados.Length && dados[i] == 0x41) ? i : dados.Length;
                return false;
            }

            int tamanho = dados[i + 6];
            if (tamanho > 8)
            {
                i++;
                continue;
            }

            int total = 9 + tamanho;
            if (i + total > dados.Length)
            {
                consumidos = i;
                return false;
            }

            if (dados[i + 7 + tamanho] != 0x0D || dados[i + 8 + tamanho] != 0x0A)
            {
                i++;
                continue;
            }

            uint id = ((uint)dados[i + 2] << 24) | ((uint)dados[i + 3] << 16) | ((uint)dados[i + 4] << 8) | dados[i + 5];
            quadro = new QuadroCan(id >> 3, dados.Slice(i + 7, tamanho));
            consumidos = i + total;
            return true;
        }
    }
}
