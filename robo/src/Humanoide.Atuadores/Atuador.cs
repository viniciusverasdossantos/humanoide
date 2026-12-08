namespace Humanoide.Atuadores;

/// <summary>Um atuador no barramento: endereço, modelo, o comando a enviar e o último estado recebido.</summary>
public sealed class Atuador
{
    public Atuador(byte id, ModeloAtuador modelo, string? nome = null)
    {
        if (id is 0 or > 127) throw new ArgumentOutOfRangeException(nameof(id), "O endereço vai de 1 a 127.");
        Id = id;
        Modelo = modelo;
        Nome = nome ?? $"{modelo.Nome} #{id}";
    }

    public byte Id { get; }
    public ModeloAtuador Modelo { get; }
    public string Nome { get; }

    /// <summary>Comando que o laço envia a cada ciclo. Quem controla escreve aqui.</summary>
    public Comando Comando;

    /// <summary>Último retorno recebido.</summary>
    public Retorno Estado;

    /// <summary>Verdadeiro depois do primeiro retorno.</summary>
    public bool TemEstado;

    /// <summary>Ciclos seguidos do laço sem resposta deste atuador.</summary>
    public int CiclosSemResposta;

    /// <summary>Total de ciclos em que a resposta não chegou a tempo.</summary>
    public long RespostasPerdidas;

    /// <summary>Última falha detalhada que o atuador mandou por conta própria (quadro tipo 21).</summary>
    public FalhasDetalhadas FalhasDetalhadas;

    public override string ToString() => Nome;
}
