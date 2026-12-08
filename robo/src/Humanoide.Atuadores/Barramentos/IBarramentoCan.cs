namespace Humanoide.Atuadores.Barramentos;

/// <summary>
/// Um barramento CAN de quadros estendidos. Não é seguro para uso por duas threads ao mesmo tempo:
/// quem manda e quem recebe é sempre a thread do laço de controle.
/// </summary>
public interface IBarramentoCan : IDisposable
{
    void Enviar(in QuadroCan quadro);

    /// <summary>
    /// Espera até <paramref name="esperaMs"/> milissegundos por um quadro. Com 0, só olha o que já chegou.
    /// </summary>
    bool TentarReceber(out QuadroCan quadro, int esperaMs);
}
