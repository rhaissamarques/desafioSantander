import pandas as pd
import json
from datetime import datetime

# EXTRACT - Extração dos Dados

def extrair_dados(arquivo_csv):
    print("=" * 50)
    print("INICIANDO EXTRAÇÃO DOS DADOS")
    print("=" * 50)
    
    try:
        df = pd.read_csv(arquivo_csv)
        print(f"\n✓ Dados extraídos com sucesso!")
        print(f"✓ Total de registros: {len(df)}")
        print(f"\nPrimeiros registros:")
        print(df.head())
        return df
    except FileNotFoundError:
        print(f"✗ Erro: Arquivo '{arquivo_csv}' não encontrado!")
        return None
    except Exception as e:
        print(f"✗ Erro na extração: {str(e)}")
        return None

# TRANSFORM - Transformação e Análise

def transformar_dados(df):
    """
    Transforma os dados extraídos, calculando métricas e gerando insights
    """
    print("\n" + "=" * 50)
    print("INICIANDO TRANSFORMAÇÃO DOS DADOS")
    print("=" * 50)

    df['area_unitaria_m2'] = df['largura_metros'] * df['comprimento_metros']
    df['area_total_m2'] = df['area_unitaria_m2'] * df['quantidade_produzida']
    
    def classificar_volume(quantidade):
        if quantidade >= 100:
            return "Alto Volume"
        elif quantidade >= 70:
            return "Médio Volume"
        else:
            return "Baixo Volume"
    
    df['classificacao_volume'] = df['quantidade_produzida'].apply(classificar_volume)
    
    insights = []
    
    # Produto mais produzido
    idx_mais_produzido = df['quantidade_produzida'].idxmax()
    produto_top = df.loc[idx_mais_produzido]
    insights.append({
        'tipo': 'Produto Líder',
        'descricao': f"{produto_top['tipo_tela']} é o produto mais produzido",
        'detalhes': f"{produto_top['quantidade_produzida']} unidades - {produto_top['area_total_m2']:.2f}m² totais"
    })
    
    # Eficiência por tipo
    producao_total = df['quantidade_produzida'].sum()
    for idx, row in df.iterrows():
        percentual = (row['quantidade_produzida'] / producao_total) * 100
        df.loc[idx, 'percentual_producao'] = percentual
        
        if percentual > 25:
            insights.append({
                'tipo': 'Alta Representatividade',
                'descricao': f"{row['tipo_tela']} representa {percentual:.1f}% da produção",
                'detalhes': f"Considerar aumentar capacidade ou diversificar"
            })
    
    # Área total produzida
    area_total_fabrica = df['area_total_m2'].sum()
    insights.append({
        'tipo': 'Produção Total',
        'descricao': f"Área total produzida: {area_total_fabrica:.2f}m²",
        'detalhes': f"Distribuída em {len(df)} tipos diferentes de telas"
    })
    
    # Cores mais utilizadas
    cores_counts = df['cor'].value_counts()
    insights.append({
        'tipo': 'Tendência de Cores',
        'descricao': f"Cor mais produzida: {cores_counts.index[0]}",
        'detalhes': f"Diversidade de {len(cores_counts)} cores diferentes"
    })
    
    # Recomendações
    df['recomendacao'] = df.apply(lambda row: gerar_recomendacao(row), axis=1)
    
    print("\n✓ Transformação concluída!")
    print(f"✓ {len(insights)} insights gerados")
    
    return df, insights

def gerar_recomendacao(row):
    """
    Gera recomendações personalizadas para cada tipo de tela
    """
    if row['classificacao_volume'] == "Alto Volume":
        return f"Manter estoque de matéria-prima para {row['tipo_tela']}. Considerar automação."
    elif row['classificacao_volume'] == "Médio Volume":
        return f"Produto estável. Avaliar oportunidades de aumento de demanda para {row['tipo_tela']}."
    else:
        return f"Baixa produção de {row['tipo_tela']}. Avaliar viabilidade ou estratégias de marketing."

# LOAD - Carregamento dos Resultados

def carregar_dados(df, insights, arquivo_saida_csv, arquivo_saida_json):
    """
    Carrega os dados transformados em arquivos de saída
    """
    print("\n" + "=" * 50)
    print("INICIANDO CARREGAMENTO DOS DADOS")
    print("=" * 50)
    
    try:
        df.to_csv(arquivo_saida_csv, index=False)
        print(f"\n✓ Dados transformados salvos em: {arquivo_saida_csv}")
        
        relatorio = {
            'data_processamento': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'total_registros': len(df),
            'metricas_gerais': {
                'producao_total_unidades': int(df['quantidade_produzida'].sum()),
                'area_total_m2': float(df['area_total_m2'].sum()),
                'area_media_unitaria_m2': float(df['area_unitaria_m2'].mean()),
                'tipos_diferentes': len(df['tipo_tela'].unique()),
                'cores_diferentes': len(df['cor'].unique())
            },
            'top_3_produtos': df.nlargest(3, 'quantidade_produzida')[
                ['tipo_tela', 'quantidade_produzida', 'area_total_m2']
            ].to_dict('records'),
            'insights': insights,
            'dados_detalhados': df.to_dict('records')
        }
        
        with open(arquivo_saida_json, 'w', encoding='utf-8') as f:
            json.dump(relatorio, f, indent=2, ensure_ascii=False)
        print(f"✓ Relatório completo salvo em: {arquivo_saida_json}")
        
        return True
    except Exception as e:
        print(f"✗ Erro no carregamento: {str(e)}")
        return False

# VISUALIZAÇÃO DOS RESULTADOS

def exibir_resultados(df, insights):
    """
    Exibe um resumo visual dos resultados
    """
    print("\n" + "=" * 50)
    print("RESUMO EXECUTIVO - FÁBRICA DE TELAS")
    print("=" * 50)
    
    print("\n📊 MÉTRICAS PRINCIPAIS:")
    print(f"   • Produção Total: {df['quantidade_produzida'].sum()} unidades")
    print(f"   • Área Total Produzida: {df['area_total_m2'].sum():.2f} m²")
    print(f"   • Tipos de Telas: {len(df)}")
    
    print("\n🎯 CLASSIFICAÇÃO POR VOLUME:")
    classificacao = df.groupby('classificacao_volume')['tipo_tela'].count()
    for classe, qtd in classificacao.items():
        print(f"   • {classe}: {qtd} produto(s)")
    
    print("\n💡 INSIGHTS PRINCIPAIS:")
    for i, insight in enumerate(insights, 1):
        print(f"\n   {i}. {insight['tipo']}")
        print(f"      → {insight['descricao']}")
        print(f"      → {insight['detalhes']}")
    
    print("\n📋 RECOMENDAÇÕES POR PRODUTO:")
    for idx, row in df.iterrows():
        print(f"\n   • {row['tipo_tela']}:")
        print(f"     {row['recomendacao']}")
    
    print("\n" + "=" * 50)

# EXECUÇÃO PRINCIPAL DO ETL

def main():
    """
    Função principal que orquestra todo o processo ETL
    """
    print("\n🏭 SISTEMA ETL - FÁBRICA DE TELAS")
    print("Processamento de Dados de Produção\n")
    
    arquivo_entrada = 'producao_telas.csv'
    arquivo_saida_csv = 'producao_telas_transformado.csv'
    arquivo_saida_json = 'relatorio_producao.json'

    df = extrair_dados(arquivo_entrada)
    if df is None:
        print("\n✗ ETL interrompido devido a erro na extração.")
        return
  
    df_transformado, insights = transformar_dados(df)

    sucesso = carregar_dados(df_transformado, insights, arquivo_saida_csv, arquivo_saida_json)
    
    if sucesso:
        exibir_resultados(df_transformado, insights)
        print("\n✓ ETL CONCLUÍDO COM SUCESSO!")
    else:
        print("\n✗ ETL finalizado com erros no carregamento.")

if __name__ == "__main__":
    main()
