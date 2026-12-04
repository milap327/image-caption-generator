"""Web interface: streamlit run streamlit_app.py"""
import streamlit as st

from captioner.batch import caption_many, to_csv
from captioner.images import ImageError, load_image
from captioner.model import MAX_CAPTIONS, get_captioner

TYPES = ["jpg", "jpeg", "png"]

st.set_page_config(page_title="Image Caption Generator", page_icon="🖼️")
st.title("🖼️ Image Caption Generator")
st.write("Generate image descriptions, one at a time or in bulk.")


@st.cache_resource(show_spinner="Loading the model (slow on first run)...")
def captioner():
    return get_captioner()


single, batch = st.tabs(["Single image", "Batch to CSV"])

with single:
    upload = st.file_uploader("Upload an image", type=TYPES, key="single")
    count = st.slider("Number of suggestions", 1, MAX_CAPTIONS, 3)
    prompt = st.text_input("Opening words (optional)", placeholder="a photo of", max_chars=100)
    if upload:
        try:
            image = load_image(upload.getvalue())
        except ImageError as error:
            st.error(str(error))
        else:
            st.image(image)
            if st.button("Generate captions"):
                with st.spinner("Generating..."):
                    for text in captioner().caption(image, count, prompt):
                        st.code(text, language=None)

with batch:
    uploads = st.file_uploader("Upload images", type=TYPES, accept_multiple_files=True, key="batch")
    if uploads and st.button("Caption all"):
        model = captioner()
        bar = st.progress(0.0)
        rows = []
        files = ((item.name, item.getvalue()) for item in uploads)
        for row in caption_many(files, model):
            rows.append(row)
            bar.progress(len(rows) / len(uploads))
        st.session_state["rows"] = rows
    if "rows" in st.session_state:
        st.dataframe(st.session_state["rows"])
        st.download_button("Download CSV", to_csv(st.session_state["rows"]),
                           "captions.csv", "text/csv")
