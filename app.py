import streamlit as st
import requests
import base64
import hmac
import hashlib

st.set_page_config(
    page_title="Natal de Luz Guaxupé 2026",
    page_icon="✨",
    layout="centered"
)

st.title("Acenda sua Luz!")
st.subheader("Natal de Luz Guaxupé 2026")
st.markdown("Em cada brilho, uma emoção.")

st.info("Aplicativo em fase de testes.")

senha = st.text_input("Senha de acesso", type="password")

if not hmac.compare_digest(
    senha, str(st.secrets.get("TEST_PASSWORD", ""))
) or not senha:
    st.stop()

foto = st.file_uploader(
    "Adicione sua fotografia",
    type=["jpg", "jpeg", "png", "webp"]
)

PROMPT = """
Replace the background with a premium royal blue Christmas
background, with elegant pine branches, soft blue bokeh
and subtle festive lights.

Add delicate golden glowing light trails wrapping naturally
around the person, golden micro LED lights, sparkling
particles and a luminous golden silhouette contour.

Preserve the original facial identity, facial structure,
expression, age, skin texture, eyes, teeth, hair, clothing,
body proportions and pose.

Keep the face unobstructed and photorealistic.
Maintain the original image orientation.
Create a professional, elegant Christmas photograph.
Do not add text, logos or watermarks.
"""

if foto is not None:
    if foto.size > 10 * 1024 * 1024:
        st.error("Selecione uma imagem de até 10 MB.")
        st.stop()

    st.image(foto, caption="Sua fotografia")

    foto_id = hashlib.sha256(foto.getvalue()).hexdigest()

    if st.session_state.get("foto_id") != foto_id:
        st.session_state.pop("resultado", None)
        st.session_state["foto_id"] = foto_id

    consentimento = st.checkbox(
        "Autorizo o envio desta fotografia ao Pollinations "
        "para processamento por inteligência artificial."
    )

    if st.button(
        "✨ Acenda minha luz!",
        disabled=not consentimento
    ):
        st.session_state.pop("resultado", None)

        with st.spinner("A magia do Natal está acontecendo..."):
            try:
                resposta = requests.post(
                    "https://gen.pollinations.ai/v1/images/edits",
                    headers={
                        "Authorization": "Bearer " +
                        st.secrets["POLLINATIONS_API_KEY"]
                    },
                    files={
                        "image": (
                            foto.name,
                            foto.getvalue(),
                            foto.type
                        )
                    },
                    data={
                        "model": "black-forest-labs/flux.2-klein-4b",
                        "prompt": PROMPT,
                        "response_format": "b64_json"
                    },
                    timeout=180
                )

                if resposta.status_code == 200:
                    resultado = resposta.json()["data"][0]
                    imagem = base64.b64decode(
                        resultado["b64_json"]
                    )
                    mime = resultado.get(
                        "media_type", "image/jpeg"
                    )
                    st.session_state["resultado"] = imagem
                    st.session_state["mime"] = mime
                else:
                    st.error(
                        f"Erro na geração: {resposta.status_code}"
                    )

            except Exception:
                st.error(
                    "Não foi possível concluir a personalização."
                )

    if "resultado" in st.session_state:
        st.success("Sua fotografia está pronta!")
        st.image(st.session_state["resultado"])

        mime = st.session_state["mime"]
        extensao = {
            "image/png": "png",
            "image/webp": "webp"
        }.get(mime, "jpg")

        st.download_button(
            label="Baixar minha fotografia",
            data=st.session_state["resultado"],
            file_name=f"Natal-de-Luz-Guaxupe-2026.{extensao}",
            mime=mime
        )

st.divider()
st.caption("Natal de Luz Guaxupé 2026")
st.caption("Em cada brilho, uma emoção.")
