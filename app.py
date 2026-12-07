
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

    # Recorta a região dos arabescos oficiais
    rodape = rodape.crop((
        0,
        int(rodape.height * 0.65),
        rodape.width,
        rodape.height
    ))

    # Remove o fundo azul acima dos arabescos
    # Preserva os ornamentos dourados e a base creme
    pixels = rodape.load()

    for x in range(rodape.width):
        for y in range(rodape.height):

            r, g, b, a = pixels[x, y]

            if (
                b > r * 1.20
                and b > g * 1.10
            ):
                pixels[x, y] = (r, g, b, 0)
            else:
                break

    # Redimensiona o rodapé proporcionalmente
    altura_rodape = round(
        rodape.height * largura / rodape.width
    )

    rodape = rodape.resize(
        (largura, altura_rodape),
        Image.Resampling.LANCZOS
    )

    # Posiciona os arabescos sobre a fotografia
    # Sem aplicar transparência sobre as pessoas
    sobreposicao = min(
        int(altura_rodape * 0.35),
        int(altura * 0.15)
    )

    inicio_rodape = altura - sobreposicao

    altura_final = inicio_rodape + altura_rodape

    # Mantém o tamanho aprovado da marca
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

    altura_final = max(
        altura_final,
        posicao_y + altura_logo + int(largura * 0.03)
    )

    arte = Image.new(
        "RGBA",
        (largura, altura_final),
        (255, 235, 190, 255)
    )

    # CAMADA 1: fotografia integral
    arte.alpha_composite(
        foto,
        (0, 0)
    )

    # CAMADA 2: arabescos dourados
    # Aplicados diretamente sobre a fotografia
    arte.alpha_composite(
        rodape,
        (0, inicio_rodape)
    )

    # CAMADA 3: marca oficial em primeiro plano
    arte.alpha_composite(
        logo,
        (posicao_x, posicao_y)
    )

    # Mantém a margem inferior reduzida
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
Edit the original photograph without recreating,
redesigning or replacing the people.

IDENTITY PRESERVATION - ABSOLUTE PRIORITY:

Preserve the original facial identity, facial anatomy,
expressions, age, skin tone, pores, wrinkles, eyes,
teeth, hair, hands, body proportions and poses.

Preserve the exact original clothing, accessories,
objects, colors, materials, patterns and textures.

Do not recolor clothing, accessories or personal objects.
Do not beautify, rejuvenate or reconstruct faces.

Preserve every original person and animal.

BODY PRESERVATION AND IMAGE INTEGRITY:

Preserve all visible parts of the original bodies,
clothing, hands, legs, feet, accessories and objects.

Keep the people fully opaque throughout the image,
including the entire lower portion of the photograph.

Do not fade, dissolve, blur or erase the lower body.

Absolutely no blue fog, mist, haze, transparency,
vignetting or gradient overlays covering the people.

Do not blend clothing or body parts into the background.

Preserve the original photographic details down to
the bottom edge of the original image.

Do not create artificial empty space below the people.

The official logo and decorative footer will be
added separately during post-processing.

BACKGROUND:

Replace only the background with an elegant deep royal
blue and cobalt blue gradient, featuring soft defocused
blue and white bokeh, subtle atmospheric depth and
diffuse illumination.

Keep the background clean, abstract and sophisticated.

Absolutely no trees, pine branches, foliage, plants,
Christmas ornaments, snowflakes or decorative objects
in the new background.

GOLDEN LIGHT EFFECTS:

Create a magical, radiant golden aura surrounding
the natural silhouette of each person.

Build this aura from thousands of tiny luminous golden
particles, sparkling dust and micro points of light,
densely concentrated near the silhouette and gradually
dispersing into the surrounding blue background.

The luminous contour must be organic, soft, irregular,
radiant and diffuse.

Avoid solid neon outlines, thick borders and artificial
cutout effects.

Add elegant, thin, flowing golden light ribbons that
spiral naturally around the people, passing both in front
of and behind their bodies, creating realistic depth
and movement.

Include brilliant golden starbursts, delicate lens flares
and sparkling points of varying sizes and intensities.

Create subtle, physically realistic golden light
reflections without changing the original colors
of clothing, skin, accessories or objects.

Keep faces completely unobstructed.

All added lighting effects must use warm golden
yellow tones.

Maintain the original framing, orientation, composition
and photographic realism.

The result must feel magical, emotional, elegant
and premium.

Do not add new people, text, logos, frames, borders
or watermarks.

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
