# 🤖 Agent BD Vosk Evolution v2.1

Sistema completo de assistente virtual com **Speech-to-Text**, **Text-to-Speech** e integração **WhatsApp** via Evolution API.

## 🎯 Características Principais

- 🎤 **STT (Speech-to-Text)**: Vosk offline em português
- 🔊 **TTS (Text-to-Speech)**: Múltiplas vozes Piper em português brasileiro
- 🤖 **LLM**: Suporte a Gemini e OpenRouter
- 📱 **WhatsApp**: Integração via Evolution API
- 🎨 **Interface Web**: Streamlit com dashboard completo
- 📊 **Análise de Dados**: Pandas para consultas em CSV/Excel

## 🚀 Início Rápido

### 1. Menu Principal
```bash
menu_principal.bat
```

### 2. Inicialização Completa
```bash
Iniciar_BD_Agent_Vosk.bat
```

### 3. Apenas Interface Web
```bash
start_interface.bat
```

## 🎭 Vozes TTS Disponíveis

### Vozes em Português Brasileiro:

| Voz | Gênero | Qualidade | Descrição |
|-----|--------|-----------|-----------|
| **pt_BR-faber-medium** | ♂️ Masculina | Média | Voz padrão masculina |
| **pt_BR-luana-medium** | ♀️ Feminina | Média | Voz feminina natural |
| **pt_BR-luana-low** | ♀️ Feminina | Baixa | Voz feminina rápida |
| **pt_BR-yemoja-medium** | ♀️ Feminina | Média | Voz feminina alternativa |
| **pt_BR-yemoja-low** | ♀️ Feminina | Baixa | Voz feminina rápida |

### Download de Vozes:
```bash
# Automático
download_voices.bat

# Manual
python download_piper_voices.py
```

## 📁 Estrutura do Projeto

```
Agent_BD_Vosk_Evolution/
├── 🎯 EXECUTÁVEIS PRINCIPAIS
│   ├── menu_principal.bat          # Menu principal
│   ├── Iniciar_BD_Agent_Vosk.bat  # Inicialização completa
│   └── download_voices.bat         # Download de vozes
│
├── 🎨 INTERFACE E API
│   ├── streamlit_app.py           # Interface Streamlit
│   ├── main.py                    # API FastAPI
│   └── Manual.html                # Manual Evolution API
│
├── 🔧 SERVIÇOS
│   ├── services/
│   │   ├── stt_service.py         # Speech-to-Text (Vosk)
│   │   ├── tts_service.py         # Text-to-Speech (Piper)
│   │   ├── llm_service.py         # LLM (Gemini/OpenRouter)
│   │   ├── whatsapp_service.py    # WhatsApp (Evolution API)
│   │   └── database_service.py    # Banco de dados e CSV
│
├── 🤖 MODELOS IA
│   ├── models/
│   │   ├── vosk/                  # Modelos Vosk STT
│   │   └── piper/                 # Modelos Piper TTS
│
├── 🧪 TESTES
│   ├── test_audio_services.py     # Teste STT/TTS
│   ├── test_all_voices.py         # Teste todas as vozes
│   └── teste_completo.bat         # Teste completo
│
└── 📊 DADOS
    ├── data/                      # Arquivos CSV/Excel
    ├── logs/                      # Logs da aplicação
    ├── received_audios/           # Áudios recebidos
    └── generated_audios/          # Áudios gerados
```

## ⚙️ Configuração

### 1. Arquivo .env
```env
# Evolution API
EVOLUTION_API_URL=http://localhost:8080
EVOLUTION_API_KEY=sua_api_key
INSTANCE_NAME=sua_instancia

# LLM Providers
GEMINI_API_KEY=sua_chave_gemini
OPENROUTER_API_KEY=sua_chave_openrouter
LLM_PROVIDER=gemini

# Configurações
LOG_LEVEL=INFO
MAX_AUDIO_SIZE_MB=10
```

### 2. Dependências
```bash
# Instalar automaticamente
pip install -r requirements.txt

# Principais bibliotecas
fastapi streamlit vosk piper-tts pandas plotly
google-generativeai openai pydub requests
```

## 🎤 Funcionalidades STT/TTS

### Speech-to-Text (Vosk)
- ✅ **Formatos suportados**: WAV, MP3, OGG, M4A, FLAC
- ✅ **Conversão automática** para formato compatível
- ✅ **Modelo offline** em português
- ✅ **Processamento rápido**

### Text-to-Speech (Piper)
- ✅ **5 vozes em português brasileiro**
- ✅ **Seleção por gênero e qualidade**
- ✅ **Download automático de vozes**
- ✅ **Síntese neural de alta qualidade**

## 🌐 URLs da Aplicação

| Serviço | URL | Descrição |
|---------|-----|-----------|
| **Interface Principal** | http://localhost:8501 | Dashboard Streamlit |
| **API FastAPI** | http://localhost:8000 | API REST |
| **Documentação** | http://localhost:8000/docs | Swagger UI |
| **Evolution API** | http://localhost:8080 | WhatsApp API |

## 🧪 Testes e Diagnósticos

### Teste Completo
```bash
# Via menu
menu_principal.bat → Opção 7

# Direto
teste_completo.bat
```

### Teste Apenas Áudio
```bash
python test_audio_services.py
```

### Teste Todas as Vozes
```bash
python test_all_voices.py
```

## 📱 Integração WhatsApp

### 1. Configurar Evolution API
- Siga o **Manual.html** incluído
- Configure webhook para `http://seu-servidor:8000/webhook`

### 2. Fluxo de Funcionamento
1. **Recebe áudio** via WhatsApp
2. **Transcreve** com Vosk STT
3. **Processa** com LLM + consulta dados
4. **Gera resposta** em áudio com Piper TTS
5. **Envia** de volta via WhatsApp

## 🎛️ Interface Streamlit

### Abas Disponíveis:
- 🏠 **Dashboard**: Métricas e status em tempo real
- ⚙️ **Configurações**: LLM, Evolution API, áudio
- 🎤 **Teste de Áudio**: STT/TTS interativo com seleção de vozes
- 📊 **Consulta de Dados**: Análise de CSV com IA
- 📋 **Logs**: Visualização em tempo real
- 🔗 **Evolution API**: Configuração simplificada + manual

## 🔧 Solução de Problemas

### STT não funciona
```bash
# Verificar modelo Vosk
ls models/vosk/vosk-model-small-pt-0.3/

# Testar conversão de áudio
python -c "from pydub import AudioSegment; print('Pydub OK')"
```

### TTS sem vozes
```bash
# Baixar vozes
download_voices.bat

# Verificar instalação
python -c "from services.tts_service import get_available_voices; print(len(get_available_voices()))"
```

### Interface não abre
```bash
# Verificar porta
netstat -an | findstr 8501

# Reiniciar Streamlit
streamlit run streamlit_app.py --server.port 8501
```

## 📊 Status do Projeto

### ✅ Implementado (100%)
- [x] STT com Vosk (conversão automática)
- [x] TTS com múltiplas vozes Piper
- [x] Interface Streamlit completa
- [x] API FastAPI funcional
- [x] Integração Evolution API
- [x] Sistema de LLM (Gemini/OpenRouter)
- [x] Análise de dados com Pandas
- [x] Testes automatizados
- [x] Download automático de vozes
- [x] Manual completo Evolution API

### 🎯 Funcionalidades Principais
- **5 vozes TTS** em português brasileiro
- **Conversão automática** de formatos de áudio
- **Interface visual** para seleção de vozes
- **Download automático** de modelos
- **Testes integrados** de todos os componentes
- **Menu principal** para facilitar uso

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

- 📧 **Issues**: Abra uma issue no GitHub
- 📚 **Documentação**: Consulte o `Manual.html`
- 🎭 **Vozes**: Execute `download_voices.bat`
- 🧪 **Testes**: Use `menu_principal.bat`

---

**Agent BD Vosk Evolution v2.1** - Sistema completo de assistente virtual com múltiplas vozes em português brasileiro! 🇧🇷