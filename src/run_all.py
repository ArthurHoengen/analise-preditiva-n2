"""
Script Principal - Execução Completa do Pipeline
Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio

Este script executa todo o fluxo:
1. Pipeline ETL
2. Análise de Séries Temporais
3. Geração de Visualizações
4. Relatório Final
"""

import sys
import os
from datetime import datetime
import pandas as pd

# Adicionar diretório src ao path
sys.path.append(os.path.dirname(__file__))

from etl_pipeline import ETLPipeline
from time_series_analysis import TimeSeriesAnalyzer
from visualizations import TimeSeriesVisualizer


def print_header(title):
    """Imprime cabeçalho formatado."""
    print("\n" + "="*80)
    print(title.center(80))
    print("="*80 + "\n")


def print_section(title):
    """Imprime seção formatada."""
    print("\n" + "-"*80)
    print(f">>> {title}")
    print("-"*80)


def main():
    """Função principal que executa todo o pipeline."""

    start_time = datetime.now()

    print_header("PIPELINE ETL E ANÁLISE DE SÉRIES TEMPORAIS")
    print("Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio")
    print(f"Início: {start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    # -------------------------------------------------------------------------
    # PARTE 1: PIPELINE ETL
    # -------------------------------------------------------------------------

    print_header("PARTE 1: PIPELINE ETL")

    print_section("1.1 Inicializando Pipeline")
    config = {
        'name': 'Pipeline de Análise de Vendas',
        'version': '1.0',
        'description': 'Pipeline ETL para análise preditiva de séries temporais'
    }
    pipeline = ETLPipeline(config)
    print("✓ Pipeline inicializado")

    print_section("1.2 EXTRACT - Extração de Dados")
    source_config = {
        'source_type': 'generated',
        'days': 730  # 2 anos de dados
    }
    df_raw = pipeline.extract(**source_config)
    print(f"✓ {len(df_raw)} registros extraídos")
    print(f"  Período: {df_raw['date'].min()} até {df_raw['date'].max()}")
    print(f"  Colunas: {list(df_raw.columns)}")

    print_section("1.3 TRANSFORM - Transformação dos Dados")
    df_transformed = pipeline.transform()
    print(f"✓ {len(df_transformed)} registros transformados")
    print(f"  Features originais: {len(df_raw.columns)}")
    print(f"  Features após transformação: {len(df_transformed.columns)}")
    print(f"  Novas features criadas: {len(df_transformed.columns) - len(df_raw.columns)}")

    print_section("1.4 LOAD - Carregamento dos Dados")
    output_path = '../data/processed/sales_data_transformed.csv'
    pipeline.load(output_path, format='csv')
    print(f"✓ Dados salvos em: {output_path}")

    print_section("1.5 Resumo do Pipeline ETL")
    metadata = pipeline.metadata
    print(f"  Registros extraídos: {metadata['records_extracted']}")
    print(f"  Registros transformados: {metadata['records_transformed']}")
    print(f"  Registros carregados: {metadata['records_loaded']}")
    print(f"\n  Problemas encontrados e resolvidos:")
    for issue in metadata['issues_found']:
        print(f"    ✓ {issue}")

    # -------------------------------------------------------------------------
    # PARTE 2: ANÁLISE DE SÉRIES TEMPORAIS
    # -------------------------------------------------------------------------

    print_header("PARTE 2: ANÁLISE DE SÉRIES TEMPORAIS")

    print_section("2.1 Inicializando Analisador")
    analyzer = TimeSeriesAnalyzer(df_transformed, date_col='date', target_col='sales')
    print("✓ Analisador inicializado")

    print_section("2.2 Decomposição da Série Temporal")
    components = analyzer.decompose(model='additive', period=365)
    print("✓ Decomposição concluída")
    print("  Componentes: Tendência, Sazonalidade, Resíduo")

    # Salvar gráfico
    fig = analyzer.plot_decomposition()
    filepath = '../docs/decomposition.png'
    fig.savefig(filepath, dpi=150, bbox_inches='tight')
    print(f"✓ Gráfico salvo: {filepath}")

    print_section("2.3 Teste de Estacionariedade")
    stationarity = analyzer.test_stationarity(verbose=False)
    print(f"  Estatística ADF: {stationarity['adf_statistic']:.4f}")
    print(f"  P-valor: {stationarity['p_value']:.4f}")
    if stationarity['is_stationary']:
        print("  ✅ Série é ESTACIONÁRIA (p < 0.05)")
    else:
        print("  ⚠️  Série NÃO é estacionária (p >= 0.05)")

    print_section("2.4 Análise de Autocorrelação (ACF/PACF)")
    fig = analyzer.plot_acf_pacf(lags=40)
    filepath = '../docs/acf_pacf.png'
    fig.savefig(filepath, dpi=150, bbox_inches='tight')
    print(f"✓ Gráfico salvo: {filepath}")

    print_section("2.5 Agregações Temporais")
    fig = analyzer.plot_aggregations()
    filepath = '../docs/aggregations.png'
    fig.savefig(filepath, dpi=150, bbox_inches='tight')
    print(f"✓ Gráfico salvo: {filepath}")

    # -------------------------------------------------------------------------
    # PARTE 3: MODELOS DE PREVISÃO
    # -------------------------------------------------------------------------

    print_header("PARTE 3: MODELOS DE PREVISÃO")

    print_section("3.1 Modelo ARIMA")
    arima_results = analyzer.fit_arima(order=(5, 1, 0), test_size=30)
    print("✓ Modelo ARIMA(5,1,0) ajustado")
    print(f"  MAE: {arima_results['mae']:.2f}")
    print(f"  RMSE: {arima_results['rmse']:.2f}")
    print(f"  MAPE: {arima_results['mape']:.2f}%")
    print(f"  AIC: {arima_results['aic']:.2f}")
    print(f"  BIC: {arima_results['bic']:.2f}")

    print_section("3.2 Modelo Exponential Smoothing")
    es_results = analyzer.fit_exponential_smoothing(seasonal_periods=7, test_size=30)
    print("✓ Modelo Exponential Smoothing ajustado")
    print(f"  MAE: {es_results['mae']:.2f}")
    print(f"  RMSE: {es_results['rmse']:.2f}")
    print(f"  MAPE: {es_results['mape']:.2f}%")

    print_section("3.3 Comparação de Modelos")
    comparison = analyzer.compare_models()
    print("\nTabela de Comparação:")
    print(comparison.to_string())

    # Identificar melhor modelo
    best_model = comparison['MAE'].idxmin()
    print(f"\n🏆 Melhor modelo: {best_model}")
    print(f"   MAE: {comparison.loc[best_model, 'MAE']:.2f}")
    print(f"   RMSE: {comparison.loc[best_model, 'RMSE']:.2f}")
    print(f"   MAPE: {comparison.loc[best_model, 'MAPE']:.2f}%")

    # Salvar gráfico de previsões
    fig = analyzer.plot_forecasts()
    filepath = '../docs/forecasts.png'
    fig.savefig(filepath, dpi=150, bbox_inches='tight')
    print(f"\n✓ Gráfico de previsões salvo: {filepath}")

    # -------------------------------------------------------------------------
    # PARTE 4: VISUALIZAÇÕES AVANÇADAS
    # -------------------------------------------------------------------------

    print_header("PARTE 4: VISUALIZAÇÕES AVANÇADAS")

    print_section("4.1 Criando Visualizador")
    viz = TimeSeriesVisualizer(df_transformed, date_col='date', target_col='sales')
    print("✓ Visualizador inicializado")

    print_section("4.2 Gerando Dashboard Completo")
    saved_files = viz.create_dashboard(output_dir='../docs')
    print(f"✓ Dashboard criado com {len(saved_files)} visualizações:")
    for filepath in saved_files:
        print(f"  - {filepath}")

    # -------------------------------------------------------------------------
    # PARTE 5: RELATÓRIO FINAL
    # -------------------------------------------------------------------------

    print_header("PARTE 5: RELATÓRIO FINAL")

    print_section("5.1 Estatísticas dos Dados")
    report = analyzer.create_report()

    summary = report['data_summary']
    print(f"  Total de registros: {summary['total_records']}")
    print(f"  Período: {summary['date_range'][0]} até {summary['date_range'][1]}")
    print(f"  Média de vendas: {summary['mean']:.2f}")
    print(f"  Desvio padrão: {summary['std']:.2f}")
    print(f"  Mínimo: {summary['min']:.2f}")
    print(f"  Máximo: {summary['max']:.2f}")
    print(f"  Valores ausentes (após limpeza): {summary['missing_values']}")

    print_section("5.2 Estacionariedade")
    stat_test = report['stationarity_test']
    if stat_test['is_stationary']:
        print("  ✅ Série é estacionária")
    else:
        print("  ⚠️  Série não é estacionária")
    print(f"  P-valor: {stat_test['p_value']:.4f}")

    print_section("5.3 Performance dos Modelos")
    if 'model_metrics' in report:
        for model_name, metrics in report['model_metrics'].items():
            print(f"\n  {model_name}:")
            print(f"    MAE: {metrics['MAE']:.2f}")
            print(f"    RMSE: {metrics['RMSE']:.2f}")
            print(f"    MAPE: {metrics['MAPE']:.2f}%")

    print_section("5.4 Melhor Modelo para Produção")
    if 'best_model' in report:
        best = report['best_model']
        print(f"  🏆 Modelo: {best['name']}")
        print(f"  MAE: {best['metrics']['MAE']:.2f}")
        print(f"  RMSE: {best['metrics']['RMSE']:.2f}")
        print(f"  MAPE: {best['metrics']['MAPE']:.2f}%")
        print(f"\n  Recomendação: Usar {best['name']} para previsões em produção")

    # -------------------------------------------------------------------------
    # CONCLUSÃO
    # -------------------------------------------------------------------------

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print_header("EXECUÇÃO CONCLUÍDA COM SUCESSO!")

    print("📊 RESUMO DA EXECUÇÃO:")
    print(f"  Início: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Fim: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Duração total: {duration:.2f}s")

    print("\n✅ ETAPAS CONCLUÍDAS:")
    print("  1. ✓ Pipeline ETL executado")
    print("  2. ✓ Análise de séries temporais realizada")
    print("  3. ✓ Modelos de previsão ajustados e comparados")
    print("  4. ✓ Visualizações geradas")
    print("  5. ✓ Relatório final criado")

    print("\n📁 ARQUIVOS GERADOS:")
    print(f"  - Dados transformados: {output_path}")
    print(f"  - Metadados: {output_path.replace('.csv', '_metadata.json')}")
    print(f"  - Visualizações: ../docs/*.png ({len(saved_files) + 4} arquivos)")

    print("\n🎯 PRÓXIMOS PASSOS:")
    print("  1. Revisar visualizações em docs/")
    print("  2. Executar notebook interativo: jupyter notebook notebooks/demonstracao_pratica.ipynb")
    print("  3. Preparar apresentação com os slides em slides/apresentacao.md")
    print("  4. Considerar deploy em produção")

    print("\n" + "="*80)
    print("Obrigado por usar nosso pipeline!")
    print("Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio")
    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERRO NA EXECUÇÃO: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
