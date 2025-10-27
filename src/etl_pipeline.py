"""
Pipeline ETL para Análise Preditiva de Séries Temporais
Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio

Este módulo implementa um pipeline completo de ETL (Extract, Transform, Load)
para processamento de dados de séries temporais com foco em análise preditiva.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Tuple, Optional
import json
import os
from pathlib import Path

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ETLPipeline:
    """
    Pipeline ETL completo para processamento de dados de séries temporais.

    Etapas:
    1. Extract: Extração de dados de múltiplas fontes
    2. Transform: Limpeza, normalização e feature engineering
    3. Load: Carregamento em formato otimizado para análise
    """

    def __init__(self, config: Dict):
        """
        Inicializa o pipeline ETL.

        Args:
            config: Dicionário com configurações do pipeline
        """
        self.config = config
        self.data_raw = None
        self.data_transformed = None
        self.metadata = {
            'extraction_time': None,
            'records_extracted': 0,
            'records_transformed': 0,
            'records_loaded': 0,
            'issues_found': []
        }

    def extract(self, source_type: str = 'csv', **kwargs) -> pd.DataFrame:
        """
        ETAPA 1: EXTRACT - Extração de dados de diferentes fontes.

        Suporta múltiplas fontes:
        - CSV files
        - JSON files
        - APIs (simulado)
        - Database (simulado)

        Args:
            source_type: Tipo da fonte de dados
            **kwargs: Argumentos específicos para cada tipo de fonte

        Returns:
            DataFrame com dados extraídos
        """
        logger.info(f"Iniciando extração de dados do tipo: {source_type}")
        self.metadata['extraction_time'] = datetime.now()

        try:
            if source_type == 'csv':
                df = self._extract_from_csv(kwargs.get('filepath'))
            elif source_type == 'json':
                df = self._extract_from_json(kwargs.get('filepath'))
            elif source_type == 'api':
                df = self._extract_from_api(kwargs.get('endpoint'))
            elif source_type == 'generated':
                df = self._generate_sample_data(kwargs.get('days', 365))
            else:
                raise ValueError(f"Tipo de fonte não suportado: {source_type}")

            self.data_raw = df
            self.metadata['records_extracted'] = len(df)
            logger.info(f"Extração concluída: {len(df)} registros extraídos")

            return df

        except Exception as e:
            logger.error(f"Erro na extração: {str(e)}")
            raise

    def _extract_from_csv(self, filepath: str) -> pd.DataFrame:
        """Extrai dados de arquivo CSV."""
        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")

        df = pd.read_csv(filepath, parse_dates=['date'])
        logger.info(f"CSV carregado: {filepath}")
        return df

    def _extract_from_json(self, filepath: str) -> pd.DataFrame:
        """Extrai dados de arquivo JSON."""
        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")

        df = pd.read_json(filepath)
        logger.info(f"JSON carregado: {filepath}")
        return df

    def _extract_from_api(self, endpoint: str) -> pd.DataFrame:
        """Simula extração de dados de API."""
        logger.info(f"Simulando chamada de API: {endpoint}")
        # Em produção, usar requests.get(endpoint)
        return self._generate_sample_data(365)

    def _generate_sample_data(self, days: int = 365) -> pd.DataFrame:
        """
        Gera dados de exemplo de vendas com sazonalidade e tendência.

        Args:
            days: Número de dias de dados a gerar

        Returns:
            DataFrame com dados sintéticos de série temporal
        """
        logger.info(f"Gerando dados sintéticos para {days} dias")

        # Data base
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        dates = pd.date_range(start=start_date, end=end_date, freq='D')

        # Componentes da série temporal
        n = len(dates)

        # 1. Tendência crescente
        trend = np.linspace(100, 200, n)

        # 2. Sazonalidade anual (maior no verão)
        seasonal_annual = 30 * np.sin(2 * np.pi * np.arange(n) / 365)

        # 3. Sazonalidade semanal (menor no fim de semana)
        seasonal_weekly = 15 * np.sin(2 * np.pi * np.arange(n) / 7)

        # 4. Ruído aleatório
        noise = np.random.normal(0, 10, n)

        # 5. Eventos especiais (Black Friday, Natal, etc.)
        events = np.zeros(n)
        for i, date in enumerate(dates):
            if date.month == 11 and 20 <= date.day <= 27:  # Black Friday
                events[i] = 50
            elif date.month == 12 and 15 <= date.day <= 25:  # Natal
                events[i] = 40
            elif date.month == 1 and date.day <= 7:  # Ano Novo
                events[i] = 30

        # Combinar todos os componentes
        sales = trend + seasonal_annual + seasonal_weekly + events + noise
        sales = np.maximum(sales, 0)  # Garantir valores não negativos

        # Adicionar valores ausentes (simulando problemas reais)
        missing_indices = np.random.choice(n, size=int(n * 0.02), replace=False)
        sales_with_missing = sales.copy()
        sales_with_missing[missing_indices] = np.nan

        # Adicionar outliers (simulando problemas reais)
        outlier_indices = np.random.choice(n, size=int(n * 0.01), replace=False)
        sales_with_missing[outlier_indices] *= np.random.uniform(3, 5, len(outlier_indices))

        # Criar DataFrame
        df = pd.DataFrame({
            'date': dates,
            'sales': sales_with_missing,
            'temperature': np.random.uniform(15, 35, n),  # Temperatura em °C
            'is_weekend': [date.weekday() >= 5 for date in dates],
            'is_holiday': events > 0,
            'marketing_spend': np.random.uniform(1000, 5000, n),
            'competitor_price': np.random.uniform(50, 150, n),
            'stock_level': np.random.randint(0, 1000, n)
        })

        return df

    def transform(self) -> pd.DataFrame:
        """
        ETAPA 2: TRANSFORM - Transformação e limpeza dos dados.

        Operações realizadas:
        1. Tratamento de valores ausentes
        2. Detecção e tratamento de outliers
        3. Normalização de dados
        4. Feature engineering (criação de novas variáveis)
        5. Agregações temporais

        Returns:
            DataFrame transformado
        """
        if self.data_raw is None:
            raise ValueError("Nenhum dado foi extraído. Execute extract() primeiro.")

        logger.info("Iniciando transformação dos dados")
        df = self.data_raw.copy()

        # 1. Tratamento de valores ausentes
        df = self._handle_missing_values(df)

        # 2. Detecção e tratamento de outliers
        df = self._handle_outliers(df)

        # 3. Feature Engineering
        df = self._create_features(df)

        # 4. Normalização
        df = self._normalize_data(df)

        # 5. Validação final
        self._validate_data(df)

        self.data_transformed = df
        self.metadata['records_transformed'] = len(df)
        logger.info(f"Transformação concluída: {len(df)} registros transformados")

        return df

    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Trata valores ausentes usando diferentes estratégias.

        Estratégias:
        - Interpolação linear para séries temporais
        - Forward fill para dados categóricos
        - Média móvel para dados numéricos
        """
        logger.info("Tratando valores ausentes")

        missing_before = df.isnull().sum().sum()
        if missing_before > 0:
            self.metadata['issues_found'].append(
                f"Valores ausentes encontrados: {missing_before}"
            )

        # Para variável target (sales), usar interpolação linear
        if 'sales' in df.columns:
            df['sales'] = df['sales'].interpolate(method='linear', limit_direction='both')

        # Para outras variáveis numéricas, usar forward fill
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].ffill().bfill()

        missing_after = df.isnull().sum().sum()
        logger.info(f"Valores ausentes tratados: {missing_before} -> {missing_after}")

        return df

    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detecta e trata outliers usando IQR (Interquartile Range).

        Estratégia:
        - Outliers são valores fora do intervalo [Q1 - 1.5*IQR, Q3 + 1.5*IQR]
        - Tratamento: winsorização (limitar aos valores máximo/mínimo aceitáveis)
        """
        logger.info("Detectando e tratando outliers")

        if 'sales' not in df.columns:
            return df

        Q1 = df['sales'].quantile(0.25)
        Q3 = df['sales'].quantile(0.75)
        IQR = Q3 - Q1

        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        outliers = ((df['sales'] < lower_bound) | (df['sales'] > upper_bound)).sum()

        if outliers > 0:
            self.metadata['issues_found'].append(
                f"Outliers detectados: {outliers} ({outliers/len(df)*100:.2f}%)"
            )
            logger.info(f"Outliers encontrados: {outliers}")

        # Winsorização: limitar valores extremos
        df['sales_original'] = df['sales']
        df['sales'] = df['sales'].clip(lower=lower_bound, upper=upper_bound)

        return df

    def _create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Feature Engineering: Criação de novas variáveis relevantes.

        Features criadas:
        - Características temporais (dia da semana, mês, trimestre)
        - Lags e diferenças
        - Médias móveis
        - Features cíclicas (seno e cosseno)
        """
        logger.info("Criando novas features")

        if 'date' not in df.columns:
            return df

        # Garantir que date é datetime
        df['date'] = pd.to_datetime(df['date'])

        # Features temporais básicas
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['dayofweek'] = df['date'].dt.dayofweek
        df['quarter'] = df['date'].dt.quarter
        df['week_of_year'] = df['date'].dt.isocalendar().week

        # Features cíclicas (para capturar periodicidade)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        df['day_sin'] = np.sin(2 * np.pi * df['dayofweek'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['dayofweek'] / 7)

        # Lags (valores passados)
        if 'sales' in df.columns:
            for lag in [1, 7, 30]:
                df[f'sales_lag_{lag}'] = df['sales'].shift(lag)

            # Diferenças (variações)
            df['sales_diff_1'] = df['sales'].diff(1)
            df['sales_diff_7'] = df['sales'].diff(7)

            # Médias móveis
            for window in [7, 14, 30]:
                df[f'sales_ma_{window}'] = df['sales'].rolling(window=window).mean()
                df[f'sales_std_{window}'] = df['sales'].rolling(window=window).std()

        # Preencher NaN criados por lags e rolling
        df = df.fillna(method='bfill')

        logger.info(f"Features criadas. Total de colunas: {len(df.columns)}")

        return df

    def _normalize_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normaliza dados numéricos para melhorar performance de modelos.

        Método: Min-Max Scaling para [0, 1]
        """
        logger.info("Normalizando dados numéricos")

        # Colunas a normalizar (excluir features temporais categóricas)
        exclude_cols = ['date', 'year', 'month', 'day', 'dayofweek', 'quarter',
                       'week_of_year', 'is_weekend', 'is_holiday']

        numeric_cols = df.select_dtypes(include=[np.number]).columns
        cols_to_normalize = [col for col in numeric_cols if col not in exclude_cols]

        for col in cols_to_normalize:
            if col.endswith('_normalized'):
                continue

            min_val = df[col].min()
            max_val = df[col].max()

            if max_val - min_val > 0:
                df[f'{col}_normalized'] = (df[col] - min_val) / (max_val - min_val)

        return df

    def _validate_data(self, df: pd.DataFrame) -> None:
        """
        Validação final dos dados transformados.

        Verificações:
        - Valores ausentes
        - Duplicatas
        - Consistência de tipos
        - Intervalos de valores
        """
        logger.info("Validando dados transformados")

        # Verificar valores ausentes
        missing = df.isnull().sum().sum()
        if missing > 0:
            logger.warning(f"Ainda existem {missing} valores ausentes")

        # Verificar duplicatas
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            logger.warning(f"Duplicatas encontradas: {duplicates}")
            self.metadata['issues_found'].append(f"Duplicatas: {duplicates}")

        # Verificar se date está ordenada
        if 'date' in df.columns:
            if not df['date'].is_monotonic_increasing:
                logger.warning("Coluna 'date' não está ordenada")
                self.metadata['issues_found'].append("Datas fora de ordem")

        logger.info("Validação concluída")

    def load(self, output_path: str, format: str = 'csv') -> str:
        """
        ETAPA 3: LOAD - Carregamento dos dados transformados.

        Suporta múltiplos formatos de saída:
        - CSV
        - Parquet (otimizado)
        - JSON

        Args:
            output_path: Caminho para salvar os dados
            format: Formato de saída ('csv', 'parquet', 'json')

        Returns:
            Caminho completo do arquivo salvo
        """
        if self.data_transformed is None:
            raise ValueError("Nenhum dado foi transformado. Execute transform() primeiro.")

        logger.info(f"Carregando dados no formato: {format}")

        # Criar diretório se não existir
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        try:
            if format == 'csv':
                self.data_transformed.to_csv(output_path, index=False)
            elif format == 'parquet':
                self.data_transformed.to_parquet(output_path, index=False)
            elif format == 'json':
                self.data_transformed.to_json(output_path, orient='records', date_format='iso')
            else:
                raise ValueError(f"Formato não suportado: {format}")

            self.metadata['records_loaded'] = len(self.data_transformed)
            logger.info(f"Dados carregados com sucesso: {output_path}")

            # Salvar metadados
            metadata_path = output_path.rsplit('.', 1)[0] + '_metadata.json'
            self._save_metadata(metadata_path)

            return output_path

        except Exception as e:
            logger.error(f"Erro ao carregar dados: {str(e)}")
            raise

    def _save_metadata(self, filepath: str) -> None:
        """Salva metadados do pipeline."""
        metadata_serializable = self.metadata.copy()

        # Converter datetime para string
        if metadata_serializable['extraction_time']:
            metadata_serializable['extraction_time'] = \
                metadata_serializable['extraction_time'].isoformat()

        with open(filepath, 'w') as f:
            json.dump(metadata_serializable, f, indent=2)

        logger.info(f"Metadados salvos: {filepath}")

    def run_full_pipeline(self, source_config: Dict, output_path: str) -> Tuple[pd.DataFrame, Dict]:
        """
        Executa o pipeline completo: Extract -> Transform -> Load.

        Args:
            source_config: Configuração da fonte de dados
            output_path: Caminho de saída

        Returns:
            Tupla com (DataFrame transformado, metadados do pipeline)
        """
        logger.info("="*80)
        logger.info("INICIANDO PIPELINE ETL COMPLETO")
        logger.info("="*80)

        start_time = datetime.now()

        try:
            # Extract
            logger.info("\n[1/3] EXTRACT - Extração de dados")
            self.extract(**source_config)

            # Transform
            logger.info("\n[2/3] TRANSFORM - Transformação dos dados")
            self.transform()

            # Load
            logger.info("\n[3/3] LOAD - Carregamento dos dados")
            self.load(output_path)

            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            logger.info("="*80)
            logger.info(f"PIPELINE CONCLUÍDO COM SUCESSO em {duration:.2f}s")
            logger.info(f"Registros processados: {self.metadata['records_loaded']}")
            logger.info("="*80)

            self.metadata['duration_seconds'] = duration

            return self.data_transformed, self.metadata

        except Exception as e:
            logger.error(f"ERRO NO PIPELINE: {str(e)}")
            raise


def main():
    """Função principal para demonstração do pipeline."""

    # Configuração do pipeline
    config = {
        'name': 'Pipeline de Vendas',
        'version': '1.0',
        'description': 'Pipeline ETL para análise preditiva de vendas'
    }

    # Inicializar pipeline
    pipeline = ETLPipeline(config)

    # Configuração da fonte de dados
    source_config = {
        'source_type': 'generated',
        'days': 730  # 2 anos de dados
    }

    # Caminho de saída
    output_path = '../data/processed/sales_data_transformed.csv'

    # Executar pipeline completo
    df, metadata = pipeline.run_full_pipeline(source_config, output_path)

    # Exibir resumo
    print("\n" + "="*80)
    print("RESUMO DO PIPELINE")
    print("="*80)
    print(f"Registros extraídos: {metadata['records_extracted']}")
    print(f"Registros transformados: {metadata['records_transformed']}")
    print(f"Registros carregados: {metadata['records_loaded']}")
    print(f"Duração: {metadata['duration_seconds']:.2f}s")
    print(f"\nProblemas encontrados e resolvidos:")
    for issue in metadata['issues_found']:
        print(f"  - {issue}")
    print("\nAmostra dos dados transformados:")
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"Colunas: {list(df.columns)}")


if __name__ == "__main__":
    main()
