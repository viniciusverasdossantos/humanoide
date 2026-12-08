using System.Globalization;
using Humanoide.Atuadores;

namespace Humanoide.Bancada;

/// <summary>Linha de comando: um comando e opções no formato "--nome valor".</summary>
public sealed class Opcoes
{
    private static readonly HashSet<string> SemValor = new(StringComparer.OrdinalIgnoreCase) { "simulado", "confirmo", "ajuda" };
    private readonly Dictionary<string, string> _valores = new(StringComparer.OrdinalIgnoreCase);

    public string Comando { get; private set; } = "";

    public static Opcoes Ler(string[] args)
    {
        var o = new Opcoes();
        for (int i = 0; i < args.Length; i++)
        {
            string a = args[i];
            if (!a.StartsWith("--", StringComparison.Ordinal))
            {
                if (o.Comando.Length > 0) throw new ArgumentException($"Não entendi \"{a}\".");
                o.Comando = a.ToLowerInvariant();
                continue;
            }

            string nome = a[2..];
            if (SemValor.Contains(nome))
            {
                o._valores[nome] = "sim";
                continue;
            }

            if (i + 1 >= args.Length || args[i + 1].StartsWith("--", StringComparison.Ordinal))
                throw new ArgumentException($"Faltou o valor de {a}.");
            o._valores[nome] = args[++i];
        }

        return o;
    }

    public bool Tem(string nome) => _valores.ContainsKey(nome);

    public string? Texto(string nome) => _valores.GetValueOrDefault(nome);

    public double Numero(string nome, double padrao)
    {
        if (!_valores.TryGetValue(nome, out string? v)) return padrao;
        if (!double.TryParse(v.Replace(',', '.'), NumberStyles.Float, CultureInfo.InvariantCulture, out double x))
            throw new ArgumentException($"--{nome} precisa de um número; veio \"{v}\".");
        return x;
    }

    /// <summary>Lê "--motores 1:rs06,2:rs00".</summary>
    public List<Atuador> Motores()
    {
        string? texto = Texto("motores") ?? Texto("motor");
        if (texto is null) throw new ArgumentException("Faltou dizer os atuadores, por exemplo: --motores 1:rs06");
        var lista = new List<Atuador>();
        foreach (string item in texto.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            string[] partes = item.Split(':');
            if (partes.Length != 2 || !byte.TryParse(partes[0], out byte id))
                throw new ArgumentException($"Não entendi \"{item}\". O formato é endereço:modelo, por exemplo 1:rs06.");
            lista.Add(new Atuador(id, ModeloAtuador.PorNome(partes[1])));
        }

        return lista;
    }
}
