import streamlit as st
import pandas as pd
import io
from datetime import datetime

def main():
    st.set_page_config(
        page_title="📊 Organizador de Notas Fiscais",
        page_icon="📊",
        layout="wide"
    )
    
    # Título principal
    st.title("📊 Organizador de Notas Fiscais")
    st.markdown("### Unifique valores de notas fiscais duplicadas de forma simples")
    
    # Sidebar com informações
    with st.sidebar:
        st.header("ℹ️ Como usar")
        st.markdown("""
        1. **Faça upload** do arquivo Excel (.xls ou .xlsx)
        2. **Os dados serão processados automaticamente**
        3. **Baixe** o arquivo unificado
        """)
        
        st.markdown("---")
        st.markdown("**Formato padrão esperado:**")
        st.markdown("- **Numero**: Números das notas fiscais")
        st.markdown("- **Valor**: Valores das notas")
        st.markdown("- Outras colunas opcionais")
    
    # Upload do arquivo
    uploaded_file = st.file_uploader(
        "📁 Selecione seu arquivo Excel",
        type=['xls', 'xlsx'],
        help="Faça upload do arquivo Excel com os dados das notas fiscais"
    )
    
    if uploaded_file is not None:
        try:
            # Carregando o arquivo
            with st.spinner("📖 Carregando arquivo..."):
                if uploaded_file.name.endswith('.xls'):
                    df = pd.read_excel(uploaded_file, engine='xlrd')
                else:
                    df = pd.read_excel(uploaded_file)
            
            st.success(f"✅ Arquivo carregado com sucesso! {len(df)} registros encontrados.")
            
            # Exibir informações básicas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📋 Total de Registros", len(df))
            with col2:
                st.metric("📊 Colunas", len(df.columns))
            with col3:
                st.metric("📈 Linhas com Dados", df.dropna().shape[0])
            
            # Mostrar as colunas disponíveis
            st.subheader("🔍 Colunas Identificadas")
            col_info = st.columns(len(df.columns))
            
            nota_col = None
            valor_col = None
            
            # Detectar automaticamente as colunas do padrão esperado
            for i, col in enumerate(df.columns):
                col_lower = str(col).lower()
                col_type = "📄"
                
                # Priorizar detecção exata do padrão conhecido
                if col.lower() == 'numero':
                    nota_col = col
                    col_type = "🏷️ Nota Fiscal"
                elif col.lower() == 'valor':
                    valor_col = col
                    col_type = "� Valor"
                elif 'nota' in col_lower or 'nf' in col_lower or 'numero' in col_lower:
                    if nota_col is None:  # Só atribui se ainda não encontrou
                        nota_col = col
                        col_type = "🏷️ Nota Fiscal"
                elif 'valor' in col_lower or 'total' in col_lower or 'preco' in col_lower:
                    if valor_col is None:  # Só atribui se ainda não encontrou
                        valor_col = col
                        col_type = "💰 Valor"
                
                with col_info[i]:
                    st.info(f"**{col}**\n{col_type}")
            
            # Se detectou automaticamente, mostrar as colunas selecionadas
            if nota_col and valor_col:
                st.success(f"✅ Colunas detectadas: **{nota_col}** (notas) e **{valor_col}** (valores)")
                
                # Opção de configuração manual (colapsada por padrão)
                with st.expander("⚙️ Configurar colunas manualmente (opcional)"):
                    col_select1, col_select2 = st.columns(2)
                    
                    with col_select1:
                        nota_col = st.selectbox(
                            "🏷️ Coluna das Notas Fiscais:",
                            df.columns,
                            index=list(df.columns).index(nota_col)
                        )
                    
                    with col_select2:
                        valor_col = st.selectbox(
                            "💰 Coluna dos Valores:",
                            df.columns,
                            index=list(df.columns).index(valor_col)
                        )
            else:
                # Seleção manual obrigatória se não detectou
                st.warning("⚠️ Não foi possível detectar as colunas automaticamente")
                st.subheader("⚙️ Configuração Manual das Colunas")
                col_select1, col_select2 = st.columns(2)
                
                with col_select1:
                    nota_col = st.selectbox(
                        "🏷️ Coluna das Notas Fiscais:",
                        df.columns,
                        index=0
                    )
                
                with col_select2:
                    valor_col = st.selectbox(
                        "💰 Coluna dos Valores:",
                        df.columns,
                        index=1 if len(df.columns) > 1 else 0
                    )
            
            # Visualizar amostra dos dados
            st.subheader("👀 Prévia dos Dados")
            st.dataframe(df.head(10), use_container_width=True)
            
            # Análise de duplicatas
            st.subheader("🔍 Análise de Duplicatas")
            
            duplicatas = df[nota_col].value_counts()
            notas_duplicadas = duplicatas[duplicatas > 1]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🏷️ Notas Únicas", len(duplicatas))
            with col2:
                st.metric("🔄 Notas Duplicadas", len(notas_duplicadas))
            with col3:
                st.metric("📊 Registros Duplicados", len(df) - len(duplicatas))
            
            if len(notas_duplicadas) > 0:
                st.warning(f"⚠️ Encontradas {len(notas_duplicadas)} notas fiscais com valores duplicados")
                
                # Mostrar algumas duplicatas
                with st.expander("👁️ Ver notas fiscais duplicadas"):
                    duplicatas_df = pd.DataFrame({
                        'Nota Fiscal': notas_duplicadas.index,
                        'Quantidade': notas_duplicadas.values
                    })
                    st.dataframe(duplicatas_df.head(20), use_container_width=True)
            
            # Botão para processar
            if st.button("🔄 Unificar Notas Fiscais", type="primary", use_container_width=True):
                with st.spinner("🔄 Processando dados..."):
                    # Unificar valores por nota fiscal
                    df_unificado = df.groupby(nota_col).agg({
                        valor_col: 'sum'
                    }).reset_index()
                    
                    # Adicionar outras colunas (primeira ocorrência)
                    for col in df.columns:
                        if col not in [nota_col, valor_col]:
                            primeira_ocorrencia = df.groupby(nota_col)[col].first().reset_index()
                            df_unificado = df_unificado.merge(primeira_ocorrencia, on=nota_col)
                    
                    # Reordenar colunas para deixar as principais primeiro
                    cols = [nota_col, valor_col] + [col for col in df_unificado.columns if col not in [nota_col, valor_col]]
                    df_unificado = df_unificado[cols]
                
                st.success("✅ Dados unificados com sucesso!")
                
                # Estatísticas do resultado
                st.subheader("📊 Resultado da Unificação")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📋 Registros Originais", len(df))
                with col2:
                    st.metric("🏷️ Notas Únicas", len(df_unificado))
                with col3:
                    st.metric("🗑️ Registros Removidos", len(df) - len(df_unificado))
                
                # Mostrar resultado
                st.subheader("📋 Dados Unificados")
                st.dataframe(df_unificado, use_container_width=True)
                
                # Top 10 maiores valores
                st.subheader("💰 Top 10 Maiores Valores")
                top_10 = df_unificado.nlargest(10, valor_col)
                
                for i, (_, row) in enumerate(top_10.iterrows(), 1):
                    st.write(f"**{i}º** - Nota {row[nota_col]}: R$ {row[valor_col]:,.2f}")
                
                # Preparar download
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df_unificado.to_excel(writer, sheet_name='Notas_Unificadas', index=False)
                
                output.seek(0)
                
                # Botão de download
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"notas_fiscais_unificadas_{timestamp}.xlsx"
                
                st.download_button(
                    label="📥 Baixar Arquivo Unificado",
                    data=output,
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
                
                st.balloons()
                
        except Exception as e:
            st.error(f"❌ Erro ao processar arquivo: {str(e)}")
            st.info("💡 Verifique se o arquivo está no formato correto (Excel .xls ou .xlsx)")
    
    else:
        # Página inicial sem arquivo
        st.info("👆 Faça upload do seu arquivo Excel para começar")
        
        # Exemplo de dados baseado no padrão real
        st.subheader("📋 Formato de Dados Esperado")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("**📂 Dados Originais (com duplicatas):**")
            exemplo_df = pd.DataFrame({
                'Numero': [818789, 818789, 821368, 821370, 821370, 304507, 304507],
                'Valor': [19.0, 5.0, 15.0, 23.0, 12.0, 45.0, 30.0]
            })
            st.dataframe(exemplo_df, use_container_width=True)
        
        with col2:
            st.markdown("**✅ Resultado Unificado:**")
            resultado_df = pd.DataFrame({
                'Numero': [818789, 821368, 821370, 304507],
                'Valor': [24.0, 15.0, 35.0, 75.0]
            })
            st.dataframe(resultado_df, use_container_width=True)
        
        st.markdown("""
        ### 🔄 Como funciona a unificação:
        
        - **Nota 818789**: R$ 19 + R$ 5 = **R$ 24,00**
        - **Nota 821370**: R$ 23 + R$ 12 = **R$ 35,00** 
        - **Nota 304507**: R$ 45 + R$ 30 = **R$ 75,00**
        - **Nota 821368**: Valor único = **R$ 15,00**
        
        > 💡 **A aplicação soma automaticamente os valores de notas fiscais que aparecem mais de uma vez!**
        """)

if __name__ == "__main__":
    main()