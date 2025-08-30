import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import json
import subprocess
import time
import requests
from pathlib import Path
import logging
import webbrowser

# Configuração da página
st.set_page_config(
    page_title="Agent BD Vosk Evolution",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
    }
    
    .status-online {
        color: #28a745;
        font-weight: bold;
    }
    
    .status-offline {
        color: #dc3545;
        font-weight: bold;
    }
    
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    
    .stSelectbox > div > div {
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=60)  # Cache por 60 segundos
def load_env_config():
    """Carrega configurações do arquivo .env"""
    config = {}
    try:
        if os.path.exists('.env'):
            with open('.env', 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if '=' in line and not line.startswith('#') and line:
                        try:
                            key, value = line.split('=', 1)
                            config[key.strip()] = value.strip()
                        except ValueError:
                            continue
    except Exception as e:
        st.error(f"Erro ao carregar configurações: {e}")
    return config

def save_env_config(config):
    """Salva configurações no arquivo .env"""
    with open('.env', 'w') as f:
        f.write("# Evolution API Configuration\n")
        f.write(f"EVOLUTION_API_URL={config.get('EVOLUTION_API_URL', '')}\n")
        f.write(f"EVOLUTION_API_KEY={config.get('EVOLUTION_API_KEY', '')}\n")
        f.write(f"INSTANCE_NAME={config.get('INSTANCE_NAME', '')}\n\n")
        
        f.write("# OpenRouter Configuration\n")
        f.write(f"OPENROUTER_API_KEY={config.get('OPENROUTER_API_KEY', '')}\n")
        f.write(f"OPENROUTER_MODEL={config.get('OPENROUTER_MODEL', 'microsoft/wizardlm-2-8x22b')}\n")
        f.write(f"OPENROUTER_BASE_URL={config.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')}\n\n")
        
        f.write("# Google Gemini Configuration\n")
        f.write(f"GEMINI_API_KEY={config.get('GEMINI_API_KEY', '')}\n")
        f.write(f"GEMINI_MODEL={config.get('GEMINI_MODEL', 'gemini-1.5-flash')}\n\n")
        
        f.write("# LLM Provider Selection (openrouter, gemini, or local)\n")
        f.write(f"LLM_PROVIDER={config.get('LLM_PROVIDER', 'gemini')}\n\n")
        
        f.write("# Database Configuration\n")
        f.write(f"DATABASE_URL={config.get('DATABASE_URL', '')}\n\n")
        
        f.write("# Application Settings\n")
        f.write(f"LOG_LEVEL={config.get('LOG_LEVEL', 'INFO')}\n")
        f.write(f"DEBUG_MODE={config.get('DEBUG_MODE', 'False')}\n\n")
        
        f.write("# Audio Processing Settings\n")
        f.write(f"MAX_AUDIO_SIZE_MB={config.get('MAX_AUDIO_SIZE_MB', '10')}\n")
        f.write(f"AUDIO_TIMEOUT_SECONDS={config.get('AUDIO_TIMEOUT_SECONDS', '30')}\n")

@st.cache_data(ttl=30)  # Cache por 30 segundos
def check_service_status():
    """Verifica o status dos serviços"""
    status = {
        'api': False,
        'vosk': False,
        'piper': False,
        'evolution': False
    }
    
    try:
        # Verificar API FastAPI (timeout reduzido)
        response = requests.get('http://localhost:8000/', timeout=2)
        status['api'] = response.status_code == 200
    except:
        status['api'] = False
    
    try:
        # Verificar modelos (verificação local, mais rápida)
        status['vosk'] = os.path.exists('models/vosk/vosk-model-small-pt-0.3')
        status['piper'] = os.path.exists('models/piper/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx')
    except:
        status['vosk'] = False
        status['piper'] = False
    
    try:
        # Verificar Evolution API (timeout reduzido)
        config = load_env_config()
        evolution_url = config.get('EVOLUTION_API_URL', '')
        if evolution_url and evolution_url != 'http://localhost:8080':
            response = requests.get(evolution_url, timeout=2)
            status['evolution'] = response.status_code == 200
        else:
            status['evolution'] = False
    except:
        status['evolution'] = False
    
    return status

def main():
    # Header principal
    st.markdown("""
    <div class="main-header">
        <h1>🤖 Agent BD Vosk Evolution</h1>
        <p>Interface de Administração e Monitoramento</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Inicializar status
    status = check_service_status()
    
    # Sidebar
    st.sidebar.markdown("### 🎛️ Painel de Controle")
    
    page = st.sidebar.selectbox(
        "Selecione uma página:",
        ["🏠 Dashboard", "🔧 Configurações", "🎤 Teste de Áudio", "📊 Consulta de Dados", "📋 Logs", "🔗 Evolution API"],
        key="page_selector"
    )
    
    st.sidebar.markdown("---")
    
    # Status dos serviços
    st.sidebar.markdown("### 📊 Status dos Serviços")
    
    # Usar métricas do sidebar
    st.sidebar.metric("🚀 API", "Online" if status['api'] else "Offline")
    st.sidebar.metric("🎤 Vosk", "Pronto" if status['vosk'] else "Erro")
    st.sidebar.metric("🔊 Piper", "Pronto" if status['piper'] else "Erro")
    st.sidebar.metric("📱 Evolution", "Conectado" if status['evolution'] else "Desconectado")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ Informações")
    st.sidebar.info("💡 Use o menu acima para navegar entre as funcionalidades")
    
    # Conteúdo principal baseado na página selecionada
    if page == "🏠 Dashboard":
        show_dashboard(status)
    elif page == "🔧 Configurações":
        show_settings()
    elif page == "🎤 Teste de Áudio":
        show_audio_test()
    elif page == "📊 Consulta de Dados":
        show_data_query()
    elif page == "📋 Logs":
        show_logs()
    elif page == "🔗 Evolution API":
        show_evolution_config()

def show_dashboard(status):
    st.header("📊 Dashboard Principal")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🚀 API Status",
            value="Online" if status['api'] else "Offline",
            delta="Funcionando" if status['api'] else "Verificar"
        )
    
    with col2:
        st.metric(
            label="🎤 STT (Vosk)",
            value="Pronto" if status['vosk'] else "Erro",
            delta="Modelo carregado" if status['vosk'] else "Modelo não encontrado"
        )
    
    with col3:
        st.metric(
            label="🔊 TTS (Piper)",
            value="Pronto" if status['piper'] else "Erro",
            delta="Modelo carregado" if status['piper'] else "Modelo não encontrado"
        )
    
    with col4:
        st.metric(
            label="📱 Evolution API",
            value="Conectado" if status['evolution'] else "Desconectado",
            delta="WhatsApp ativo" if status['evolution'] else "Verificar configuração"
        )
    
    st.markdown("---")
    
    # Gráficos e estatísticas
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Estatísticas de Uso")
        
        # Dados simulados para demonstração
        usage_data = pd.DataFrame({
            'Hora': pd.date_range('2024-01-01 00:00', periods=24, freq='H'),
            'Mensagens': [5, 3, 1, 0, 0, 2, 8, 15, 22, 18, 25, 30, 28, 35, 32, 28, 25, 20, 15, 12, 8, 6, 4, 3]
        })
        
        fig = px.line(usage_data, x='Hora', y='Mensagens', title='Mensagens por Hora')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Tipos de Consulta")
        
        query_types = pd.DataFrame({
            'Tipo': ['Vendas', 'Produtos', 'Vendedores', 'Relatórios', 'Outros'],
            'Quantidade': [45, 25, 15, 10, 5]
        })
        
        fig = px.pie(query_types, values='Quantidade', names='Tipo', title='Distribuição de Consultas')
        st.plotly_chart(fig, use_container_width=True)
    
    # Logs recentes
    st.subheader("📋 Logs Recentes")
    if os.path.exists('logs/agent_logs.log'):
        with open('logs/agent_logs.log', 'r') as f:
            lines = f.readlines()
            recent_logs = lines[-10:] if len(lines) > 10 else lines
            
        for log in recent_logs:
            if 'ERROR' in log:
                st.error(log.strip())
            elif 'WARNING' in log:
                st.warning(log.strip())
            else:
                st.info(log.strip())
    else:
        st.info("Nenhum log encontrado. Inicie a aplicação para gerar logs.")

def show_settings():
    st.header("⚙️ Configurações do Sistema")
    
    config = load_env_config()
    
    # Abas de configuração
    tab1, tab2, tab3, tab4 = st.tabs(["🔗 Evolution API", "🤖 LLM Providers", "🎵 Áudio", "🗄️ Banco de Dados"])
    
    with tab1:
        st.subheader("Evolution API")
        
        evolution_url = st.text_input("URL da Evolution API", value=config.get('EVOLUTION_API_URL', 'http://localhost:8080'))
        evolution_key = st.text_input("API Key", value=config.get('EVOLUTION_API_KEY', ''), type="password")
        instance_name = st.text_input("Nome da Instância", value=config.get('INSTANCE_NAME', ''))
        
        config['EVOLUTION_API_URL'] = evolution_url
        config['EVOLUTION_API_KEY'] = evolution_key
        config['INSTANCE_NAME'] = instance_name
    
    with tab2:
        st.subheader("Provedores de LLM")
        
        llm_provider = st.selectbox(
            "Provedor Principal",
            ["gemini", "openrouter", "local"],
            index=["gemini", "openrouter", "local"].index(config.get('LLM_PROVIDER', 'gemini'))
        )
        
        config['LLM_PROVIDER'] = llm_provider
        
        if llm_provider == "gemini":
            gemini_key = st.text_input("Gemini API Key", value=config.get('GEMINI_API_KEY', ''), type="password")
            gemini_model = st.selectbox("Modelo Gemini", ["gemini-1.5-flash", "gemini-1.5-pro"], 
                                      index=0 if config.get('GEMINI_MODEL', 'gemini-1.5-flash') == 'gemini-1.5-flash' else 1)
            config['GEMINI_API_KEY'] = gemini_key
            config['GEMINI_MODEL'] = gemini_model
            
        elif llm_provider == "openrouter":
            openrouter_key = st.text_input("OpenRouter API Key", value=config.get('OPENROUTER_API_KEY', ''), type="password")
            openrouter_model = st.text_input("Modelo OpenRouter", value=config.get('OPENROUTER_MODEL', 'microsoft/wizardlm-2-8x22b'))
            config['OPENROUTER_API_KEY'] = openrouter_key
            config['OPENROUTER_MODEL'] = openrouter_model
    
    with tab3:
        st.subheader("Configurações de Áudio")
        
        max_size = st.number_input("Tamanho máximo do áudio (MB)", min_value=1, max_value=50, 
                                 value=int(config.get('MAX_AUDIO_SIZE_MB', 10)))
        timeout = st.number_input("Timeout de processamento (segundos)", min_value=10, max_value=120,
                                value=int(config.get('AUDIO_TIMEOUT_SECONDS', 30)))
        
        config['MAX_AUDIO_SIZE_MB'] = str(max_size)
        config['AUDIO_TIMEOUT_SECONDS'] = str(timeout)
    
    with tab4:
        st.subheader("Banco de Dados")
        
        db_url = st.text_input("URL do Banco", value=config.get('DATABASE_URL', ''), 
                              placeholder="postgresql://user:password@localhost:5432/dbname")
        log_level = st.selectbox("Nível de Log", ["DEBUG", "INFO", "WARNING", "ERROR"],
                               index=["DEBUG", "INFO", "WARNING", "ERROR"].index(config.get('LOG_LEVEL', 'INFO')))
        
        config['DATABASE_URL'] = db_url
        config['LOG_LEVEL'] = log_level
    
    # Botão para salvar
    if st.button("💾 Salvar Configurações", type="primary"):
        save_env_config(config)
        st.success("✅ Configurações salvas com sucesso!")
        st.info("🔄 Reinicie a aplicação para aplicar as mudanças.")

def show_audio_test():
    st.header("🎤 Teste de Áudio")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎙️ Teste STT (Speech-to-Text)")
        
        # Informações sobre formatos suportados
        st.info("📁 Formatos suportados: WAV, MP3, OGG, M4A, FLAC")
        
        uploaded_file = st.file_uploader("Envie um arquivo de áudio", type=['wav', 'mp3', 'ogg', 'm4a', 'flac'])
        
        if uploaded_file is not None:
            st.audio(uploaded_file)
            
            # Mostrar informações do arquivo
            file_details = {
                "Nome": uploaded_file.name,
                "Tamanho": f"{uploaded_file.size / 1024:.1f} KB",
                "Tipo": uploaded_file.type
            }
            st.json(file_details)
            
            if st.button("🔄 Transcrever Áudio", type="primary"):
                with st.spinner("Transcrevendo áudio... Isso pode levar alguns segundos."):
                    # Salvar arquivo temporário com extensão correta
                    file_extension = uploaded_file.name.split('.')[-1].lower()
                    temp_path = f"temp_audio_{int(time.time())}.{file_extension}"
                    
                    try:
                        with open(temp_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Importar e usar o serviço STT
                        from services.stt_service import transcribe_audio
                        text = transcribe_audio(temp_path)
                        
                        if text and text != "Não foi possível transcrever o áudio":
                            st.success("✅ Transcrição realizada com sucesso!")
                            st.text_area("📝 Texto transcrito:", value=text, height=150, key="transcribed_text")
                            
                            # Estatísticas
                            word_count = len(text.split())
                            char_count = len(text)
                            st.metric("Palavras", word_count)
                            st.metric("Caracteres", char_count)
                        else:
                            st.error("❌ Não foi possível transcrever o áudio")
                            st.info("💡 Dicas: Verifique se o áudio tem fala clara em português")
                    
                    except Exception as e:
                        st.error(f"❌ Erro na transcrição: {e}")
                        st.info("💡 Tente converter o áudio para WAV antes de enviar")
                    
                    finally:
                        # Limpar arquivo temporário
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
    
    with col2:
        st.subheader("🔊 Teste TTS (Text-to-Speech)")
        
        # Carregar vozes disponíveis
        try:
            from services.tts_service import get_available_voices
            voices = get_available_voices()
            
            if voices:
                # Organizar vozes por gênero e qualidade
                male_voices = []
                female_voices = []
                other_voices = []
                
                for voice_id, voice_info in voices.items():
                    display_name = voice_info['display_name']
                    description = voice_info.get('description', '')
                    gender = voice_info.get('gender', 'unknown')
                    quality = voice_info.get('quality', 'medium')
                    sample_rate = voice_info['sample_rate']
                    
                    voice_entry = {
                        'id': voice_id,
                        'display': f"{display_name}",
                        'full_display': f"{display_name} ({quality.title()}, {sample_rate}Hz)",
                        'info': voice_info
                    }
                    
                    if gender == 'male':
                        male_voices.append(voice_entry)
                    elif gender == 'female':
                        female_voices.append(voice_entry)
                    else:
                        other_voices.append(voice_entry)
                
                # Mostrar estatísticas
                total_voices = len(voices)
                male_count = len(male_voices)
                female_count = len(female_voices)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total de Vozes", total_voices)
                with col2:
                    st.metric("♂️ Masculinas", male_count)
                with col3:
                    st.metric("♀️ Femininas", female_count)
                
                # Dropdown para seleção de voz
                voice_options = {}
                
                # Adicionar vozes organizadas
                if male_voices:
                    for voice in sorted(male_voices, key=lambda x: x['display']):
                        voice_options[voice['full_display']] = voice['id']
                
                if female_voices:
                    for voice in sorted(female_voices, key=lambda x: x['display']):
                        voice_options[voice['full_display']] = voice['id']
                
                if other_voices:
                    for voice in sorted(other_voices, key=lambda x: x['display']):
                        voice_options[voice['full_display']] = voice['id']
                
                selected_voice_display = st.selectbox(
                    "🎭 Escolha a voz:",
                    options=list(voice_options.keys()),
                    key="voice_selector",
                    help="Selecione a voz que será usada para gerar o áudio"
                )
                
                selected_voice = voice_options[selected_voice_display]
                
                # Mostrar informações detalhadas da voz selecionada
                voice_info = voices[selected_voice]
                
                with st.expander("ℹ️ Informações da Voz Selecionada", expanded=False):
                    info_col1, info_col2 = st.columns(2)
                    
                    with info_col1:
                        st.write(f"**Nome:** {voice_info['display_name']}")
                        st.write(f"**Gênero:** {voice_info.get('gender', 'N/A').title()}")
                        st.write(f"**Qualidade:** {voice_info.get('quality', 'N/A').title()}")
                    
                    with info_col2:
                        st.write(f"**Taxa de Amostragem:** {voice_info['sample_rate']} Hz")
                        st.write(f"**Idioma:** {voice_info.get('language', 'pt-BR')}")
                        st.write(f"**ID:** {selected_voice}")
                    
                    if voice_info.get('description'):
                        st.write(f"**Descrição:** {voice_info['description']}")
                
                # Botão para baixar mais vozes
                if total_voices < 5:  # Se tem menos de 5 vozes
                    st.info("💡 Você pode baixar mais vozes em português brasileiro!")
                    if st.button("📥 Baixar Mais Vozes", help="Executa o script para baixar vozes adicionais"):
                        st.info("🚀 Execute o arquivo 'download_voices.bat' para baixar mais vozes")
                        st.code("download_voices.bat", language="batch")
                
            else:
                st.warning("⚠️ Nenhuma voz em português encontrada")
                
                # Instruções para instalar vozes
                st.markdown("""
                ### 📥 Como Instalar Vozes
                
                **Opção 1: Download Automático**
                ```bash
                download_voices.bat
                ```
                
                **Opção 2: Download Manual**
                ```bash
                python download_piper_voices.py
                ```
                
                **Opção 3: Verificar Pasta**
                - Verifique se existem modelos em `models/piper/`
                - Os arquivos devem ter extensão `.onnx` e `.onnx.json`
                """)
                
                selected_voice = None
                
        except Exception as e:
            st.error(f"❌ Erro ao carregar vozes: {e}")
            st.info("💡 Tente executar 'download_voices.bat' para instalar vozes")
            selected_voice = None
        
        # Área de texto para entrada
        text_input = st.text_area(
            "📝 Digite o texto para converter em áudio:", 
            height=120, 
            placeholder="Exemplo: Olá! Este é um teste de geração de voz em português brasileiro. O sistema está funcionando perfeitamente.",
            key="tts_input"
        )
        
        # Contador de caracteres
        if text_input:
            char_count = len(text_input)
            st.caption(f"📊 {char_count} caracteres")
        
        if st.button("🎵 Gerar Áudio", type="primary", disabled=not text_input) and text_input:
            with st.spinner("Gerando áudio... Aguarde..."):
                try:
                    from services.tts_service import generate_audio
                    
                    output_path = f"temp_generated_{int(time.time())}.wav"
                    
                    # Gerar áudio com voz selecionada
                    success = generate_audio(text_input, output_path, selected_voice)
                    
                    if success and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                        st.success("✅ Áudio gerado com sucesso!")
                        
                        # Reproduzir áudio
                        with open(output_path, "rb") as audio_file:
                            audio_bytes = audio_file.read()
                            st.audio(audio_bytes)
                        
                        # Informações do arquivo gerado
                        file_size = os.path.getsize(output_path)
                        st.info(f"📊 Arquivo: {file_size / 1024:.1f} KB | Formato: WAV")
                        
                        # Botão para download
                        with open(output_path, "rb") as file:
                            st.download_button(
                                label="📥 Download do Áudio",
                                data=file.read(),
                                file_name=f"audio_gerado_{int(time.time())}.wav",
                                mime="audio/wav",
                                key="download_audio"
                            )
                        
                        # Limpar arquivo temporário após um tempo
                        if os.path.exists(output_path):
                            os.remove(output_path)
                    else:
                        st.error("❌ Erro ao gerar áudio")
                        st.info("💡 Verifique se o Piper TTS está instalado corretamente")
                
                except Exception as e:
                    st.error(f"❌ Erro na geração: {e}")
                    st.info("💡 Tente um texto mais curto ou verifique a instalação do Piper")
        
        # Seção de ajuda
        with st.expander("ℹ️ Ajuda e Dicas"):
            st.markdown("""
            **Para STT (Speech-to-Text):**
            - Use áudios com fala clara em português
            - Formatos recomendados: WAV (16kHz, mono)
            - Evite ruídos de fundo
            
            **Para TTS (Text-to-Speech):**
            - Textos mais curtos geram áudio mais rápido
            - Use pontuação para melhor entonação
            - Experimente diferentes vozes disponíveis
            
            **Solução de Problemas:**
            - Se STT falhar: converta áudio para WAV
            - Se TTS falhar: verifique instalação do Piper
            - Para melhor qualidade: use textos bem formatados
            """)

def show_data_query():
    st.header("📊 Consulta de Dados")
    
    # Carregar dados
    if os.path.exists('data/relatorio_vendas.csv'):
        df = pd.read_csv('data/relatorio_vendas.csv')
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📋 Dados Disponíveis")
            st.dataframe(df, use_container_width=True)
        
        with col2:
            st.subheader("📈 Estatísticas Rápidas")
            st.metric("Total de Vendas", f"R$ {df['ValorVenda'].sum():,.2f}")
            st.metric("Número de Vendas", len(df))
            st.metric("Ticket Médio", f"R$ {df['ValorVenda'].mean():,.2f}")
            
            # Top vendedor
            top_seller = df.groupby('Vendedor')['ValorVenda'].sum().idxmax()
            top_value = df.groupby('Vendedor')['ValorVenda'].sum().max()
            st.metric("Top Vendedor", top_seller, f"R$ {top_value:,.2f}")
        
        st.markdown("---")
        
        # Consulta em linguagem natural
        st.subheader("🤖 Consulta com IA")
        
        query = st.text_input("Faça uma pergunta sobre os dados:", 
                            placeholder="Ex: Qual o total de vendas? Quem vendeu mais?")
        
        if st.button("🔍 Consultar") and query:
            with st.spinner("Processando consulta..."):
                try:
                    from services.database_service import query_sales_report
                    response = query_sales_report(query)
                    st.success("✅ Resposta:")
                    st.write(response)
                except Exception as e:
                    st.error(f"❌ Erro na consulta: {e}")
        
        # Gráficos
        st.markdown("---")
        st.subheader("📊 Visualizações")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Vendas por vendedor
            vendas_vendedor = df.groupby('Vendedor')['ValorVenda'].sum().reset_index()
            fig = px.bar(vendas_vendedor, x='Vendedor', y='ValorVenda', 
                        title='Vendas por Vendedor')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Vendas por produto
            vendas_produto = df.groupby('Produto')['ValorVenda'].sum().reset_index()
            fig = px.pie(vendas_produto, values='ValorVenda', names='Produto',
                        title='Distribuição por Produto')
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.warning("📁 Arquivo de dados não encontrado: data/relatorio_vendas.csv")
        
        if st.button("📝 Criar Dados de Exemplo"):
            # Criar diretório se não existir
            os.makedirs('data', exist_ok=True)
            
            # Dados de exemplo
            sample_data = {
                'Vendedor': ['João Silva', 'Maria Oliveira', 'João Silva', 'Ana Santos', 'Maria Oliveira'],
                'ValorVenda': [1500.00, 2200.50, 800.00, 3000.00, 1200.75],
                'Data': ['2023-01-15', '2023-02-10', '2023-03-05', '2023-04-20', '2023-05-12'],
                'Produto': ['Notebook', 'Monitor', 'Mouse', 'Laptop', 'Teclado']
            }
            
            df = pd.DataFrame(sample_data)
            df.to_csv('data/relatorio_vendas.csv', index=False)
            
            st.success("✅ Dados de exemplo criados!")
            st.rerun()

def show_logs():
    st.header("📋 Visualização de Logs")
    
    # Seletor de arquivo de log
    log_files = []
    if os.path.exists('logs'):
        log_files = [f for f in os.listdir('logs') if f.endswith('.log')]
    
    if log_files:
        selected_log = st.selectbox("Selecione o arquivo de log:", log_files)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            auto_refresh = st.checkbox("🔄 Atualização automática", value=False)
        with col2:
            lines_to_show = st.number_input("Linhas para exibir:", min_value=10, max_value=1000, value=100)
        with col3:
            if st.button("🔄 Atualizar"):
                st.rerun()
        
        # Filtros
        log_level_filter = st.multiselect(
            "Filtrar por nível:",
            ["DEBUG", "INFO", "WARNING", "ERROR"],
            default=["INFO", "WARNING", "ERROR"]
        )
        
        # Ler e exibir logs
        log_path = f"logs/{selected_log}"
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Filtrar linhas
            filtered_lines = []
            for line in lines:
                if any(level in line for level in log_level_filter):
                    filtered_lines.append(line)
            
            # Mostrar últimas N linhas
            recent_lines = filtered_lines[-lines_to_show:] if len(filtered_lines) > lines_to_show else filtered_lines
            
            # Exibir logs com cores
            st.subheader(f"📄 {selected_log} (últimas {len(recent_lines)} linhas)")
            
            log_container = st.container()
            with log_container:
                for line in recent_lines:
                    line = line.strip()
                    if 'ERROR' in line:
                        st.error(line)
                    elif 'WARNING' in line:
                        st.warning(line)
                    elif 'INFO' in line:
                        st.info(line)
                    else:
                        st.text(line)
            
            # Auto-refresh
            if auto_refresh:
                time.sleep(2)
                st.rerun()
        
        else:
            st.error(f"❌ Arquivo de log não encontrado: {log_path}")
    
    else:
        st.info("📁 Nenhum arquivo de log encontrado na pasta 'logs'")

def show_evolution_config():
    st.header("🔗 Configuração Evolution API")
    
    # Configuração simplificada
    st.subheader("⚙️ Configuração Rápida")
    
    config = load_env_config()
    
    col1, col2 = st.columns(2)
    
    with col1:
        evolution_url = st.text_input(
            "🌐 URL da Evolution API",
            value=config.get('EVOLUTION_API_URL', 'http://localhost:8080'),
            help="URL onde sua Evolution API está rodando"
        )
        
        evolution_key = st.text_input(
            "🔑 API Key",
            value=config.get('EVOLUTION_API_KEY', ''),
            type="password",
            help="Chave de API configurada na Evolution API"
        )
        
        instance_name = st.text_input(
            "📱 Nome da Instância",
            value=config.get('INSTANCE_NAME', ''),
            help="Nome da instância WhatsApp que será criada"
        )
    
    with col2:
        st.markdown("### 📊 Status da Conexão")
        
        if st.button("🔍 Testar Conexão"):
            if evolution_url and evolution_key:
                try:
                    headers = {"apikey": evolution_key}
                    response = requests.get(f"{evolution_url}/", headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        st.success("✅ Conexão estabelecida com sucesso!")
                        
                        # Tentar listar instâncias
                        try:
                            instances_response = requests.get(
                                f"{evolution_url}/instance/fetchInstances",
                                headers=headers,
                                timeout=10
                            )
                            if instances_response.status_code == 200:
                                instances = instances_response.json()
                                st.info(f"📱 Instâncias encontradas: {len(instances)}")
                        except:
                            pass
                    else:
                        st.error(f"❌ Erro na conexão: HTTP {response.status_code}")
                
                except requests.exceptions.Timeout:
                    st.error("⏱️ Timeout na conexão")
                except requests.exceptions.ConnectionError:
                    st.error("🔌 Erro de conexão - Verifique se a Evolution API está rodando")
                except Exception as e:
                    st.error(f"❌ Erro: {e}")
            else:
                st.warning("⚠️ Preencha URL e API Key para testar")
    
    # Salvar configurações
    if st.button("💾 Salvar Configurações Evolution API", type="primary"):
        config['EVOLUTION_API_URL'] = evolution_url
        config['EVOLUTION_API_KEY'] = evolution_key
        config['INSTANCE_NAME'] = instance_name
        save_env_config(config)
        st.success("✅ Configurações salvas!")
    
    st.markdown("---")
    
    # Botão para abrir manual
    st.subheader("📖 Manual de Configuração")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("📚 Abrir Manual Completo", type="secondary", use_container_width=True):
            # Abrir o manual HTML
            manual_path = os.path.abspath("Manual.html")
            if os.path.exists(manual_path):
                webbrowser.open(f"file://{manual_path}")
                st.success("📖 Manual aberto no navegador!")
            else:
                st.error("❌ Arquivo Manual.html não encontrado")
    
    # Comandos rápidos
    st.subheader("⚡ Comandos Rápidos")
    
    if evolution_url and evolution_key and instance_name:
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🆕 Criar Instância"):
                try:
                    headers = {
                        "Content-Type": "application/json",
                        "apikey": evolution_key
                    }
                    
                    data = {
                        "instanceName": instance_name,
                        "token": instance_name,
                        "qrcode": True,
                        "webhook": "http://localhost:8000/webhook"
                    }
                    
                    response = requests.post(
                        f"{evolution_url}/instance/create",
                        headers=headers,
                        json=data,
                        timeout=30
                    )
                    
                    if response.status_code == 201:
                        st.success("✅ Instância criada com sucesso!")
                        st.json(response.json())
                    else:
                        st.error(f"❌ Erro ao criar instância: {response.text}")
                
                except Exception as e:
                    st.error(f"❌ Erro: {e}")
        
        with col2:
            if st.button("📱 Obter QR Code"):
                try:
                    headers = {"apikey": evolution_key}
                    
                    response = requests.get(
                        f"{evolution_url}/instance/connect/{instance_name}",
                        headers=headers,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if 'base64' in result:
                            st.success("✅ QR Code obtido!")
                            st.image(f"data:image/png;base64,{result['base64']}")
                            st.info("📱 Escaneie este QR Code no WhatsApp")
                        else:
                            st.info("ℹ️ Instância já conectada ou QR Code não disponível")
                    else:
                        st.error(f"❌ Erro ao obter QR Code: {response.text}")
                
                except Exception as e:
                    st.error(f"❌ Erro: {e}")
    
    else:
        st.info("ℹ️ Preencha todas as configurações acima para usar os comandos rápidos")

if __name__ == "__main__":
    main()