import streamlit as st

st.set_page_config(
    page_title="Natal de Luz Guaxupé 2026",
    page_icon="✨",
    layout="centered"
)

st.title("Acenda sua Luz!")
st.subheader("Natal de Luz Guaxupé 2026")
st.markdown("Em cada brilho, uma emoção.")

foto = st.file_uploader(
    "Adicione sua fotografia",
    type=["jpg", "jpeg", "png", "webp"]
)

if foto is not None:
    st.image(foto, caption="Sua fotografia")
    st.success("Fotografia recebida com sucesso!")
    st.info("Personalização por IA em desenvolvimento.")
