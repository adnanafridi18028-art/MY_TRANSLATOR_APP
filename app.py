import streamlit as st
from deep_translator import MyMemoryTranslator
from PIL import Image
import pytesseract
import os
import textwrap

# Tesseract setup for Windows
if os.name == "nt":
    windows_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(windows_path):
        pytesseract.pytesseract.tesseract_cmd = windows_path

st.set_page_config(
    page_title="My Translator",
    page_icon="🌍"
)

st.title("🌍 MY TRANSLATOR")
st.caption("English • Urdu • Italian")

languages = {
    "English": "en-GB",
    "Urdu": "ur-PK",
    "Italian": "it-IT"
}

ocr_codes = {
    "English": "eng",
    "Urdu": "urd",
    "Italian": "ita"
}

# Long text translation function
def translate_long_text(text, source, target):

    chunks = textwrap.wrap(
        text,
        width=450,
        break_long_words=True,
        break_on_hyphens=False
    )

    translator = MyMemoryTranslator(
        source=source,
        target=target
    )

    results = []

    for chunk in chunks:
        translated = translator.translate(chunk)
        results.append(translated)

    return "\n".join(results)


# TEXT TRANSLATOR
st.subheader("🌐 TEXT TRANSLATOR")

source = st.selectbox(
    "Translate from",
    list(languages.keys())
)

target = st.selectbox(
    "Translate to",
    list(languages.keys()),
    index=1
)

text = st.text_area(
    "Enter your text",
    height=130
)

if st.button("Translate Text"):

    if text.strip():
        try:
            with st.spinner("Translating..."):
                result = translate_long_text(
                    text,
                    languages[source],
                    languages[target]
                )

            st.success("Translation complete!")

            st.text_area(
                "Translated Text",
                result,
                height=200
            )

        except Exception as e:
            st.error(f"Translation error: {e}")

    else:
        st.warning("Please enter some text.")


# PHOTO TRANSLATOR
st.divider()
st.subheader("📷 PHOTO TRANSLATOR")

photo_language = st.selectbox(
    "Language written in photo",
    list(languages.keys())
)

photo = st.camera_input("Take a photo")

if photo is None:
    photo = st.file_uploader(
        "Or upload a photo from gallery",
        type=["jpg", "jpeg", "png"]
    )

if photo:

    st.image(photo, use_container_width=True)

    if st.button("Read and Translate Photo"):

        try:
            image = Image.open(photo)

            available = pytesseract.get_languages(config="")

            selected_ocr = ocr_codes[photo_language]

            if selected_ocr not in available:

                st.error(
                    f"{photo_language} OCR language data is missing."
                )

            else:

                with st.spinner("Reading photo..."):

                    extracted = pytesseract.image_to_string(
                        image,
                        lang=selected_ocr,
                        config="--psm 6"
                    )

                if extracted.strip():

                    st.subheader("Text found in photo")

                    st.text_area(
                        "Extracted text",
                        extracted,
                        height=150
                    )

                    with st.spinner("Translating photo text..."):

                        translated = translate_long_text(
                            extracted,
                            languages[photo_language],
                            languages[target]
                        )

                    st.subheader("Translated Photo Text")

                    st.text_area(
                        "Translation",
                        translated,
                        height=200
                    )

                else:
                    st.warning(
                        "No text found. Please try a clearer photo."
                    )

        except Exception as e:
            st.error(f"Photo translation error: {e}")
    
