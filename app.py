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
    "ℹ️ **Nota de Atualização (30/11/2026):** médias e desvios de **todas as provas** conforme os "
    "**histogramas preliminares do CV2027** divulgados pela UFRGS (1º dia em 29/11 e 2º dia em 30/11)."
)

st.divider()

# --- DADOS ESTATÍSTICOS OFICIAIS ---
# Estrutura: {Disciplina: {media, desvio, peso, fonte}}
# Ordem igual à do histograma da UFRGS (1º dia, depois 2º dia).
# Fonte: histogramas preliminares CV2027 — https://vestibular.ufrgs.br/cv2027/histogramas/
dados_fixos = {
    # 1º dia (29/11/2026)
    "Matemática":       {"media": 5.4928, "desvio": 3.0805, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Física":           {"media": 5.2341, "desvio": 2.6613, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Química":          {"media": 4.5505, "desvio": 2.3946, "peso": 2, "fonte": "CV2027 (prelim.)"},
    "Biologia":         {"media": 6.8106, "desvio": 2.5201, "peso": 3, "fonte": "CV2027 (prelim.)"},
    "História":         {"media": 6.6305, "desvio": 2.4763, "peso": 1, "fonte": "CV2027 (prelim.)"},
    # 2º dia (30/11/2026)
    "Língua Portuguesa":{"media": 8.7758, "desvio": 2.5963, "peso": 3, "fonte": "CV2027 (prelim.)"},
    "Literatura":       {"media": 7.9225, "desvio": 2.6548, "peso": 1, "fonte": "CV2027 (prelim.)"},
    "Geografia":        {"media": 8.1604, "desvio": 2.9202, "peso": 1, "fonte": "CV2027 (prelim.)"},
}

# --- INTERFACE DE ENTRADA ---
st.subheader("Informe seu número de acertos")
st.caption("Insira quantos acertos você teve em cada prova (de 0 a 15).")

opcao_lingua = st.radio("Qual sua Língua Estrangeira?", ("Inglês", "Espanhol"))

# Língua estrangeira (2º dia, 30/11/2026)
dados_prova = dados_fixos.copy()
if opcao_lingua == "Inglês":
    dados_prova["Inglês"] = {"media": 6.9319, "desvio": 3.2371, "peso": 2, "fonte": "CV2027 (prelim.)"}
else:
    dados_prova["Espanhol"] = {"media": 6.9480, "desvio": 2.4946, "peso": 2, "fonte": "CV2027 (prelim.)"}

# Ordem de exibição conforme o histograma: 1º dia, depois 2º dia
ordem_exibicao = [
    "Matemática", "Física", "Química", "Biologia", "História",
    "Língua Portuguesa", opcao_lingua, "Literatura", "Geografia",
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

# --- REDAÇÃO (ESTIMATIVA) ---
# Na UFRGS, Português objetiva (0–15) + Redação (0–15) formam uma única prova (0–30),
# padronizada com média e desvio próprios, que não aparecem nos histogramas públicos.
# Parâmetros de 2026 obtidos a partir do listão da Cartilha Med UFRGS 2026 (p. 81),
# que reproduzem exatamente as notas finais publicadas: média 19,126 e desvio 3,755.
# Para 2027, a média é ajustada pela variação da média da objetiva de Português
# (8,7758 − 8,9877); o desvio de 2026 é mantido.
MEDIA_LP_RED = 19.126 + (dados_fixos["Língua Portuguesa"]["media"] - 8.9877)
DESVIO_LP_RED = 3.755


def escore_padronizado(valor, media, desvio):
    """EP = 500 + 100 * (escore bruto - média) / desvio, com proteção para EP <= 0."""
    ep = 500 if desvio == 0 else 500 + 100 * ((valor - media) / desvio)
    return max(ep, 0.1)


def media_harmonica(eps):
    """eps: lista de (EP, peso). MH = soma dos pesos / soma(peso / EP)."""
    return sum(p for _, p in eps) / sum(p / ep for ep, p in eps)


def fmt(x):
    return f"{x:.2f}".replace(".", ",")


# --- CÁLCULO ---
# O resultado fica salvo na sessão: o Streamlit recarrega a página a cada interação
# (ex.: ligar o modo redação), e sem isso o resultado sumiria.
if st.button("Calcular Média Final", type="primary"):
    st.session_state["calculado"] = True

if st.session_state.get("calculado"):
    eps = {}
    detalhes_calculo = []

    for disciplina in ordem_exibicao:
        dados = dados_prova[disciplina]
        ep = escore_padronizado(acertos[disciplina], dados["media"], dados["desvio"])
        eps[disciplina] = (ep, dados["peso"])
        detalhes_calculo.append({
            "Disciplina": disciplina,
            "Acertos": acertos[disciplina],
            "Escore (EP)": round(ep, 2),
            "Peso": dados["peso"],
            "Dados": dados["fonte"],
        })

    # Média sem redação (equivale à pré-classificação da UFRGS)
    media_sem_red = media_harmonica(list(eps.values()))

    # --- EXIBIÇÃO DOS RESULTADOS ---
    st.divider()
    col_res1, col_res2 = st.columns(2)
    col_res1.metric("🎯 Média sem redação (pré-classificação)", fmt(media_sem_red))

    with col_res2:
        com_redacao = st.toggle("Quero testar com a redação")
        if com_redacao:
            nota_red = st.slider("Chute da nota da redação (0 a 15)", 0.0, 15.0, 12.0, 0.5, format="%.1f")

            ep_lp_red = escore_padronizado(
                acertos["Língua Portuguesa"] + nota_red, MEDIA_LP_RED, DESVIO_LP_RED
            )
            eps_red = dict(eps)
            eps_red["Língua Portuguesa"] = (ep_lp_red, dados_prova["Língua Portuguesa"]["peso"])
            media_com_red = media_harmonica(list(eps_red.values()))

            st.metric(
                "✍️ Média com redação (estimativa)",
                fmt(media_com_red),
                delta=fmt(media_com_red - media_sem_red),
            )

    if com_redacao:
        st.caption(
            "⚠️ Estimativa supondo que a distribuição das notas de redação em 2027 fique semelhante à de 2026."
        )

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
