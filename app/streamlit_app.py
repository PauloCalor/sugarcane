# src/app/streamlit_app.py
from crewai import Crew, Task
from src.tools.smart_md_reader import SmartMDReaderTool
from src.tools.csv_tool import CSVTool
from src.agents.gestor_agronomico import gestor_agronomico
from src.agents.cientista_dados import cientista_dados
from src.agents.analista_dados import analista_dados
from src.agents.agronomo_perplexity import agronomo_perplexity
from src.agents.engenheiro_dados import engenheiro_dados
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
import json
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Adiciona o diretório raiz ao path para importar módulos do projeto
sys.path.append(os.path.abspath(
    os.path.join(os.path.dirname(__file__), '../..')))

# Importa componentes do projeto

# Configuração da página
st.set_page_config(
    page_title="SUGARCANE MVP - Análise de Dados Agrícolas",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Função para carregar dados


@st.cache_data
def carregar_dados(arquivo):
    try:
        return pd.read_csv(arquivo)
    except Exception as e:
        st.error(f"Erro ao carregar dados: {str(e)}")
        return None

# Função para carregar resultados de exploração


@st.cache_data
def carregar_resultados_exploracao(arquivo):
    try:
        with open(arquivo, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Erro ao carregar resultados de exploração: {str(e)}")
        return None

# Função para executar consulta com agentes


def executar_consulta_agentes(consulta, agentes_selecionados):
    with st.spinner("Consultando agentes... Isso pode levar alguns minutos."):
        try:
            # Seleciona os agentes conforme escolha do usuário
            agentes = []
            if "Engenheiro de Dados" in agentes_selecionados:
                agentes.append(engenheiro_dados)
            if "Agrônomo" in agentes_selecionados:
                agentes.append(agronomo_perplexity)
            if "Analista de Dados" in agentes_selecionados:
                agentes.append(analista_dados)
            if "Cientista de Dados" in agentes_selecionados:
                agentes.append(cientista_dados)
            if "Gestor Agronômico" in agentes_selecionados:
                agentes.append(gestor_agronomico)

            # Cria a tarefa
            tarefa = Task(
                description=f"Analise a seguinte consulta e forneça insights relevantes: {consulta}",
                agent=agentes[0] if agentes else engenheiro_dados,
                expected_output="Análise detalhada com insights e recomendações"
            )

            # Cria a crew
            crew = Crew(
                agents=agentes,
                tasks=[tarefa],
                verbose=True
            )

            # Executa a consulta
            resultado = crew.kickoff()
            return resultado
        except Exception as e:
            st.error(f"Erro ao executar consulta: {str(e)}")
            return f"Ocorreu um erro na consulta: {str(e)}"


# Sidebar
st.sidebar.title("SUGARCANE MVP")
st.sidebar.image(
    "https://img.freepik.com/free-vector/sugar-cane-plant-flat-illustration_98292-7591.jpg", width=100)

# Menu de navegação
pagina = st.sidebar.radio(
    "Navegação",
    ["Dashboard", "Exploração de Dados", "Consulta aos Agentes", "Documentação"]
)

# Carrega dados
df_talhoes = carregar_dados("data/processed/talhoes_processados.csv")
resultados_exploracao = carregar_resultados_exploracao(
    "data/processed/resultados_exploracao.json")

# Dashboard
if pagina == "Dashboard":
    st.title("Dashboard - Visão Geral da Produção de Cana-de-Açúcar")

    # Métricas principais
    if df_talhoes is not None:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if 'produtividade' in df_talhoes.columns:
                prod_media = df_talhoes['produtividade'].mean()
                st.metric("Produtividade Média (TCH)", f"{prod_media:.2f}")
            else:
                st.metric("Produtividade Média (TCH)", "N/D")

        with col2:
            if 'atr' in df_talhoes.columns:
                atr_medio = df_talhoes['atr'].mean()
                st.metric("ATR Médio (kg/t)", f"{atr_medio:.2f}")
            else:
                st.metric("ATR Médio (kg/t)", "N/D")

        with col3:
            if 'area' in df_talhoes.columns:
                area_total = df_talhoes['area'].sum()
                st.metric("Área Total (ha)", f"{area_total:.2f}")
            else:
                st.metric("Área Total (ha)", "N/D")

        with col4:
            if 'precipitacao' in df_talhoes.columns:
                precip_media = df_talhoes['precipitacao'].mean()
                st.metric("Precipitação Média (mm)", f"{precip_media:.2f}")
            else:
                st.metric("Precipitação Média (mm)", "N/D")

        # Gráficos
        st.subheader("Análise Visual")

        tab1, tab2, tab3 = st.tabs(["Produtividade", "Clima", "Correlações"])

        with tab1:
            if 'produtividade' in df_talhoes.columns:
                # Histograma de produtividade
                fig = px.histogram(
                    df_talhoes,
                    x='produtividade',
                    nbins=20,
                    title="Distribuição de Produtividade (TCH)",
                    labels={'produtividade': 'Produtividade (TCH)'},
                    color_discrete_sequence=['green']
                )
                st.plotly_chart(fig, use_container_width=True)

                # Produtividade por variedade se disponível
                if 'variedade' in df_talhoes.columns:
                    fig = px.box(
                        df_talhoes,
                        x='variedade',
                        y='produtividade',
                        title="Produtividade por Variedade",
                        labels={
                            'produtividade': 'Produtividade (TCH)', 'variedade': 'Variedade'},
                        color='variedade'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Dados de produtividade não disponíveis")

        with tab2:
            if 'precipitacao' in df_talhoes.columns and 'temperatura' in df_talhoes.columns:
                # Relação entre precipitação e temperatura
                fig = px.scatter(
                    df_talhoes,
                    x='precipitacao',
                    y='temperatura',
                    title="Relação entre Precipitação e Temperatura",
                    labels={
                        'precipitacao': 'Precipitação (mm)', 'temperatura': 'Temperatura (°C)'},
                    color='produtividade' if 'produtividade' in df_talhoes.columns else None,
                    size='area' if 'area' in df_talhoes.columns else None,
                    hover_data=[
                        'talhao'] if 'talhao' in df_talhoes.columns else None
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Dados climáticos completos não disponíveis")

        with tab3:
            # Matriz de correlação
            colunas_numericas = df_talhoes.select_dtypes(
                include=['number']).columns
            if len(colunas_numericas) > 1:
                corr = df_talhoes[colunas_numericas].corr()

                fig = px.imshow(
                    corr,
                    text_auto=True,
                    aspect="auto",
                    color_continuous_scale='RdBu_r',
                    title="Matriz de Correlação"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Dados insuficientes para análise de correlação")
    else:
        st.error("Não foi possível carregar os dados para o dashboard")

# Exploração de Dados
elif pagina == "Exploração de Dados":
    st.title("Exploração de Dados")

    if resultados_exploracao is not None:
        # Abas para diferentes tipos de análise
        tab1, tab2, tab3, tab4 = st.tabs(
            ["Estatísticas", "Correlações", "Distribuições", "Visualizações"])

        with tab1:
            st.subheader("Estatísticas Descritivas")
            if 'estatisticas' in resultados_exploracao:
                estatisticas = pd.DataFrame(
                    resultados_exploracao['estatisticas'])
                st.dataframe(estatisticas)
            else:
                st.info("Estatísticas descritivas não disponíveis")

        with tab2:
            st.subheader("Análise de Correlações")
            if 'correlacoes_fortes' in resultados_exploracao:
                correlacoes_fortes = pd.DataFrame(
                    resultados_exploracao['correlacoes_fortes'])
                if not correlacoes_fortes.empty:
                    st.dataframe(correlacoes_fortes)

                    # Visualiza as correlações mais fortes
                    if len(correlacoes_fortes) > 0:
                        st.subheader("Correlações Mais Significativas")
                        for i, corr in enumerate(resultados_exploracao['correlacoes_fortes'][:3]):
                            st.write(
                                f"{i+1}. **{corr['variavel1']}** e **{corr['variavel2']}**: {corr['correlacao']:.2f}")
                else:
                    st.info("Nenhuma correlação forte identificada")
            else:
                st.info("Análise de correlações não disponível")

        with tab3:
            st.subheader("Distribuição das Variáveis")
            if 'distribuicoes' in resultados_exploracao:
                for variavel, dados in resultados_exploracao['distribuicoes'].items():
                    st.write(f"### {variavel.capitalize()}")

                    col1, col2 = st.columns(2)
                    with col1:
                        st.write("**Estatísticas Básicas:**")
                        st.write(f"- Média: {dados['media']:.2f}")
                        st.write(f"- Mediana: {dados['mediana']:.2f}")
                        st.write(
                            f"- Desvio Padrão: {dados['desvio_padrao']:.2f}")
                        st.write(f"- Mínimo: {dados['minimo']:.2f}")
                        st.write(f"- Máximo: {dados['maximo']:.2f}")

                    with col2:
                        st.write("**Teste de Normalidade:**")
                        normalidade = dados['normalidade']
                        st.write(f"- Teste: {normalidade['teste']}")
                        st.write(f"- p-valor: {normalidade['p_valor']:.4f}")
                        st.write(
                            f"- Distribuição: {'Normal' if normalidade['normal'] else 'Não-Normal'}")

                    # Histograma se os dados estiverem disponíveis
                    if df_talhoes is not None and variavel in df_talhoes.columns:
                        fig = px.histogram(
                            df_talhoes,
                            x=variavel,
                            nbins=20,
                            title=f"Distribuição de {variavel.capitalize()}",
                            color_discrete_sequence=['blue']
                        )
                        st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Análise de distribuições não disponível")

        with tab4:
            st.subheader("Visualizações")
            if 'visualizacoes' in resultados_exploracao:
                # Organiza visualizações por tipo
                tipos_viz = {}
                for viz in resultados_exploracao['visualizacoes']:
                    tipo = viz['tipo']
                    if tipo not in tipos_viz:
                        tipos_viz[tipo] = []
                    tipos_viz[tipo].append(viz)

                # Cria abas para cada tipo de visualização
                if tipos_viz:
                    viz_tabs = st.tabs(list(tipos_viz.keys()))

                    for i, (tipo, visualizacoes) in enumerate(tipos_viz.items()):
                        with viz_tabs[i]:
                            for viz in visualizacoes:
                                st.write(f"**{viz['variavel']}**")
                                try:
                                    st.image(viz['arquivo'])
                                except:
                                    st.error(
                                        f"Não foi possível carregar a imagem: {viz['arquivo']}")
                else:
                    st.info("Nenhuma visualização disponível")
            else:
                st.info("Visualizações não disponíveis")
    else:
        st.error("Não foi possível carregar os resultados da exploração de dados")

# Consulta aos Agentes
elif pagina == "Consulta aos Agentes":
    st.title("Consulta aos Agentes Inteligentes")

    st.write("""
    Nesta seção, você pode fazer consultas aos agentes especializados do sistema.
    Cada agente tem conhecimentos e habilidades específicas para análise de dados de cana-de-açúcar.
    """)

    # Seleção de agentes
    agentes_disponiveis = [
        "Engenheiro de Dados",
        "Agrônomo",
        "Analista de Dados",
        "Cientista de Dados",
        "Gestor Agronômico"
    ]

    agentes_selecionados = st.multiselect(
        "Selecione os agentes para consulta:",
        agentes_disponiveis,
        default=["Analista de Dados"]
    )

    if not agentes_selecionados:
        st.warning("Selecione pelo menos um agente para realizar a consulta.")

    # Campo de consulta
    consulta = st.text_area(
        "Digite sua consulta:",
        height=100,
        placeholder="Ex: Quais fatores mais influenciam a produtividade da cana-de-açúcar nos talhões analisados?"
    )

    # Botão de consulta
    if st.button("Consultar Agentes") and consulta and agentes_selecionados:
        resultado = executar_consulta_agentes(consulta, agentes_selecionados)

        st.subheader("Resposta dos Agentes:")
        st.markdown(resultado)

        # Salva o histórico de consultas
        if 'historico_consultas' not in st.session_state:
            st.session_state.historico_consultas = []

        st.session_state.historico_consultas.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'consulta': consulta,
            'agentes': agentes_selecionados,
            'resposta': resultado
        })

    # Exibe histórico de consultas
    if 'historico_consultas' in st.session_state and st.session_state.historico_consultas:
        st.subheader("Histórico de Consultas")

        for i, item in enumerate(reversed(st.session_state.historico_consultas)):
            with st.expander(f"Consulta {len(st.session_state.historico_consultas) - i}: {item['consulta'][:50]}... ({item['timestamp']})"):
                st.write(
                    f"**Agentes consultados:** {', '.join(item['agentes'])}")
                st.write(f"**Consulta completa:** {item['consulta']}")
                st.markdown(f"**Resposta:**\n{item['resposta']}")

# Documentação
elif pagina == "Documentação":
    st.title("Documentação do Sistema")

    st.write("""
    ## Sobre o SUGARCANE MVP
    
    Este sistema é um Produto Mínimo Viável (MVP) para análise, predição e apoio à tomada de decisão 
    em usinas de cana-de-açúcar, utilizando dados agronômicos, climáticos, operacionais e de mercado.
    
    ### Principais Funcionalidades
    
    1. **Dashboard Analítico**: Visualização de métricas-chave e gráficos interativos
    2. **Exploração de Dados**: Análise estatística detalhada dos dados de talhões
    3. **Consulta a Agentes Inteligentes**: Interface para interagir com agentes especializados
    4. **Documentação**: Informações sobre o sistema e seu funcionamento
    
    ### Agentes Disponíveis
    
    - **Engenheiro de Dados**: Especialista em preparar e interpretar datasets agrícolas
    - **Agrônomo**: Especialista em agronomia com acesso a documentos e internet
    - **Analista de Dados**: Especialista em análise de dados para extrair insights
    - **Cientista de Dados**: Especialista em modelos preditivos para agricultura
    - **Gestor Agronômico**: Coordenador de operações agrícolas para decisões estratégicas
    
    ### Estrutura de Dados
    
    O sistema utiliza dados organizados nas seguintes categorias:
    
    - **Dados Brutos**: Informações coletadas diretamente do campo
    - **Dados Processados**: Dados limpos e transformados para análise
    - **Base de Conhecimento**: Documentos e informações de referência
    - **Visualizações**: Gráficos e representações visuais dos dados
    
    ### Como Utilizar
    
    1. Navegue pelas diferentes seções usando o menu lateral
    2. Explore os dados e visualizações no Dashboard e na seção de Exploração
    3. Faça consultas específicas aos agentes na seção de Consulta
    4. Consulte esta documentação para mais informações sobre o sistema
    """)

    # Exibe documentação dos agentes
    with st.expander("Documentação dos Agentes"):
        st.write("""
        ### Engenheiro de Dados
        
        **Função**: Preparar, limpar e interpretar datasets agrícolas
        
        **Ferramentas**:
        - CSVTool: Para manipulação de arquivos CSV
        - MDReaderTool: Para leitura de documentação técnica
        
        **Capacidades**:
        - Limpeza e transformação de dados
        - Interpretação de estruturas de dados
        - Preparação de datasets para análise
        
        ### Agrônomo
        
        **Função**: Responder perguntas técnicas sobre agronomia
        
        **Ferramentas**:
        - MDReaderTool: Para consulta a documentos internos
        - PerplexityTool: Para busca de informações externas
        
        **Capacidades**:
        - Análise de práticas agrícolas
        - Recomendações de manejo
        - Interpretação de dados climáticos e de solo
        
        ### Analista de Dados
        
        **Função**: Analisar datasets para extrair insights
        
        **Ferramentas**:
        - CSVTool: Para análise de dados tabulares
        - MDReaderTool: Para consulta a documentação
        - RAGTool: Para consulta à base de conhecimento
        
        **Capacidades**:
        - Identificação de padrões e tendências
        - Análise estatística
        - Geração de insights acionáveis
        
        ### Cientista de Dados
        
        **Função**: Desenvolver modelos preditivos
        
        **Ferramentas**:
        - CSVTool: Para manipulação de dados
        - RAGTool: Para consulta à base de conhecimento
        
        **Capacidades**:
        - Criação de modelos de machine learning
        - Previsão de produtividade e qualidade
        - Análise de fatores de influência
        
        ### Gestor Agronômico
        
        **Função**: Coordenar operações e tomar decisões estratégicas
        
        **Ferramentas**:
        - CSVTool: Para análise de dados
        - MDReaderTool: Para consulta a documentos
        - PerplexityTool: Para busca de informações externas
        
        **Capacidades**:
        - Tomada de decisão baseada em dados
        - Otimização de operações agrícolas
        - Planejamento estratégico
        """)

    # Exibe documentação das ferramentas
    with st.expander("Documentação das Ferramentas"):
        st.write("""
        ### CSVTool
        
        **Função**: Ferramenta para leitura, análise e manipulação de dados em arquivos CSV
        
        **Operações**:
        - **resumo**: Gera um resumo do dataset com estatísticas básicas
        - **filtrar**: Filtra dados com base em expressões de consulta
        - **estatisticas**: Gera estatísticas descritivas detalhadas
        
        ### MDReaderTool
        
        **Função**: Ferramenta para leitura de arquivos Markdown estruturados
        
        **Capacidades**:
        - Extração de tags e metadados
        - Filtragem por palavra-chave
        - Leitura de documentação técnica
        
        ### PerplexityTool
        
        **Função**: Ferramenta para pesquisa na web usando a API Perplexity
        
        **Capacidades**:
        - Busca de informações atualizadas
        - Foco em temas específicos (agricultura, clima, mercado)
        - Formatação de resultados com fontes
        
        ### RAGTool
        
        **Função**: Ferramenta de Retrieval-Augmented Generation para consulta em base de conhecimento
        
        **Capacidades**:
        - Consulta semântica à base de conhecimento
        - Recuperação de documentos relevantes
        - Síntese de respostas baseadas em múltiplas fontes
        
        ### MarketTool
        
        **Função**: Ferramenta para análise de mercado de açúcar e etanol
        
        **Operações**:
        - **precos**: Análise de preços históricos
        - **tendencia**: Análise de tendências de mercado
        - **projecao**: Projeção de preços futuros
        """)

    # Exibe informações sobre a estrutura de arquivos
    with st.expander("Estrutura de Arquivos"):
        st.code("""
sugarcane_mvp/
├── data/
│   ├── knowledge_base/  # Base de conhecimento para RAG
│   ├── processed/       # Dados processados
│   ├── raw/             # Dados brutos
│   └── talhoes_matriz_clima.csv
│   └── talhoes_matriz_final_para_agentes.csv
├── docs/                # Documentação do projeto
├── models/              # Modelos de machine learning
│   └── pipeline/        # Pipeline de processamento
├── src/
│   ├── agents/          # Agentes especializados
│   ├── app/             # Aplicação Streamlit
│   └── tools/           # Ferramentas para os agentes
├── env/                 # Ambiente virtual
├── README.md            # Documentação principal
└── requirements.txt     # Dependências do projeto
        """)

# Rodapé
st.sidebar.markdown("---")
st.sidebar.info(
    "SUGARCANE MVP v1.0.0\n\n"
    "Desenvolvido com CrewAI e Streamlit"
)

# Data de atualização
st.sidebar.text(f"Última atualização: {datetime.now().strftime('%d/%m/%Y')}")
