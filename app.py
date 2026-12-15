import streamlit as st
from deep_translator import MyMemoryTranslator
from PIL import Image
import pytesseract
import speech_recognition as sr
from gtts import gTTS
import os
import textwrap
import io
import uuid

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

speech_codes = {
    "English": "en-US",
    "Urdu": "ur-PK",
    "Italian": "it-IT"
}

tts_codes = {
    "English": "en",
    "Urdu": "ur",
    "Italian": "it"
}

ocr_codes = {
    "English": "eng",
    "Urdu": "urd",
    "Italian": "ita"
}

# Session history
if "voice_history" not in st.session_state:
    st.session_state.voice_history = []


# Translation function
def translate_long_text(text, source, target):
    chunks = textwrap.wrap(
        text,
        width=450,
        break_long_words=False,
        break_on_hyphens=False
    )

    if not chunks:
        return ""

    translator = MyMemoryTranslator(
        source=source,
        target=target
    )

    results = []

    for chunk in chunks:
        results.append(translator.translate(chunk))

    return "\n".join(results)


# Text-to-speech function
def make_voice(text, language):
    audio = io.BytesIO()

    tts = gTTS(
        text=text,
        lang=tts_codes[language]
    )

    tts.write_to_fp(audio)
    audio.seek(0)

    return audio.getvalue()


# TEXT TRANSLATOR
st.subheader("🌐 TEXT TRANSLATOR")

source = st.selectbox(
    "Translate text from",
    list(languages.keys()),
    key="text_source"
)

target = st.selectbox(
    "Translate text to",
    list(languages.keys()),
    index=1,
    key="text_target"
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
        st.warning("Please enter your text.")


# VOICE TRANSLATOR
st.divider()
st.subheader("🎤 VOICE TRANSLATOR")

voice_source = st.selectbox(
    "Speak in",
    list(languages.keys()),
    key="voice_source"
)

voice_target = st.selectbox(
    "Translate voice into",
    list(languages.keys()),
    index=1,
    key="voice_target"
)

st.info("Microphone dabakar apni baat record karein.")

audio_input = st.audio_input("🎙️ Record your voice")

if st.button("Translate Voice"):

    if audio_input is None:
        st.warning("Pehle microphone se apni awaaz record karein.")

    elif voice_source == voice_target:
        st.warning("Please select two different languages.")

    else:
        try:
            recognizer = sr.Recognizer()

            with st.spinner("Listening to your voice..."):
                with sr.AudioFile(
                    io.BytesIO(audio_input.getvalue())
                ) as audio_file:
                    audio_data = recognizer.record(audio_file)

                spoken_text = recognizer.recognize_google(
                    audio_data,
                    language=speech_codes[voice_source]
                )

            st.success("Your voice was recognized!")

            with st.spinner("Translating..."):
                translated_voice = translate_long_text(
                    spoken_text,
                    languages[voice_source],
                    languages[voice_target]
                )

            with st.spinner("Preparing voice reply..."):
                voice_reply = make_voice(
                    translated_voice,
                    voice_target
                )

            # Save history
            st.session_state.voice_history.insert(
                0,
                {
                    "id": str(uuid.uuid4()),
                    "source": voice_source,
                    "target": voice_target,
                    "spoken": spoken_text,
                    "translated": translated_voice,
                    "audio": voice_reply
                }
            )

            st.success("Voice translation complete!")

        except sr.UnknownValueError:
            st.error(
                "Awaaz samajh nahi aayi. Dobara saaf bolkar record karein."
            )

        except sr.RequestError:
            st.error(
                "Speech recognition service se connection nahi ho saka. Internet check karein."
            )

        except Exception as e:
            st.error(f"Voice translation error: {e}")


# VOICE HISTORY
st.divider()
st.subheader("📚 VOICE HISTORY")

if st.session_state.voice_history:

    if st.button("🗑️ Clear All History"):
        st.session_state.voice_history = []
        st.rerun()

    for item in st.session_state.voice_history:

        with st.container(border=True):

            col1, col2 = st.columns([5, 1])

            with col1:
                st.write(
                    f"**{item['source']} ➜ {item['target']}**"
                )

            with col2:
                if st.button(
                    "❌",
                    key=f"delete_{item['id']}"
                ):
                    st.session_state.voice_history = [
                        entry
                        for entry in st.session_state.voice_history
                        if entry["id"] != item["id"]
                    ]
                    st.rerun()

            st.write("**You said:**")
            st.write(item["spoken"])

            st.write("**Translation:**")
            st.write(item["translated"])

            st.write("**🔊 Listen:**")
            st.audio(
                item["audio"],
                format="audio/mp3"
            )

else:
    st.info("Abhi koi voice history nahi hai.")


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
