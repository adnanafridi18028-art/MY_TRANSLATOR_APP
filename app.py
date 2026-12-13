import streamlit as st
from deep_translator import MyMemoryTranslator

st.set_page_config(page_title="My Translator", page_icon="🌍")

st.title("🌍 MY TRANSLATOR")
st.caption("Italian • Urdu • English")

languages = {
    "English": "en-GB",
    "Urdu": "ur-PK",
    "Italian": "it-IT"
}

source = st.selectbox("Translate from", list(languages.keys()))
target = st.selectbox("Translate to", list(languages.keys()), index=1)

text = st.text_area("Enter your text", height=130)

if st.button("Translate", type="primary"):
    if text.strip():
        try:
            result = MyMemoryTranslator(
                source=languages[source],
                target=languages[target]
            ).translate(text)

            st.success("Translation complete!")
            st.text_area("Translated text", result, height=130)

        except Exception as e:
            st.error(f"Translation error: {e}")
    else:
        st.warning("Please enter text.")

st.divider()
st.subheader("📷 Photo Translator")

photo = st.camera_input("Take a photo")

if photo is None:
    photo = st.file_uploader(
        "Upload photo from gallery",
        type=["jpg", "jpeg", "png"]
    )

if photo:
    st.image(photo, use_container_width=True)
    st.info("Photo selected. Text recognition will be added next.")
    