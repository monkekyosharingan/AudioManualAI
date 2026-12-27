import streamlit as st
from retrieval import RetrievalEngine
from generate import generate_answer


st.set_page_config(
    page_title="AudioManualAI",
    page_icon="🎙️",
    layout="wide"
)


@st.cache_resource
def load_engine():
    return RetrievalEngine()


st.title("🎙️ AudioManualAI")
st.caption(
    "AI-powered technical assistant for audio equipment manuals"
)

with st.spinner("Loading document retrieval engine..."):
    engine = load_engine()


with st.sidebar:
    st.header("Configuration")

    api_key = st.text_input(
        "Gemini API Key",
        type="password"
    )

    top_k = st.slider(
        "Number of retrieved chunks",
        min_value=1,
        max_value=20,
        value=12
    )

    st.divider()
    st.header("Knowledge Base")

    sources = sorted({
        chunk["source"] for chunk in engine.chunks
    })

    st.metric("Documents", len(sources))
    st.metric("Indexed chunks", len(engine.chunks))

    for source in sources:
        st.write(source)

    st.divider()
    st.caption("Built with Python, PyMuPDF, Sentence Transformers, NumPy, Gemini and Streamlit.")


question = st.text_input(
    "Ask a question about your audio equipment:",
    placeholder="What is the frequency response of the SM57?"
)


if st.button("Search manuals", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        with st.spinner("Retrieving relevant information..."):
            results = engine.search(question, top_k)

        st.subheader("AI Answer")

        if api_key:
            try:
                with st.spinner("Generating answer..."):
                    answer = generate_answer(
                        question, results, api_key
                    )

                st.markdown(answer)

            except Exception as error:
                st.error(f"Generation failed: {error}")

        else:
            st.info(
                "Enter an Gemini API key to enable answer generation. "
                "Semantic search results are available below."
            )

        st.subheader("Retrieved Sources")

        for i, result in enumerate(results):

            with st.expander(
                f"[{i + 1}] {result['source']} | "
                f"Page {result['page']} | "
                f"Similarity: {result['score']:.3f}"
            ):
                st.write(result["text"])