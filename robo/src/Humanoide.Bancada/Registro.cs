using System.Globalization;
using System.Text;
using Humanoide.Atuadores;

namespace Humanoide.Bancada;

/// <summary>Guarda amostras em memória durante o laço e grava o CSV só no fim.</summary>
public sealed class Registro
{
    private readonly float[] _dados;
    private readonly int _capacidade;
    private int _amostras;

    public Registro(double segundos, double amostrasPorSegundo)
    {
        _capacidade = (int)(segundos * amostrasPorSegundo) + 16;
        _dados = new float[_capacidade * 6];
    }

    public int Amostras => _amostras;

    public void Anotar(double t, in Comando c, in Retorno r)
    {
        if (_amostras >= _capacidade) return;
        int i = _amostras++ * 6;
        _dados[i] = (float)t;
        _dados[i + 1] = r.Posicao;
        _dados[i + 2] = r.Velocidade;
        _dados[i + 3] = r.Torque;
        _dados[i + 4] = r.Temperatura;
        _dados[i + 5] = c.Torque;
    }

    public void Gravar(string caminho)
    {
        var sb = new StringBuilder("t_s,posicao_rad,velocidade_rad_s,torque_Nm,temperatura_C,torque_pedido_Nm\n");
        var inv = CultureInfo.InvariantCulture;
        for (int a = 0; a < _amostras; a++)
        {
            int i = a * 6;
            sb.Append(_dados[i].ToString("F4", inv)).Append(',')
              .Append(_dados[i + 1].ToString("F4", inv)).Append(',')
              .Append(_dados[i + 2].ToString("F3", inv)).Append(',')
              .Append(_dados[i + 3].ToString("F3", inv)).Append(',')
              .Append(_dados[i + 4].ToString("F1", inv)).Append(',')
              .Append(_dados[i + 5].ToString("F3", inv)).Append('\n');
        }

        File.WriteAllText(caminho, sb.ToString());
    }
}
