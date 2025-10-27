"""
Análise de Séries Temporais e Forecasting
Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio

Este módulo implementa análise completa de séries temporais incluindo:
- Decomposição (tendência, sazonalidade, resíduo)
- Testes de estacionariedade
- Modelos de previsão (ARIMA, Prophet, Exponential Smoothing)
- Avaliação de modelos
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging
import warnings

# Importações para análise de séries temporais
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller, acf, pacf
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings('ignore')

# Configuração de visualização
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimeSeriesAnalyzer:
    """
    Classe para análise completa de séries temporais.

    Features:
    - Decomposição de séries temporais
    - Análise de estacionariedade
    - Agregações temporais
    - Visualizações avançadas
    - Modelos de previsão
    """

    def __init__(self, data: pd.DataFrame, date_col: str = 'date', target_col: str = 'sales'):
        """
        Inicializa o analisador de séries temporais.

        Args:
            data: DataFrame com dados de série temporal
            date_col: Nome da coluna de data
            target_col: Nome da coluna alvo (variável a prever)
        """
        self.data = data.copy()
        self.date_col = date_col
        self.target_col = target_col

        # Garantir que data está em formato datetime
        if self.date_col in self.data.columns:
            self.data[self.date_col] = pd.to_datetime(self.data[self.date_col])
            self.data = self.data.sort_values(self.date_col).reset_index(drop=True)

        self.decomposition = None
        self.forecasts = {}
        self.metrics = {}

        logger.info(f"TimeSeriesAnalyzer inicializado com {len(data)} registros")

    def decompose(self, model: str = 'additive', period: int = 365) -> Dict:
        """
        Decomposição da série temporal em componentes.

        Componentes:
        - Tendência (Trend): Movimento de longo prazo
        - Sazonalidade (Seasonal): Padrões que se repetem
        - Resíduo (Residual): Variação aleatória

        Args:
            model: 'additive' ou 'multiplicative'
            period: Período de sazonalidade

        Returns:
            Dicionário com componentes decompostos
        """
        logger.info(f"Decomposição da série temporal (modelo: {model}, período: {period})")

        # Preparar série temporal
        ts = self.data.set_index(self.date_col)[self.target_col]

        # Remover valores ausentes
        ts = ts.dropna()

        # Decomposição
        self.decomposition = seasonal_decompose(
            ts,
            model=model,
            period=period,
            extrapolate_trend='freq'
        )

        components = {
            'trend': self.decomposition.trend,
            'seasonal': self.decomposition.seasonal,
            'residual': self.decomposition.resid,
            'observed': self.decomposition.observed
        }

        logger.info("Decomposição concluída")

        return components

    def plot_decomposition(self, figsize: Tuple[int, int] = (15, 10)) -> plt.Figure:
        """
        Visualiza os componentes da decomposição.

        Returns:
            Figure do matplotlib
        """
        if self.decomposition is None:
            raise ValueError("Execute decompose() primeiro")

        fig, axes = plt.subplots(4, 1, figsize=figsize)
        fig.suptitle('Decomposição da Série Temporal', fontsize=16, fontweight='bold')

        # Série original
        self.decomposition.observed.plot(ax=axes[0], title='Série Original')
        axes[0].set_ylabel('Vendas')
        axes[0].grid(True, alpha=0.3)

        # Tendência
        self.decomposition.trend.plot(ax=axes[1], title='Tendência', color='orange')
        axes[1].set_ylabel('Tendência')
        axes[1].grid(True, alpha=0.3)

        # Sazonalidade
        self.decomposition.seasonal.plot(ax=axes[2], title='Sazonalidade', color='green')
        axes[2].set_ylabel('Sazonalidade')
        axes[2].grid(True, alpha=0.3)

        # Resíduo
        self.decomposition.resid.plot(ax=axes[3], title='Resíduo', color='red')
        axes[3].set_ylabel('Resíduo')
        axes[3].grid(True, alpha=0.3)

        plt.tight_layout()

        return fig

    def test_stationarity(self, verbose: bool = True) -> Dict:
        """
        Testa estacionariedade da série usando Augmented Dickey-Fuller Test.

        Uma série é estacionária quando:
        - Média constante ao longo do tempo
        - Variância constante ao longo do tempo
        - Autocovariância independente do tempo

        Args:
            verbose: Se True, imprime resultados detalhados

        Returns:
            Dicionário com resultados do teste
        """
        logger.info("Testando estacionariedade (ADF Test)")

        ts = self.data[self.target_col].dropna()

        # Augmented Dickey-Fuller Test
        result = adfuller(ts, autolag='AIC')

        results_dict = {
            'adf_statistic': result[0],
            'p_value': result[1],
            'n_lags': result[2],
            'n_obs': result[3],
            'critical_values': result[4],
            'is_stationary': result[1] < 0.05
        }

        if verbose:
            print("\n" + "="*60)
            print("TESTE DE ESTACIONARIEDADE (Augmented Dickey-Fuller)")
            print("="*60)
            print(f"Estatística ADF: {result[0]:.4f}")
            print(f"P-valor: {result[1]:.4f}")
            print(f"Número de lags: {result[2]}")
            print(f"Número de observações: {result[3]}")
            print("\nValores Críticos:")
            for key, value in result[4].items():
                print(f"  {key}: {value:.4f}")

            print("\n" + "-"*60)
            if result[1] < 0.05:
                print("✓ SÉRIE É ESTACIONÁRIA (p < 0.05)")
            else:
                print("✗ SÉRIE NÃO É ESTACIONÁRIA (p >= 0.05)")
                print("  Recomendação: Aplicar diferenciação ou transformação")
            print("="*60 + "\n")

        return results_dict

    def plot_acf_pacf(self, lags: int = 40, figsize: Tuple[int, int] = (15, 6)) -> plt.Figure:
        """
        Plota funções de autocorrelação (ACF) e autocorrelação parcial (PACF).

        Útil para identificar parâmetros de modelos ARIMA:
        - ACF: identifica componente MA (Moving Average)
        - PACF: identifica componente AR (Autoregressive)

        Args:
            lags: Número de lags a plotar
            figsize: Tamanho da figura

        Returns:
            Figure do matplotlib
        """
        logger.info("Gerando gráficos ACF e PACF")

        ts = self.data[self.target_col].dropna()

        fig, axes = plt.subplots(1, 2, figsize=figsize)
        fig.suptitle('Funções de Autocorrelação', fontsize=16, fontweight='bold')

        # ACF
        plot_acf(ts, lags=lags, ax=axes[0])
        axes[0].set_title('ACF - Autocorrelation Function')
        axes[0].grid(True, alpha=0.3)

        # PACF
        plot_pacf(ts, lags=lags, ax=axes[1])
        axes[1].set_title('PACF - Partial Autocorrelation Function')
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()

        return fig

    def aggregate_temporal(self, freq: str = 'W') -> pd.DataFrame:
        """
        Realiza agregações temporais.

        Args:
            freq: Frequência de agregação
                  'D' - Diária
                  'W' - Semanal
                  'M' - Mensal
                  'Q' - Trimestral
                  'Y' - Anual

        Returns:
            DataFrame agregado
        """
        logger.info(f"Agregando dados por: {freq}")

        df_agg = self.data.set_index(self.date_col).resample(freq).agg({
            self.target_col: ['sum', 'mean', 'std', 'min', 'max', 'count']
        })

        df_agg.columns = ['_'.join(col).strip() for col in df_agg.columns.values]
        df_agg = df_agg.reset_index()

        logger.info(f"Agregação concluída: {len(df_agg)} períodos")

        return df_agg

    def plot_aggregations(self, figsize: Tuple[int, int] = (15, 10)) -> plt.Figure:
        """
        Visualiza múltiplas agregações temporais.

        Returns:
            Figure do matplotlib
        """
        logger.info("Gerando visualizações de agregações temporais")

        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('Agregações Temporais', fontsize=16, fontweight='bold')

        aggregations = [
            ('W', 'Semanal', axes[0, 0]),
            ('M', 'Mensal', axes[0, 1]),
            ('Q', 'Trimestral', axes[1, 0]),
            ('Y', 'Anual', axes[1, 1])
        ]

        for freq, label, ax in aggregations:
            df_agg = self.aggregate_temporal(freq)
            ax.plot(df_agg[self.date_col], df_agg[f'{self.target_col}_mean'],
                   marker='o', linewidth=2, markersize=6)
            ax.fill_between(df_agg[self.date_col],
                          df_agg[f'{self.target_col}_mean'] - df_agg[f'{self.target_col}_std'],
                          df_agg[f'{self.target_col}_mean'] + df_agg[f'{self.target_col}_std'],
                          alpha=0.3)
            ax.set_title(f'Agregação {label}')
            ax.set_xlabel('Data')
            ax.set_ylabel('Vendas Médias')
            ax.grid(True, alpha=0.3)
            ax.tick_params(axis='x', rotation=45)

        plt.tight_layout()

        return fig

    def fit_arima(self, order: Tuple[int, int, int] = (5, 1, 0),
                  test_size: int = 30) -> Dict:
        """
        Ajusta modelo ARIMA para previsão.

        ARIMA (AutoRegressive Integrated Moving Average):
        - AR (p): Componente autoregressivo
        - I (d): Grau de diferenciação
        - MA (q): Componente de média móvel

        Args:
            order: Tupla (p, d, q) para ordem do modelo
            test_size: Número de observações para teste

        Returns:
            Dicionário com modelo e previsões
        """
        logger.info(f"Ajustando modelo ARIMA{order}")

        # Preparar dados
        ts = self.data[self.target_col].dropna()
        train = ts[:-test_size]
        test = ts[-test_size:]

        # Ajustar modelo
        model = ARIMA(train, order=order)
        fitted_model = model.fit()

        # Fazer previsões
        forecast = fitted_model.forecast(steps=test_size)

        # Calcular métricas
        mae = mean_absolute_error(test, forecast)
        rmse = np.sqrt(mean_squared_error(test, forecast))
        mape = np.mean(np.abs((test - forecast) / test)) * 100

        results = {
            'model': fitted_model,
            'forecast': forecast,
            'test': test,
            'mae': mae,
            'rmse': rmse,
            'mape': mape,
            'aic': fitted_model.aic,
            'bic': fitted_model.bic
        }

        self.forecasts['ARIMA'] = results
        self.metrics['ARIMA'] = {
            'MAE': mae,
            'RMSE': rmse,
            'MAPE': mape,
            'AIC': fitted_model.aic,
            'BIC': fitted_model.bic
        }

        logger.info(f"ARIMA ajustado - MAE: {mae:.2f}, RMSE: {rmse:.2f}, MAPE: {mape:.2f}%")

        return results

    def fit_exponential_smoothing(self, seasonal_periods: int = 365,
                                  test_size: int = 30) -> Dict:
        """
        Ajusta modelo de Suavização Exponencial (Holt-Winters).

        Componentes:
        - Nível (level)
        - Tendência (trend)
        - Sazonalidade (seasonal)

        Args:
            seasonal_periods: Período de sazonalidade
            test_size: Número de observações para teste

        Returns:
            Dicionário com modelo e previsões
        """
        logger.info("Ajustando modelo de Suavização Exponencial")

        # Preparar dados
        ts = self.data[self.target_col].dropna()
        train = ts[:-test_size]
        test = ts[-test_size:]

        # Ajustar modelo
        model = ExponentialSmoothing(
            train,
            seasonal_periods=seasonal_periods,
            trend='add',
            seasonal='add'
        )
        fitted_model = model.fit()

        # Fazer previsões
        forecast = fitted_model.forecast(steps=test_size)

        # Calcular métricas
        mae = mean_absolute_error(test, forecast)
        rmse = np.sqrt(mean_squared_error(test, forecast))
        mape = np.mean(np.abs((test - forecast) / test)) * 100

        results = {
            'model': fitted_model,
            'forecast': forecast,
            'test': test,
            'mae': mae,
            'rmse': rmse,
            'mape': mape
        }

        self.forecasts['ExponentialSmoothing'] = results
        self.metrics['ExponentialSmoothing'] = {
            'MAE': mae,
            'RMSE': rmse,
            'MAPE': mape
        }

        logger.info(f"Exponential Smoothing ajustado - MAE: {mae:.2f}, RMSE: {rmse:.2f}, MAPE: {mape:.2f}%")

        return results

    def plot_forecasts(self, figsize: Tuple[int, int] = (15, 8)) -> plt.Figure:
        """
        Visualiza todas as previsões dos modelos ajustados.

        Returns:
            Figure do matplotlib
        """
        if not self.forecasts:
            raise ValueError("Nenhum modelo foi ajustado ainda")

        logger.info("Gerando visualizações de previsões")

        fig, ax = plt.subplots(figsize=figsize)

        # Plotar série original
        ts = self.data[self.target_col].dropna()
        ax.plot(ts.index, ts.values, label='Observado', linewidth=2, alpha=0.7)

        # Plotar previsões de cada modelo
        colors = ['red', 'green', 'blue', 'orange']
        for i, (model_name, results) in enumerate(self.forecasts.items()):
            test = results['test']
            forecast = results['forecast']

            # Índices para previsão
            forecast_index = test.index

            ax.plot(forecast_index, forecast,
                   label=f'{model_name} (MAE: {results["mae"]:.2f})',
                   linewidth=2, linestyle='--', color=colors[i % len(colors)])

        ax.set_title('Comparação de Modelos de Previsão', fontsize=16, fontweight='bold')
        ax.set_xlabel('Índice Temporal')
        ax.set_ylabel('Vendas')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        return fig

    def compare_models(self) -> pd.DataFrame:
        """
        Compara performance de todos os modelos ajustados.

        Returns:
            DataFrame com métricas comparativas
        """
        if not self.metrics:
            raise ValueError("Nenhum modelo foi ajustado ainda")

        logger.info("Comparando modelos")

        df_metrics = pd.DataFrame(self.metrics).T
        df_metrics = df_metrics.sort_values('MAE')

        print("\n" + "="*70)
        print("COMPARAÇÃO DE MODELOS")
        print("="*70)
        print(df_metrics.to_string())
        print("="*70 + "\n")

        return df_metrics

    def create_report(self) -> Dict:
        """
        Gera relatório completo da análise de séries temporais.

        Returns:
            Dicionário com resumo da análise
        """
        logger.info("Gerando relatório completo")

        report = {
            'data_summary': {
                'total_records': len(self.data),
                'date_range': (
                    self.data[self.date_col].min(),
                    self.data[self.date_col].max()
                ),
                'missing_values': self.data[self.target_col].isnull().sum(),
                'mean': self.data[self.target_col].mean(),
                'std': self.data[self.target_col].std(),
                'min': self.data[self.target_col].min(),
                'max': self.data[self.target_col].max()
            }
        }

        # Adicionar teste de estacionariedade
        report['stationarity_test'] = self.test_stationarity(verbose=False)

        # Adicionar métricas dos modelos
        if self.metrics:
            report['model_metrics'] = self.metrics

            # Identificar melhor modelo
            best_model = min(self.metrics.items(), key=lambda x: x[1]['MAE'])
            report['best_model'] = {
                'name': best_model[0],
                'metrics': best_model[1]
            }

        return report


def main():
    """Função principal para demonstração."""
    # Carregar dados (assumindo que o pipeline ETL já foi executado)
    data_path = '../data/processed/sales_data_transformed.csv'

    try:
        df = pd.read_csv(data_path, parse_dates=['date'])
        logger.info(f"Dados carregados: {len(df)} registros")
    except FileNotFoundError:
        logger.warning("Arquivo não encontrado. Gerando dados de exemplo...")
        from etl_pipeline import ETLPipeline

        pipeline = ETLPipeline({'name': 'Demo'})
        df = pipeline._generate_sample_data(730)

    # Inicializar analisador
    analyzer = TimeSeriesAnalyzer(df, date_col='date', target_col='sales')

    # 1. Decomposição
    print("\n[1/6] Decomposição da Série Temporal")
    components = analyzer.decompose(model='additive', period=365)
    fig_decomp = analyzer.plot_decomposition()
    fig_decomp.savefig('../docs/decomposition.png', dpi=150, bbox_inches='tight')
    print("✓ Decomposição concluída")

    # 2. Teste de estacionariedade
    print("\n[2/6] Teste de Estacionariedade")
    stationarity = analyzer.test_stationarity(verbose=True)

    # 3. ACF e PACF
    print("\n[3/6] Análise de Autocorrelação")
    fig_acf = analyzer.plot_acf_pacf(lags=40)
    fig_acf.savefig('../docs/acf_pacf.png', dpi=150, bbox_inches='tight')
    print("✓ ACF/PACF plotados")

    # 4. Agregações temporais
    print("\n[4/6] Agregações Temporais")
    fig_agg = analyzer.plot_aggregations()
    fig_agg.savefig('../docs/aggregations.png', dpi=150, bbox_inches='tight')
    print("✓ Agregações geradas")

    # 5. Ajustar modelos
    print("\n[5/6] Ajustando Modelos de Previsão")
    analyzer.fit_arima(order=(5, 1, 0), test_size=30)
    analyzer.fit_exponential_smoothing(seasonal_periods=7, test_size=30)

    # 6. Comparar modelos
    print("\n[6/6] Comparação de Modelos")
    metrics_df = analyzer.compare_models()

    # Plotar previsões
    fig_forecast = analyzer.plot_forecasts()
    fig_forecast.savefig('../docs/forecasts.png', dpi=150, bbox_inches='tight')

    # Gerar relatório
    report = analyzer.create_report()

    print("\n" + "="*70)
    print("ANÁLISE DE SÉRIES TEMPORAIS CONCLUÍDA")
    print("="*70)
    print(f"Melhor modelo: {report['best_model']['name']}")
    print(f"MAE: {report['best_model']['metrics']['MAE']:.2f}")
    print(f"RMSE: {report['best_model']['metrics']['RMSE']:.2f}")
    print(f"MAPE: {report['best_model']['metrics']['MAPE']:.2f}%")
    print("="*70)


if __name__ == "__main__":
    main()
