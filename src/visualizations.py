"""
Módulo de Visualizações para Análise Preditiva
Grupo 6: Jéferson, Carlos, Kauan, Arthur, Gabriel, Otávio

Visualizações avançadas para apoiar análise preditiva:
- Gráficos temporais interativos
- Mapas de calor de correlação
- Análise de tendências
- Comparação de modelos
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from typing import List, Tuple, Optional
import logging

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("notebook", font_scale=1.1)

logger = logging.getLogger(__name__)


class TimeSeriesVisualizer:
    """Classe para criação de visualizações de séries temporais."""

    def __init__(self, data: pd.DataFrame, date_col: str = 'date', target_col: str = 'sales'):
        self.data = data.copy()
        self.date_col = date_col
        self.target_col = target_col

        if self.date_col in self.data.columns:
            self.data[self.date_col] = pd.to_datetime(self.data[self.date_col])

    def plot_overview(self, figsize: Tuple[int, int] = (16, 10)) -> plt.Figure:
        """
        Cria um painel de visualização completo.

        Returns:
            Figure do matplotlib com múltiplos gráficos
        """
        logger.info("Gerando painel de visualização overview")

        fig = plt.figure(figsize=figsize)
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

        # 1. Série temporal completa
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(self.data[self.date_col], self.data[self.target_col],
                linewidth=2, color='#2E86AB', alpha=0.8)
        ax1.fill_between(self.data[self.date_col], self.data[self.target_col],
                        alpha=0.3, color='#2E86AB')
        ax1.set_title('Série Temporal Completa', fontsize=14, fontweight='bold', pad=15)
        ax1.set_xlabel('Data', fontsize=11)
        ax1.set_ylabel('Vendas', fontsize=11)
        ax1.grid(True, alpha=0.3, linestyle='--')

        # Adicionar média móvel
        ma_30 = self.data[self.target_col].rolling(window=30).mean()
        ax1.plot(self.data[self.date_col], ma_30, '--',
                linewidth=2, color='red', alpha=0.7, label='Média Móvel (30 dias)')
        ax1.legend(loc='best')

        # 2. Distribuição dos valores
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.hist(self.data[self.target_col].dropna(), bins=50,
                color='#A23B72', alpha=0.7, edgecolor='black')
        ax2.axvline(self.data[self.target_col].mean(), color='red',
                   linestyle='--', linewidth=2, label=f'Média: {self.data[self.target_col].mean():.2f}')
        ax2.set_title('Distribuição de Vendas', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Vendas', fontsize=10)
        ax2.set_ylabel('Frequência', fontsize=10)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')

        # 3. Boxplot por dia da semana
        ax3 = fig.add_subplot(gs[1, 1])
        if 'dayofweek' in self.data.columns:
            day_names = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
            data_boxplot = [self.data[self.data['dayofweek'] == i][self.target_col].dropna()
                          for i in range(7)]
            bp = ax3.boxplot(data_boxplot, labels=day_names, patch_artist=True)

            # Colorir boxes
            colors = plt.cm.Set3(np.linspace(0, 1, 7))
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)

            ax3.set_title('Vendas por Dia da Semana', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Dia da Semana', fontsize=10)
            ax3.set_ylabel('Vendas', fontsize=10)
            ax3.grid(True, alpha=0.3, axis='y')
        else:
            ax3.text(0.5, 0.5, 'Dados de dia da semana não disponíveis',
                    ha='center', va='center', transform=ax3.transAxes)

        # 4. Vendas mensais (agregação)
        ax4 = fig.add_subplot(gs[2, 0])
        monthly = self.data.set_index(self.date_col).resample('M')[self.target_col].sum()
        bars = ax4.bar(range(len(monthly)), monthly.values, color='#F18F01', alpha=0.7, edgecolor='black')
        ax4.set_title('Vendas Totais por Mês', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Mês', fontsize=10)
        ax4.set_ylabel('Vendas Totais', fontsize=10)
        ax4.grid(True, alpha=0.3, axis='y')

        # Colorir barras por quartil
        q1, q3 = np.percentile(monthly.values, [25, 75])
        for i, bar in enumerate(bars):
            if monthly.values[i] >= q3:
                bar.set_color('#06A77D')  # Verde para quartil superior
            elif monthly.values[i] <= q1:
                bar.set_color('#D62828')  # Vermelho para quartil inferior

        # 5. Mapa de calor mensal
        ax5 = fig.add_subplot(gs[2, 1])
        if 'month' in self.data.columns and 'year' in self.data.columns:
            pivot_table = self.data.pivot_table(
                values=self.target_col,
                index='month',
                columns='year',
                aggfunc='mean'
            )

            sns.heatmap(pivot_table, annot=True, fmt='.1f', cmap='YlOrRd',
                       ax=ax5, cbar_kws={'label': 'Vendas Médias'})
            ax5.set_title('Heatmap: Vendas Médias por Mês/Ano', fontsize=12, fontweight='bold')
            ax5.set_xlabel('Ano', fontsize=10)
            ax5.set_ylabel('Mês', fontsize=10)
        else:
            ax5.text(0.5, 0.5, 'Dados mensais/anuais não disponíveis',
                    ha='center', va='center', transform=ax5.transAxes)

        plt.suptitle('Painel de Análise de Vendas - Overview',
                    fontsize=16, fontweight='bold', y=0.995)

        return fig

    def plot_seasonal_analysis(self, figsize: Tuple[int, int] = (15, 10)) -> plt.Figure:
        """
        Análise de padrões sazonais.

        Returns:
            Figure com análises sazonais
        """
        logger.info("Gerando análise sazonal")

        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('Análise de Sazonalidade', fontsize=16, fontweight='bold')

        # 1. Média por mês
        if 'month' in self.data.columns:
            monthly_avg = self.data.groupby('month')[self.target_col].mean()
            axes[0, 0].plot(monthly_avg.index, monthly_avg.values,
                          marker='o', linewidth=2, markersize=8, color='#2E86AB')
            axes[0, 0].fill_between(monthly_avg.index, monthly_avg.values,
                                   alpha=0.3, color='#2E86AB')
            axes[0, 0].set_title('Vendas Médias por Mês', fontweight='bold')
            axes[0, 0].set_xlabel('Mês')
            axes[0, 0].set_ylabel('Vendas Médias')
            axes[0, 0].set_xticks(range(1, 13))
            axes[0, 0].grid(True, alpha=0.3)

        # 2. Média por dia da semana
        if 'dayofweek' in self.data.columns:
            day_avg = self.data.groupby('dayofweek')[self.target_col].mean()
            day_names = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
            colors = ['#06A77D' if i < 5 else '#D62828' for i in range(7)]
            axes[0, 1].bar(range(7), day_avg.values, color=colors, alpha=0.7, edgecolor='black')
            axes[0, 1].set_title('Vendas Médias por Dia da Semana', fontweight='bold')
            axes[0, 1].set_xlabel('Dia da Semana')
            axes[0, 1].set_ylabel('Vendas Médias')
            axes[0, 1].set_xticks(range(7))
            axes[0, 1].set_xticklabels(day_names)
            axes[0, 1].grid(True, alpha=0.3, axis='y')

        # 3. Média por trimestre
        if 'quarter' in self.data.columns:
            quarter_avg = self.data.groupby('quarter')[self.target_col].mean()
            axes[1, 0].bar(quarter_avg.index, quarter_avg.values,
                         color='#F18F01', alpha=0.7, edgecolor='black', width=0.6)
            axes[1, 0].set_title('Vendas Médias por Trimestre', fontweight='bold')
            axes[1, 0].set_xlabel('Trimestre')
            axes[1, 0].set_ylabel('Vendas Médias')
            axes[1, 0].set_xticks([1, 2, 3, 4])
            axes[1, 0].grid(True, alpha=0.3, axis='y')

        # 4. Vendas por hora do dia (se disponível) ou tendência anual
        if 'year' in self.data.columns:
            yearly_sum = self.data.groupby('year')[self.target_col].sum()
            axes[1, 1].plot(yearly_sum.index, yearly_sum.values,
                          marker='s', linewidth=3, markersize=10, color='#A23B72')
            axes[1, 1].set_title('Vendas Totais por Ano', fontweight='bold')
            axes[1, 1].set_xlabel('Ano')
            axes[1, 1].set_ylabel('Vendas Totais')
            axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()

        return fig

    def plot_correlation_heatmap(self, figsize: Tuple[int, int] = (14, 12)) -> plt.Figure:
        """
        Mapa de calor de correlação entre variáveis.

        Returns:
            Figure com heatmap de correlação
        """
        logger.info("Gerando mapa de calor de correlação")

        # Selecionar apenas colunas numéricas
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns

        # Selecionar as features mais importantes (correlação com target)
        if self.target_col in numeric_cols:
            correlations = self.data[numeric_cols].corrwith(self.data[self.target_col]).abs()
            correlations = correlations.sort_values(ascending=False)

            # Pegar top 20 features mais correlacionadas (ou todas se < 20)
            top_features = list(correlations.head(20).index)

            # Garantir que target está incluído
            if self.target_col not in top_features:
                top_features = [self.target_col] + top_features[:19]

            correlation_matrix = self.data[top_features].corr()
        else:
            # Se não tiver target, pegar primeiras 20 colunas
            top_cols = list(numeric_cols[:20])
            correlation_matrix = self.data[top_cols].corr()

        fig, ax = plt.subplots(figsize=figsize)

        # Criar máscara para triângulo superior
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))

        # Sem anotações para não poluir (muitas variáveis)
        sns.heatmap(correlation_matrix, mask=mask, annot=False,
                   cmap='coolwarm', center=0, vmin=-1, vmax=1,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8},
                   ax=ax)

        ax.set_title('Matriz de Correlação - Top 20 Variáveis Preditoras',
                    fontsize=16, fontweight='bold', pad=20)

        # Rotacionar labels para melhor legibilidade
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=9)

        plt.tight_layout()

        return fig

    def plot_feature_importance(self, feature_cols: List[str],
                               figsize: Tuple[int, int] = (10, 8)) -> plt.Figure:
        """
        Visualiza importância de features baseado em correlação com target.

        Args:
            feature_cols: Lista de colunas de features

        Returns:
            Figure com gráfico de importância
        """
        logger.info("Gerando gráfico de importância de features")

        # Calcular correlação com target
        correlations = {}
        for col in feature_cols:
            if col in self.data.columns and col != self.target_col:
                corr = self.data[col].corr(self.data[self.target_col])
                if not np.isnan(corr):
                    correlations[col] = abs(corr)

        # Ordenar por importância
        sorted_features = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
        features, importances = zip(*sorted_features) if sorted_features else ([], [])

        # Criar gráfico
        fig, ax = plt.subplots(figsize=figsize)

        colors = ['#06A77D' if imp > 0.5 else '#F18F01' if imp > 0.3 else '#D62828'
                 for imp in importances]

        bars = ax.barh(range(len(features)), importances, color=colors,
                       alpha=0.7, edgecolor='black')
        ax.set_yticks(range(len(features)))
        ax.set_yticklabels(features)
        ax.set_xlabel('Correlação Absoluta com Target', fontsize=11)
        ax.set_title('Importância de Features (Correlação)',
                    fontsize=14, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, axis='x')

        # Adicionar valores nas barras
        for i, (bar, val) in enumerate(zip(bars, importances)):
            ax.text(val + 0.01, i, f'{val:.3f}', va='center', fontsize=9)

        plt.tight_layout()

        return fig

    def plot_trend_analysis(self, window: int = 30,
                          figsize: Tuple[int, int] = (15, 8)) -> plt.Figure:
        """
        Análise de tendência com múltiplas médias móveis.

        Args:
            window: Janela base para médias móveis

        Returns:
            Figure com análise de tendência
        """
        logger.info("Gerando análise de tendência")

        fig, ax = plt.subplots(figsize=figsize)

        # Série original
        ax.plot(self.data[self.date_col], self.data[self.target_col],
               label='Observado', alpha=0.5, linewidth=1, color='gray')

        # Médias móveis
        windows = [window, window*2, window*3]
        colors = ['#2E86AB', '#F18F01', '#D62828']

        for w, color in zip(windows, colors):
            ma = self.data[self.target_col].rolling(window=w).mean()
            ax.plot(self.data[self.date_col], ma,
                   label=f'MA({w})', linewidth=2.5, color=color, alpha=0.8)

        ax.set_title('Análise de Tendência - Médias Móveis',
                    fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Data', fontsize=11)
        ax.set_ylabel('Vendas', fontsize=11)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        return fig

    def create_dashboard(self, output_dir: str = '../docs') -> List[str]:
        """
        Cria dashboard completo salvando todas as visualizações.

        Args:
            output_dir: Diretório para salvar as imagens

        Returns:
            Lista de caminhos dos arquivos salvos
        """
        logger.info("Criando dashboard completo")

        import os
        os.makedirs(output_dir, exist_ok=True)

        saved_files = []

        # 1. Overview
        fig = self.plot_overview()
        filepath = f'{output_dir}/dashboard_overview.png'
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        saved_files.append(filepath)
        plt.close(fig)
        logger.info(f"Salvo: {filepath}")

        # 2. Análise sazonal
        fig = self.plot_seasonal_analysis()
        filepath = f'{output_dir}/dashboard_seasonal.png'
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        saved_files.append(filepath)
        plt.close(fig)
        logger.info(f"Salvo: {filepath}")

        # 3. Correlação
        fig = self.plot_correlation_heatmap()
        filepath = f'{output_dir}/dashboard_correlation.png'
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        saved_files.append(filepath)
        plt.close(fig)
        logger.info(f"Salvo: {filepath}")

        # 4. Tendência
        fig = self.plot_trend_analysis()
        filepath = f'{output_dir}/dashboard_trend.png'
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        saved_files.append(filepath)
        plt.close(fig)
        logger.info(f"Salvo: {filepath}")

        # 5. Feature importance
        feature_cols = [col for col in self.data.columns
                       if col not in [self.date_col, self.target_col]]
        if feature_cols:
            fig = self.plot_feature_importance(feature_cols[:15])  # Top 15
            filepath = f'{output_dir}/dashboard_features.png'
            fig.savefig(filepath, dpi=150, bbox_inches='tight')
            saved_files.append(filepath)
            plt.close(fig)
            logger.info(f"Salvo: {filepath}")

        logger.info(f"Dashboard completo criado: {len(saved_files)} visualizações")

        return saved_files


def main():
    """Função principal para demonstração."""
    # Carregar dados
    data_path = '../data/processed/sales_data_transformed.csv'

    try:
        df = pd.read_csv(data_path, parse_dates=['date'])
        logger.info(f"Dados carregados: {len(df)} registros")
    except FileNotFoundError:
        logger.warning("Arquivo não encontrado. Gerando dados de exemplo...")
        from etl_pipeline import ETLPipeline

        pipeline = ETLPipeline({'name': 'Demo'})
        df = pipeline._generate_sample_data(730)

    # Criar visualizador
    viz = TimeSeriesVisualizer(df, date_col='date', target_col='sales')

    # Criar dashboard completo
    print("\n" + "="*70)
    print("GERANDO DASHBOARD DE VISUALIZAÇÕES")
    print("="*70)

    saved_files = viz.create_dashboard(output_dir='../docs')

    print("\n✓ Dashboard criado com sucesso!")
    print(f"\nArquivos salvos ({len(saved_files)}):")
    for filepath in saved_files:
        print(f"  - {filepath}")
    print("="*70)


if __name__ == "__main__":
    main()
