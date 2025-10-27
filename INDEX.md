# Índice do Projeto - Grupo 6
## Pipeline ETL e Análise de Séries Temporais

**Atalho rápido para todos os arquivos do projeto**

---

## 📚 Documentação

| Arquivo | Descrição | Tamanho |
|---------|-----------|---------|
| [README.md](README.md) | Documentação técnica completa | 20KB |
| [QUICK_START.md](QUICK_START.md) | Guia de início rápido (5 min) | 4.5KB |
| [ENTREGA.md](ENTREGA.md) | Detalhes de todos os entregáveis | 13KB |
| [SUMARIO_EXECUTIVO.md](SUMARIO_EXECUTIVO.md) | Visão geral do projeto | 4.7KB |
| [INDEX.md](INDEX.md) | Este arquivo - índice geral | - |

---

## 💻 Código Fonte

| Arquivo | Descrição | Linhas | Tamanho |
|---------|-----------|--------|---------|
| [src/etl_pipeline.py](src/etl_pipeline.py) | Pipeline ETL completo | ~500 | 19KB |
| [src/time_series_analysis.py](src/time_series_analysis.py) | Análise temporal e forecasting | ~600 | 19KB |
| [src/visualizations.py](src/visualizations.py) | Módulo de visualizações | ~400 | 16KB |
| [src/run_all.py](src/run_all.py) | Script de execução completa | ~200 | 11KB |

**Total:** ~1700 linhas de código Python

---

## 📓 Demonstração Interativa

| Arquivo | Descrição | Tamanho |
|---------|-----------|---------|
| [notebooks/demonstracao_pratica.ipynb](notebooks/demonstracao_pratica.ipynb) | Jupyter Notebook completo | 21KB |

**Para executar:**
```bash
cd notebooks
jupyter notebook demonstracao_pratica.ipynb
```

---

## 🎤 Apresentação

| Arquivo | Descrição | Slides | Tamanho |
|---------|-----------|--------|---------|
| [slides/apresentacao.md](slides/apresentacao.md) | Slides em formato Marp | 60+ | 27KB |

**Para visualizar:**
```bash
# Gerar PDF
marp slides/apresentacao.md --pdf

# Ou preview no navegador
marp slides/apresentacao.md --preview
```

---

## 📊 Visualizações Geradas

Todos os gráficos estão em alta resolução (150 DPI) no diretório [docs/](docs/)

| Arquivo | Descrição | Tamanho |
|---------|-----------|---------|
| [decomposition.png](docs/decomposition.png) | Decomposição temporal (tendência, sazonalidade, resíduo) | 331KB |
| [acf_pacf.png](docs/acf_pacf.png) | Funções de autocorrelação (ACF e PACF) | 71KB |
| [aggregations.png](docs/aggregations.png) | Agregações temporais (semanal, mensal, trimestral, anual) | 266KB |
| [forecasts.png](docs/forecasts.png) | Previsões dos modelos comparadas | 266KB |
| [dashboard_overview.png](docs/dashboard_overview.png) | Painel geral de análise | 333KB |
| [dashboard_seasonal.png](docs/dashboard_seasonal.png) | Análise de sazonalidade | 165KB |
| [dashboard_correlation.png](docs/dashboard_correlation.png) | Mapa de calor de correlações | 853KB |
| [dashboard_trend.png](docs/dashboard_trend.png) | Análise de tendências com médias móveis | 300KB |
| [dashboard_features.png](docs/dashboard_features.png) | Importância de features | 106KB |

**Total:** 9 visualizações (2.6MB)

---

## 📦 Dados

| Arquivo | Descrição | Tamanho |
|---------|-----------|---------|
| [data/processed/sales_data_transformed.csv](data/processed/sales_data_transformed.csv) | Dados limpos e transformados | 579KB |
| [data/processed/sales_data_transformed_metadata.json](data/processed/sales_data_transformed_metadata.json) | Metadados do pipeline | 238B |

---

## 🚀 Como Usar

### Execução Rápida (10 segundos):

```bash
# 1. Ativar ambiente virtual
source venv/bin/activate

# 2. Executar pipeline completo
cd src
python run_all.py
```

### Execução Individual:

```bash
# Pipeline ETL
python src/etl_pipeline.py

# Análise temporal
python src/time_series_analysis.py

# Visualizações
python src/visualizations.py
```

### Demonstração Interativa:

```bash
cd notebooks
jupyter notebook demonstracao_pratica.ipynb
```

---

## 📖 Guia de Leitura

### Para começar rapidamente:
1. Leia [QUICK_START.md](QUICK_START.md)
2. Execute `python src/run_all.py`
3. Veja as visualizações em `docs/`

### Para entender o projeto completamente:
1. Leia [README.md](README.md) - Documentação técnica
2. Leia [ENTREGA.md](ENTREGA.md) - Detalhes dos entregáveis
3. Abra [notebooks/demonstracao_pratica.ipynb](notebooks/demonstracao_pratica.ipynb)
4. Revise os códigos em `src/`

### Para apresentação:
1. Leia [SUMARIO_EXECUTIVO.md](SUMARIO_EXECUTIVO.md)
2. Revise [slides/apresentacao.md](slides/apresentacao.md)
3. Execute demo ao vivo com `python src/run_all.py`
4. Mostre visualizações em `docs/`

---

## 🎯 Principais Resultados

### Pipeline ETL:
- ✅ 731 registros processados (2 anos)
- ✅ 100% valores ausentes tratados
- ✅ 100% outliers corrigidos
- ✅ 51 features (43 novas)
- ✅ 2.5s tempo de execução

### Modelos:
- 🥇 **Exponential Smoothing** - MAPE: 5.99%
- 🥈 **ARIMA(5,1,0)** - MAPE: 6.81%
- 🥉 **Média Móvel** - MAPE: 12.45%

### Análise:
- ✅ Decomposição completa
- ✅ Teste de estacionariedade
- ✅ ACF/PACF para ARIMA
- ✅ 5 níveis de agregação

---

## 📋 Checklist de Entregáveis

- [x] Pipeline ETL desenvolvido ✅
- [x] Problemas reais e soluções ✅
- [x] Análise de séries temporais ✅
- [x] Agregações e visualizações ✅
- [x] Desafios técnicos discutidos ✅
- [x] Boas práticas documentadas ✅
- [x] Slides (60+) ✅
- [x] Demo prática (Notebook) ✅
- [x] Código testado ✅

---

## 🔧 Dependências

Arquivo: [requirements.txt](requirements.txt)

Principais bibliotecas:
- pandas >= 1.5.0
- numpy >= 1.23.0
- matplotlib >= 3.6.0
- seaborn >= 0.12.0
- statsmodels >= 0.14.0
- scikit-learn >= 1.2.0
- jupyter >= 1.0.0

**Instalação:**
```bash
pip install -r requirements.txt
```

---

## 👥 Grupo 6

**Integrantes:**
- Jéferson
- Carlos
- Kauan
- Arthur
- Gabriel
- Otávio

**Disciplina:** Análise Preditiva
**Data:** Outubro 2024

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Consulte [README.md](README.md) - Seção "Solução de Problemas"
2. Veja [QUICK_START.md](QUICK_START.md) - Seção "Solução de Problemas"
3. Revise os logs de execução

---

## ✅ Status do Projeto

🟢 **COMPLETO E PRONTO PARA ENTREGA**

- Pipeline: ✅ Testado e funcional
- Documentação: ✅ Completa
- Visualizações: ✅ Geradas
- Apresentação: ✅ Pronta
- Demo: ✅ Funcional

**Última atualização:** 27/10/2024 18:28

---

## 🎉 Navegação Rápida

| Quero... | Arquivo |
|----------|---------|
| Começar rapidamente | [QUICK_START.md](QUICK_START.md) |
| Entender tecnicamente | [README.md](README.md) |
| Ver os entregáveis | [ENTREGA.md](ENTREGA.md) |
| Visão executiva | [SUMARIO_EXECUTIVO.md](SUMARIO_EXECUTIVO.md) |
| Executar o pipeline | `cd src && python run_all.py` |
| Ver demonstração | `cd notebooks && jupyter notebook` |
| Ver slides | [slides/apresentacao.md](slides/apresentacao.md) |
| Ver visualizações | [docs/](docs/) |
| Ver código fonte | [src/](src/) |

---

**Obrigado por explorar nosso projeto!**

Grupo 6 - Análise Preditiva
