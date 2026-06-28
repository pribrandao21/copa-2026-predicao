import streamlit as st
import oracledb
import pandas as pd

from config import DB_DSN, DB_PASSWORD, DB_USER

# Configuração da página do Streamlit
st.set_page_config(page_title="Dashboard de Predições - Copa 2026", layout="wide")

def carregar_dados_view():
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        query = "SELECT * FROM VW_ANALISE_PREDICAO"
        # O pandas lê a query e já transforma direto em uma tabela de dados (DataFrame)
        df = pd.read_sql(query, con=conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Erro ao conectar no Oracle: {e}")
        return pd.DataFrame()

def carregar_forca_selecoes():
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = conn.cursor()
        
        # Usamos NVL para garantir que se o Oracle se perder, ele traga pelo menos um valor padrão
        query = """
            SELECT s.nome as SELECAO, SUM(NVL(e.media_calculada, 0)) as FORCA_TOTAL
            FROM Jogadores j
            JOIN Estatisticas_Jogadores e ON j.id_jogador = e.id_jogador
            JOIN Selecoes s ON j.id_selecao = s.id_selecao
            GROUP BY s.nome
            ORDER BY FORCA_TOTAL DESC
        """
        
        cursor.execute(query)
        linhas = cursor.fetchall()
        
        colunas = [desc[0] for desc in cursor.description]
        df = pd.DataFrame(linhas, columns=colunas)
        
        cursor.close()
        conn.close()
        
        df.columns = df.columns.str.upper()
        return df
        
    except Exception as e:
        st.error(f"Erro na força: {e}")
        return pd.DataFrame()

# --- INTERFACE DO DASHBOARD ---
st.title("🏆 Modelo Preditivo - Copa do Mundo 2026")
st.markdown("Análise de dados individual dos atletas vs. Resultados Reais da API")

# Carregar dados do banco
df_jogos = carregar_dados_view()
df_forca = carregar_forca_selecoes()

if not df_jogos.empty:
    
    # --- LINHA 1: KPIs (Métricas Principais) ---
    col1, col2, col3 = st.columns(3)
    
    total_jogos = len(df_jogos[df_jogos['STATUS'] == 'FINISHED'])
    acertos = len(df_jogos[df_jogos['RESULTADO_ANALISE'] == 'Acertou Vencedor/Empate'])
    
    taxa_acerto = (acertos / total_jogos * 100) if total_jogos > 0 else 0.0
    
    with col1:
        st.metric(label="Total de Jogos Encerrados", value=total_jogos)
    with col2:
        st.metric(label="Palpites Certos (Vencedor/Empate)", value=acertos)
    with col3:
        st.metric(label="Taxa de Assertividade do Modelo", value=f"{taxa_acerto:.1f}%")
        
    st.divider()
    
    # --- LINHA 2: Gráficos e Filtros ---
    # --- LINHA 2: Gráficos e Filtros ---
    # --- LINHA 2: Gráficos e Filtros ---
    col_esquerda, col_direita = st.columns([1, 2])
    
    with col_esquerda:
        st.subheader("🔥 Top Favoritos (Força do Elenco)")
        if not df_forca.empty and df_forca['FORCA_TOTAL'].sum() > 0:
            # Configura explicitamente o índice e plota o gráfico de barras
            df_plot = df_forca.set_index('SELECAO')
            st.bar_chart(df_plot['FORCA_TOTAL'].head(10))
        else:
            # Se os dados vierem zerados, o Streamlit vai nos avisar aqui em vez de mostrar a tabela feia
            st.warning("Os dados de força foram encontrados, mas a soma resultou em zero. Verifique os scouts.")
            
    with col_direita:
        st.subheader("📅 Histórico de Confrontos")
        
        # Filtro interativo por país
        paises = sorted(list(set(df_jogos['MANDANTE'].unique()) | set(df_jogos['VISITANTE'].unique())))
        pais_selecionado = st.selectbox("Filtrar jogos por Seleção:", ["Todos"] + paises)
        
        # Filtrando a tabela dinamicamente
        if pais_selecionado != "Todos":
            df_filtrado = df_jogos[(df_jogos['MANDANTE'] == pais_selecionado) | (df_jogos['VISITANTE'] == pais_selecionado)]
        else:
            df_filtrado = df_jogos
            
        # Renomeando colunas para exibição limpa na tela
        df_exibicao = df_filtrado[['FASE', 'MANDANTE', 'PREV_GOLS_M', 'PREV_GOLS_V', 'VISITANTE', 'REAL_GOLS_M', 'REAL_GOLS_V', 'RESULTADO_ANALISE']]
        st.dataframe(df_exibicao, use_container_width=True)

else:
    st.warning("Sem dados disponíveis para exibir no Dashboard. Verifique suas tabelas.")