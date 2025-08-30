import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(
    page_title="Teste Streamlit",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("🧪 Teste do Streamlit")
    
    # Sidebar de teste
    st.sidebar.title("🎛️ Menu de Teste")
    
    opcao = st.sidebar.selectbox(
        "Escolha uma opção:",
        ["Teste 1", "Teste 2", "Teste 3"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.success("✅ Sidebar funcionando!")
    
    # Conteúdo principal
    if opcao == "Teste 1":
        st.header("📊 Teste 1 - Gráficos")
        
        # Dados de exemplo
        df = pd.DataFrame({
            'x': [1, 2, 3, 4, 5],
            'y': [2, 4, 1, 5, 3]
        })
        
        fig = px.line(df, x='x', y='y', title='Gráfico de Teste')
        st.plotly_chart(fig, use_container_width=True)
        
    elif opcao == "Teste 2":
        st.header("📝 Teste 2 - Formulário")
        
        nome = st.text_input("Nome:")
        idade = st.number_input("Idade:", min_value=0, max_value=120)
        
        if st.button("Enviar"):
            st.success(f"Olá {nome}, você tem {idade} anos!")
            
    else:
        st.header("🎯 Teste 3 - Métricas")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Métrica 1", "100", "10")
        with col2:
            st.metric("Métrica 2", "200", "-5")
        with col3:
            st.metric("Métrica 3", "300", "15")

if __name__ == "__main__":
    main()