# services/llm_service.py
import os
import logging
from typing import Optional
import google.generativeai as genai
import openai
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "gemini").lower()
        self._setup_providers()
    
    def _setup_providers(self):
        """Configura os provedores de LLM"""
        try:
            if self.provider == "gemini":
                api_key = os.getenv("GEMINI_API_KEY")
                if api_key:
                    genai.configure(api_key=api_key)
                    self.gemini_model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
                    logger.info("Gemini configurado com sucesso")
                else:
                    logger.warning("GEMINI_API_KEY não encontrada")
            
            elif self.provider == "openrouter":
                api_key = os.getenv("OPENROUTER_API_KEY")
                if api_key:
                    openai.api_key = api_key
                    openai.api_base = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
                    logger.info("OpenRouter configurado com sucesso")
                else:
                    logger.warning("OPENROUTER_API_KEY não encontrada")
                    
        except Exception as e:
            logger.error(f"Erro ao configurar LLM: {e}")
    
    def process_query(self, query: str, context: str = "") -> str:
        """
        Processa uma consulta usando o LLM configurado
        """
        try:
            prompt = self._build_prompt(query, context)
            
            if self.provider == "gemini":
                return self._query_gemini(prompt)
            elif self.provider == "openrouter":
                return self._query_openrouter(prompt)
            else:
                return self._fallback_response(query)
                
        except Exception as e:
            logger.error(f"Erro ao processar consulta: {e}")
            return f"Desculpe, ocorreu um erro ao processar sua consulta: {str(e)}"
    
    def _build_prompt(self, query: str, context: str) -> str:
        """Constrói o prompt para o LLM"""
        base_prompt = """
Você é um assistente especializado em análise de dados de vendas.
Você tem acesso a um DataFrame do pandas com dados de vendas.

Contexto dos dados:
{context}

Pergunta do usuário: {query}

Instruções:
1. Analise a pergunta do usuário
2. Se for sobre dados de vendas, forneça uma resposta clara e objetiva
3. Se precisar de cálculos, explique o resultado
4. Seja conciso e direto
5. Responda em português brasileiro

Resposta:
"""
        return base_prompt.format(context=context, query=query)
    
    def _query_gemini(self, prompt: str) -> str:
        """Consulta o Gemini"""
        try:
            response = self.gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Erro no Gemini: {e}")
            return self._fallback_response("")
    
    def _query_openrouter(self, prompt: str) -> str:
        """Consulta o OpenRouter"""
        try:
            response = openai.ChatCompletion.create(
                model=os.getenv("OPENROUTER_MODEL", "microsoft/wizardlm-2-8x22b"),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Erro no OpenRouter: {e}")
            return self._fallback_response("")
    
    def _fallback_response(self, query: str) -> str:
        """Resposta de fallback quando LLM não está disponível"""
        fallback_responses = {
            "total": "Para consultar o total de vendas, verifique a coluna 'ValorVenda' no relatório.",
            "vendedor": "Para encontrar o melhor vendedor, analise os valores por vendedor no relatório.",
            "produto": "Para informações sobre produtos, consulte a coluna 'Produto' no relatório."
        }
        
        query_lower = query.lower()
        for key, response in fallback_responses.items():
            if key in query_lower:
                return response
        
        return "Desculpe, não consegui processar sua consulta no momento. Verifique se o LLM está configurado corretamente."

# Instância global do serviço
llm_service = LLMService()