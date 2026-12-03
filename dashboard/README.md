# Dashboard Power BI

Esta pasta recebe os arquivos CSV preparados pelo script `src/preparar_dados_powerbi.py`.

1. Execute o script na raiz do repositório.
2. No Power BI Desktop, selecione **Obter dados > Texto/CSV**.
3. Importe os arquivos de `dashboard/data/`.
4. Siga o modelo e as medidas descritos em [../docs/POWER_BI.md](../docs/POWER_BI.md).

O arquivo `.pbix` não é gerado automaticamente pelo Python: ele precisa ser montado e salvo no Power BI Desktop. Os dados e a especificação do relatório ficam versionados separadamente para permitir reprodução.
