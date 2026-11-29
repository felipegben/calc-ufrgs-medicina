import streamlit as st
import pandas as pd

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Calculadora UFRGS 2027",
    layout="centered",
    page_icon="🎓"
)

# --- CABEÇALHO ---
st.title("Calculadora Média Harmônica UFRGS 2027")

st.warning("⚠️ **Atenção:** O cálculo abaixo utiliza os **pesos específicos para o curso de MEDICINA**.")

st.info(
    "ℹ️ **Nota de Atualização (29/11/2026):** Matemática, Física, Química, Biologia e História já usam "
    "o **histograma preliminar do 1º dia do CV2027**. As provas do 2º dia (Língua Portuguesa, Literatura, "
    "Língua Estrangeira e Geografia) ainda usam as médias e desvios do **CV2026**.\n\n"
    "🕕 **Nova atualização amanhã (30/11) às 18h**, com o histograma do 2º dia."
)

st.divider()

# --- DADOS ESTATÍSTICOS OFICIAIS ---
# Estrutura: {Disciplina: {media, desvio, peso, fonte}}
# Ordem igual à do histograma da UFRGS (1º dia, depois 2º dia).
# 1º dia: histograma preliminar CV2027 (29/11/2026)
# 2º dia: histograma final CV2026 (5/12/2025) — atualizar em 30/11/2026, 18h
dados_fixos = {
    "Matemática":       {"media": 5.4928, "desvio": 3.0805, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Física":           {"media": 5.2341, "desvio": 2.6613, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Química":          {"media": 4.5505, "desvio": 2.3946, "peso": 2, "fonte": "CV2027 (prelim.)"},
    "Biologia":         {"media": 6.8106, "desvio": 2.5201, "peso": 3, "fonte": "CV2027 (prelim.)"},
    "História":         {"media": 6.6305, "desvio": 2.4763, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Língua Portuguesa":{"media": 8.9877, "desvio": 2.3580, "peso": 3, "fonte": "CV2026"},
    "Literatura":       {"media": 8.1423, "desvio": 3.2892, "peso": 1, "fonte": "CV2026"},
    "Geografia":        {"media": 6.1019, "desvio": 2.4887, "peso": 1, "fonte": "CV2026"},
}

# --- INTERFACE DE ENTRADA ---
st.subheader("Informe seu número de acertos")
st.caption("Insira quantos acertos você teve em cada prova (de 0 a 15).")

opcao_lingua = st.radio("Qual sua Língua Estrangeira?", ("Inglês", "Espanhol"))

# Língua estrangeira (2º dia) — ainda com dados do CV2026
dados_prova = dados_fixos.copy()
if opcao_lingua == "Inglês":
    dados_prova["Inglês"] = {"media": 5.0184, "desvio": 2.7347, "peso": 2, "fonte": "CV2026"}
else:
    dados_prova["Espanhol"] = {"media": 5.7125, "desvio": 2.2755, "peso": 2, "fonte": "CV2026"}

# Ordem de exibição conforme o histograma: 1º dia, depois 2º dia
ordem_exibicao = [
    "Matemática", "Física", "Química", "Biologia", "História",
    "Língua Portuguesa", "Literatura", opcao_lingua, "Geografia",
]

acertos = {}
col1, col2 = st.columns(2)
col1.markdown("**1º dia**")
col2.markdown("**2º dia**")

# 1º dia (5 provas) na coluna da esquerda, 2º dia (4 provas) na da direita
for i, disciplina in enumerate(ordem_exibicao):
    with col1 if i < 5 else col2:
        acertos[disciplina] = st.number_input(
            label=disciplina,
            min_value=0, 
            max_value=15, 
            value=15,
            step=1
        )

# --- CÁLCULO ---
if st.button("Calcular Média Final", type="primary"):
    soma_pesos = 0
    soma_peso_sobre_ep = 0
    detalhes_calculo = []
    
    for disciplina in ordem_exibicao:
        n_acertos = acertos[disciplina]
        dados = dados_prova[disciplina]
        
        # 1. Cálculo do Escore Padronizado (EP)
        # Fórmula: 500 + 100 * ((Acertos - Média) / Desvio)
        # Se desvio for zero (improvável no vestibular), evita divisão por zero
        if dados['desvio'] == 0:
            ep = 500
        else:
            ep = 500 + 100 * ((n_acertos - dados['media']) / dados['desvio'])
        
        # O Escore Padronizado nunca é negativo nas regras da UFRGS, mas matematicamente pode ocorrer
        # se o aluno for muito mal. O cálculo segue a fórmula matemática pura.
        
        # 2. Termo da Média Harmônica: Peso / EP
        # Evitar divisão por zero se EP for muito baixo (teoricamente possível)
        if ep <= 0:
            ep = 0.1 # Proteção matemática simples
            
        termo = dados['peso'] / ep
        
        soma_pesos += dados['peso']
        soma_peso_sobre_ep += termo
        
        detalhes_calculo.append({
            "Disciplina": disciplina, 
            "Acertos": n_acertos, 
            "Escore (EP)": round(ep, 2),
            "Peso": dados['peso'],
            "Dados": dados['fonte'],
        })
        
    # Cálculo final da Média Harmônica
    # MH = Soma dos Pesos / Soma (Peso/EP)
    media_harmonica = soma_pesos / soma_peso_sobre_ep
    
    # --- EXIBIÇÃO DOS RESULTADOS ---
    st.divider()
    st.markdown(f"### 🎯 Média Harmônica Final: `{media_harmonica:.2f}`")
    
    with st.expander("Ver tabela detalhada de escores"):
        df = pd.DataFrame(detalhes_calculo)
        st.dataframe(
            df.style.format({"Escore (EP)": "{:.2f}"}), 
            width="stretch"
        )

    st.markdown("---")

    st.caption("Desenvolvido para auxiliar vestibulandos de Medicina da UFRGS.")

# --- RODAPÉ: NOTAS DE CORTE DE REFERÊNCIA (MEDICINA, VESTIBULAR UFRGS 2026) ---
# Fonte: Cartilha Med UFRGS 2026 (ATMs), p. 80 — dados até a 17ª chamada.
cortes_2026 = {
    "Modalidade": ["AC", "LI_EP", "LI_PCD", "LI_PPI", "LI_Q", "LB_EP", "LB_PPI", "LB_PCD", "LB_Q"],
    "1ª chamada (Listão)": [712.95, 705.69, 622.02, 556.29, 457.62, 622.74, 520.98, 524.81, 435.34],
    "Após a última chamada": [710.13, 704.45, 618.90, 544.27, 422.95, 582.14, 415.13, 524.81, 435.34],
}

st.divider()
st.markdown("##### 📌 Referência: notas de corte de Medicina no Vestibular UFRGS 2026")
st.caption("⚠️ Os cortes mudam de um ano para o outro e já incluem a nota da redação, então use apenas como referência, não ao pé da letra!")
df_cortes = pd.DataFrame(cortes_2026)
st.dataframe(
    df_cortes.style.format({"1ª chamada (Listão)": "{:.2f}", "Após a última chamada": "{:.2f}"}, decimal=","),
    width="stretch",
    hide_index=True,
)
st.caption(
    "**AC:** Ampla Concorrência · "
    "**LI_EP:** escola pública, independente de renda · "
    "**LI_PPI:** escola pública, independente de renda, preto, pardo ou indígena · "
    "**LI_PCD:** escola pública, independente de renda, pessoa com deficiência · "
    "**LI_Q:** escola pública, independente de renda, quilombola · "
    "**LB_EP:** escola pública e renda inferior a 1 salário mínimo per capita · "
    "**LB_PPI:** LB_EP + preto, pardo ou indígena · "
    "**LB_PCD:** LB_EP + pessoa com deficiência · "
    "**LB_Q:** LB_EP + quilombola."
)
st.caption(
    "Notas de corte = média harmônica do último classificado. \"Após a última chamada\" considera as "
    "listas de espera até a 17ª chamada do Vestibular 2026. Valores apenas de referência; os cortes "
    "de 2027 dependem do desempenho dos candidatos deste ano. "
    "Fonte: Cartilha Med UFRGS 2026 (ATMs 31/2)."
)
