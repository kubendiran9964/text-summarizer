import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

# ---------------------------------------------------------
# Load API key from .env file
# ---------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

# ---------------------------------------------------------
# Page config
# ---------------------------------------------------------
st.set_page_config(page_title="AI Text Summarizer", page_icon="📝", layout="centered")

st.title("📝 AI Text Summarizer")
st.write("Paste any text below and get an AI-generated summary in seconds.")

# ---------------------------------------------------------
# Sidebar settings
# ---------------------------------------------------------
st.sidebar.header("⚙️ Settings")

length_option = st.sidebar.radio(
    "Summary Length",
    ["Short", "Medium", "Long"],
    index=1,
)

length_instructions = {
    "Short": "in 2-3 concise sentences",
    "Medium": "in a short paragraph (about 5-7 sentences)",
    "Long": "in a detailed multi-paragraph summary covering all key points",
}

# Prefer newer model names — older '2.5' models may be unavailable to new users.
available_models = [
    "gemini-3.5-flash",
    "gemini-3.5-pro",
    "gemini-1.5",
]

model_choice = st.sidebar.selectbox(
    "Model",
    available_models,
    index=0,
    help="Choose a supported Gemini model. If you hit a 404, pick a different model here.",
)

if not API_KEY:
    st.sidebar.warning("⚠️ No API key found. Add GEMINI_API_KEY to your .env file.")

# ---------------------------------------------------------
# Main input area
# ---------------------------------------------------------
text_input = st.text_area(
    "Enter or paste your text here:",
    height=250,
    placeholder="Paste an article, essay, or any long text...",
)

col1, col2 = st.columns([1, 1])
with col1:
    summarize_clicked = st.button("✨ Summarize", type="primary", use_container_width=True)
with col2:
    clear_clicked = st.button("🗑️ Clear", use_container_width=True)

if clear_clicked:
    st.rerun()

# ---------------------------------------------------------
# Summarization logic
# ---------------------------------------------------------
def generate_summary(text: str, length_label: str, model_name: str) -> str:
    """Call the Gemini API to summarize the given text."""
    instruction = length_instructions[length_label]

    prompt = f"""You are a professional summarizer.
Summarize the following text {instruction}.
Keep the summary clear, accurate, and free of unnecessary repetition.
Do not add information that isn't in the original text.

Text:
\"\"\"
{text}
\"\"\"

Summary:"""

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        msg = str(e)
        # Detect model-not-found errors and give a helpful suggestion
        if "NOT_FOUND" in msg or "no longer available" in msg.lower() or "404" in msg:
            raise RuntimeError(
                f"Model '{model_name}' not available. Try a newer model (for example: {', '.join(available_models)})."
            ) from e
        raise


if summarize_clicked:
    if not API_KEY:
        st.error("Please add your GEMINI_API_KEY in the .env file before summarizing.")
    elif not text_input.strip():
        st.warning("Please enter some text to summarize.")
    else:
        with st.spinner("Generating summary..."):
            try:
                summary = generate_summary(text_input, length_option, model_choice)
                st.subheader("📌 Summary")
                st.success(summary)

                # Word count comparison
                original_words = len(text_input.split())
                summary_words = len(summary.split())
                st.caption(
                    f"Original: {original_words} words → Summary: {summary_words} words "
                    f"({round((1 - summary_words / max(original_words, 1)) * 100)}% shorter)"
                )

                # Download button
                st.download_button(
                    "⬇️ Download Summary",
                    summary,
                    file_name="summary.txt",
                    mime="text/plain",
                )
            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.markdown("---")
st.caption("Built with Streamlit + Gemini API")