
import streamlit as st
import requests
import base64
import hmac
import hashlib
from PIL import Image
from io import BytesIO
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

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
    senha.encode("utf-8"),
    str(st.secrets.get("TEST_PASSWORD", "")).encode("utf-8")
) or not senha:
    st.stop()


def aplicar_identidade(imagem_bytes):

    foto = Image.open(
        BytesIO(imagem_bytes)
    ).convert("RGBA")

    logo = Image.open(
        BASE_DIR / "LOGO.png"
    ).convert("RGBA")

    rodape = Image.open(
        BASE_DIR / "RODAPE.png"
    ).convert("RGBA")

    largura, altura = foto.size

    # Recorta a região inferior do rodapé oficial
    rodape = rodape.crop((
        0,
        int(rodape.height * 0.63),
        rodape.width,
        rodape.height
    ))

    # Redimensiona proporcionalmente
    altura_rodape = round(
        rodape.height * largura / rodape.width
    )

    rodape = rodape.resize(
        (largura, altura_rodape),
        Image.Resampling.LANCZOS
    )

    # Preserva a fotografia e suaviza a transição
    sobreposicao = min(
        int(altura_rodape * 0.12),
        int(altura * 0.08)
    )

    inicio_rodape = altura - sobreposicao

    altura_final = inicio_rodape + altura_rodape

    # Marca oficial 25% maior
    largura_logo = int(largura * 0.50)

    altura_logo = round(
        logo.height * largura_logo / logo.width
    )

    logo = logo.resize(
        (largura_logo, altura_logo),
        Image.Resampling.LANCZOS
    )

    posicao_x = (largura - largura_logo) // 2

    centro_logo = (
        inicio_rodape + int(altura_rodape * 0.16)
    )

    posicao_y = max(
        0,
        centro_logo - altura_logo // 2
    )

    # Garante espaço suficiente para a marca
    altura_final = max(
        altura_final,
        posicao_y + altura_logo + int(largura * 0.03)
    )

    arte = Image.new(
        "RGBA",
        (largura, altura_final),
        (255, 235, 190, 255)
    )

    arte.alpha_composite(foto, (0, 0))

    # Suaviza a transição superior do rodapé
    mascara = Image.new(
        "L", rodape.size, 255
    )

    if sobreposicao > 0:
        for y in range(sobreposicao):
            valor = round(
                255 * y / sobreposicao
            )
            mascara.paste(
                valor,
                (0, y, largura, y + 1)
            )

    rodape.putalpha(mascara)

    arte.alpha_composite(
        rodape,
        (0, inicio_rodape)
    )

    # Aplica a marca oficial sem alterações
    arte.alpha_composite(
        logo,
        (posicao_x, posicao_y)
    )

    # Reduz em 70% a área vazia abaixo da marca
    limite_logo = posicao_y + altura_logo

    espaco_inferior = max(
        0,
        altura_final - limite_logo
    )

    margem_final = max(
        int(espaco_inferior * 0.30),
        int(largura * 0.03)
    )

    nova_altura = min(
        altura_final,
        max(
            altura,
            limite_logo + margem_final
        )
    )

    arte = arte.crop((
        0,
        0,
        largura,
        nova_altura
    ))

    # Exporta a composição final
    arquivo = BytesIO()

    arte.convert("RGB").save(
        arquivo,
        format="PNG"
    )

    return arquivo.getvalue()


foto = st.file_uploader(
    "Adicione sua fotografia",
    type=["jpg", "jpeg", "png", "webp"]
)

PROMPT = """
Transform the original photograph into a premium,
photorealistic Christmas campaign portrait.

BACKGROUND:
Completely replace the original background with a clean,
abstract royal blue and deep cobalt blue background.

Use smooth blue gradients, soft diffuse illumination,
subtle depth and delicate out-of-focus blue and white
bokeh lights.

The background must remain abstract, elegant and minimal.

ABSOLUTELY NO pine branches, fir branches, Christmas trees,
leaves, foliage, plants, ornaments, Christmas balls,
snowflakes, garlands, wreaths or decorative objects.

GOLDEN LIGHT EFFECTS:
Add a delicate, thin, luminous golden silhouette contour
following the natural shape of each person.

Create elegant, fine golden light trails wrapping naturally
around the body, passing in front of and behind the person.

Add tiny golden micro LED points, subtle sparkling
particles and small golden star-like highlights.

Use exclusively warm golden yellow light effects on
the people. Keep the effects refined and realistic.

Avoid thick neon outlines, excessive glow and large
or exaggerated light trails.

FACIAL AND PHOTOGRAPHIC PRESERVATION:
Preserve the original facial identity, facial structure,
expression, age, skin texture, eyes, teeth, hair, clothing,
body proportions, pose and personal accessories.

Preserve all original people in the photograph.
Do not add, remove or replace anyone.

Keep faces completely unobstructed and photorealistic.
Maintain natural skin texture and realistic photographic
details.

Maintain the original image orientation and framing.

Create a professional, elegant and magical photograph
with natural lighting and high visual quality.

Do not add text, logos, borders, frames or new watermarks.
Preserve any existing watermarks.
"""


if foto is not None:

    if foto.size > 10 * 1024 * 1024:
        st.error("Selecione uma imagem de até 10 MB.")
        st.stop()

    st.image(foto, caption="Sua fotografia")

    foto_id = hashlib.sha256(
        foto.getvalue()
    ).hexdigest()

    if st.session_state.get("foto_id") != foto_id:
        st.session_state.pop("resultado", None)
        st.session_state.pop("imagem_ia", None)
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
        st.session_state.pop("imagem_ia", None)

        with st.spinner(
            "A magia do Natal está acontecendo..."
        ):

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

                    st.session_state["imagem_ia"] = imagem

                else:
                    st.error(
                        f"Erro na geração: {resposta.status_code}"
                    )

            except Exception:
                st.error(
                    "Não foi possível concluir a personalização."
                )

    if (
        "imagem_ia" in st.session_state
        and "resultado" not in st.session_state
    ):
        try:
            st.session_state["resultado"] = aplicar_identidade(
                st.session_state["imagem_ia"]
            )
        except Exception:
            st.error(
                "A fotografia foi gerada, mas não foi possível "
                "aplicar a identidade visual."
            )

    if "resultado" in st.session_state:

        st.success("Sua fotografia está pronta!")

        st.image(st.session_state["resultado"])

        st.download_button(
            label="Baixar minha fotografia",
            data=st.session_state["resultado"],
            file_name="Natal-de-Luz-Guaxupe-2026.png",
            mime="image/png"
        )

st.divider()
st.caption("Natal de Luz Guaxupé 2026")
st.caption("Em cada brilho, uma emoção.")
