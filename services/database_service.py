# services/database_service.py
import pandas as pd

def get_data_from_report(file_path: str = "data/relatorio_vendas.csv") -> pd.DataFrame:
    """
    Lê um arquivo CSV e retorna um DataFrame do Pandas.
    """
    try:
        df = pd.read_csv(file_path)
        return df
    except FileNotFoundError:
        print(f"Arquivo não encontrado em: {file_path}")
        return pd.DataFrame()

def query_sales_report(query: str) -> str:
    """
    Executa uma consulta em linguagem natural sobre o relatório de vendas usando LLM.
    """
    df = get_data_from_report()
    if df.empty:
        return "Não consegui ler o relatório de vendas."

    try:
        # Importar o serviço LLM
        from services.llm_service import llm_service
        
        # Preparar contexto dos dados
        context = f"""
        Dados disponíveis:
        - Colunas: {list(df.columns)}
        - Total de registros: {len(df)}
        - Resumo dos dados:
        {df.describe().to_string()}
        
        Primeiras linhas:
        {df.head().to_string()}
        """
        
        # Processar consulta com LLM
        response = llm_service.process_query(query, context)
        return response

    except Exception as e:
        # Fallback para lógica simples
        if "total de vendas" in query.lower():
            total = df['ValorVenda'].sum()
            return f"O total de vendas é R$ {total:,.2f}"
        elif "vendedor que mais vendeu" in query.lower():
            top_seller = df.groupby('Vendedor')['ValorVenda'].sum().idxmax()
            top_value = df.groupby('Vendedor')['ValorVenda'].sum().max()
            return f"O vendedor que mais vendeu foi {top_seller} com R$ {top_value:,.2f}"
        else:
            return f"Erro ao processar consulta: {e}"


# Exemplo de uso:
# print(query_sales_report("qual o total de vendas?"))
# print(query_sales_report("qual o vendedor que mais vendeu?"))
