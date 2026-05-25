import streamlit as st
from main import ImageCaptionAgent
from PIL import Image

st.title("📸 AI Image Caption Generator")

uploaded_file = st.file_uploader("Upload an image", type=["jpg", "png", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    # ✅ updated param
    st.image(image, caption="Uploaded Image", width=300)

    agent = ImageCaptionAgent()

    with st.spinner("Generating caption..."):
        caption = agent.generate_caption(image)

    st.subheader("🧠 Caption")
    st.write(caption)