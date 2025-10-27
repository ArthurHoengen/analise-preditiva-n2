# Guia Rápido de Início - Pipeline ETL e Análise de Séries Temporais

## Instalação Rápida (5 minutos)

```bash
# 1. Clonar repositório
git clone [repo-url]
cd n2

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Executar pipeline completo
cd src
python run_all.py
```

## Estrutura de Arquivos

```
n2/
├── src/                    # Código fonte
│   ├── etl_pipeline.py           # Pipeline ETL
│   ├── time_series_analysis.py   # Análise temporal
│   ├── visualizations.py         # Visualizações
│   └── run_all.py               # Script principal
│
├── notebooks/              # Demonstração interativa
│   └── demonstracao_pratica.ipynb
│
├── slides/                 # Apresentação
│   └── apresentacao.md
│
├── data/                   # Dados
│   ├── raw/               # Dados brutos
│   └── processed/         # Dados transformados
│
├── docs/                   # Visualizações geradas
│
├── requirements.txt        # Dependências
└── README.md              # Documentação completa
```

## Executar Componentes Individualmente

### 1. Apenas Pipeline ETL
```bash
cd src
python etl_pipeline.py
```

### 2. Apenas Análise Temporal
```bash
cd src
python time_series_analysis.py
```

### 3. Apenas Visualizações
```bash
cd src
python visualizations.py
```

### 4. Tudo de Uma Vez
```bash
cd src
python run_all.py
```

### 5. Notebook Interativo
```bash
cd notebooks
jupyter notebook demonstracao_pratica.ipynb
```

## Principais Outputs

Após executar `run_all.py`, você terá:

### Dados Processados
- `data/processed/sales_data_transformed.csv` - Dados limpos
- `data/processed/sales_data_transformed_metadata.json` - Metadados

### Visualizações (docs/)
- `decomposition.png` - Decomposição temporal
- `acf_pacf.png` - Autocorrelação
- `aggregations.png` - Agregações temporais
- `forecasts.png` - Previsões dos modelos
- `dashboard_overview.png` - Painel geral
- `dashboard_seasonal.png` - Análise sazonal
- `dashboard_correlation.png` - Correlações
- `dashboard_trend.png` - Tendências
- `dashboard_features.png` - Importância de features

## Uso Programático

```python
from src.etl_pipeline import ETLPipeline
from src.time_series_analysis import TimeSeriesAnalyzer
from src.visualizations import TimeSeriesVisualizer

# 1. Pipeline ETL
pipeline = ETLPipeline({'name': 'Meu Pipeline'})
df = pipeline.extract(source_type='csv', filepath='data.csv')
df = pipeline.transform()
pipeline.load('output.csv')

# 2. Análise Temporal
analyzer = TimeSeriesAnalyzer(df, date_col='date', target_col='sales')
analyzer.decompose()
analyzer.fit_arima(order=(5,1,0))
analyzer.fit_exponential_smoothing()
analyzer.compare_models()

# 3. Visualizações
viz = TimeSeriesVisualizer(df, date_col='date', target_col='sales')
viz.plot_overview()
viz.create_dashboard(output_dir='output/')
```

## Apresentação

Para visualizar os slides:

```bash
# Instalar Marp (opcional)
npm install -g @marp-team/marp-cli

# Gerar PDF dos slides
marp slides/apresentacao.md --pdf

# Ou visualizar no navegador
marp slides/apresentacao.md --preview
```

Alternativamente, use um editor Markdown com suporte a Marp (VS Code + extensão Marp).

## Requisitos Mínimos

- Python 3.8+
- 4GB RAM
- 500MB espaço em disco

## Tempo de Execução

- Pipeline ETL: ~2-3 segundos
- Análise temporal: ~5-10 segundos
- Visualizações: ~5-10 segundos
- **Total: ~15-25 segundos** para 730 dias de dados

## Solução de Problemas

### Erro: ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Erro: Jupyter não encontrado
```bash
pip install jupyter notebook
```

### Erro: Permissão negada ao salvar arquivos
```bash
chmod +w data/processed/
chmod +w docs/
```

## Personalização

### Usar seus próprios dados CSV:

```python
pipeline = ETLPipeline(config)
df = pipeline.extract(
    source_type='csv',
    filepath='seus_dados.csv'
)
# ... resto do pipeline
```

### Ajustar período de sazonalidade:

```python
# Para sazonalidade mensal (30 dias)
analyzer.decompose(period=30)

# Para sazonalidade semanal (7 dias)
analyzer.fit_exponential_smoothing(seasonal_periods=7)
```

### Mudar ordem do ARIMA:

```python
# ARIMA(p, d, q)
analyzer.fit_arima(order=(7, 1, 2))  # AR=7, I=1, MA=2
```

## Suporte

- Documentação completa: [README.md](README.md)
- Issues: [GitHub Issues](https://github.com/grupo6/pipeline-etl/issues)

## Grupo 6

Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio

---

**Última atualização:** Outubro 2024
