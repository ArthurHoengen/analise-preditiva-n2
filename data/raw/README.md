# Esta pasta contém dados brutos (raw data)
# 
# Para usar seus próprios dados CSV:
# 1. Coloque o arquivo aqui (ex: sales.csv)
# 2. Modifique src/run_all.py para usar:
#    source_config = {
#        'source_type': 'csv',
#        'filepath': '../data/raw/sales.csv'
#    }
#
# Formato esperado do CSV:
# - Coluna 'date': datas em formato YYYY-MM-DD
# - Coluna 'sales': valores numéricos de vendas
# - Outras colunas: variáveis adicionais (opcional)

