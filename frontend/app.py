
import requests
import streamlit as st


# --------------------------------------------------
# Configuration
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="NDT Intelligence",
    page_icon="🔬",
    layout="wide"
)


# --------------------------------------------------
# Session state
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []


# --------------------------------------------------
# Page styling
# --------------------------------------------------

st.markdown(
    """
    <style>
    .main-title {
        font-size: 34px;
        font-weight: 700;
        color: #2563EB;
    }
    .subtitle {
        color: #64748b;
        font-size: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Header
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🔬 NDT Intelligence</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Document Q&A Assistant with Source Citations</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# Backend health check
# --------------------------------------------------

try:
    health_response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )

    backend_online = health_response.status_code == 200

except requests.RequestException:
    backend_online = False


# --------------------------------------------------
# Sidebar - PDF Upload
# --------------------------------------------------

with st.sidebar:

    st.header("📄 Document Management")

    if backend_online:
        st.success("Backend connected")
    else:
        st.error("Backend is offline")

    st.markdown("Upload an NDT PDF document.")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if st.button(
        "Upload and Process PDF",
        use_container_width=True,
        disabled=not backend_online or uploaded_file is None
    ):

        try:
            with st.spinner(
                "Extracting text, generating embeddings and storing document..."
            ):

                response = requests.post(
                    f"{API_URL}/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=300
                )

            if response.status_code == 200:

                result = response.json()

                st.success("PDF processed successfully!")

                st.write(
                    f"**Filename:** {result['filename']}"
                )

                st.write(
                    f"**Pages processed:** {result['pages_processed']}"
                )

                st.write(
                    f"**Chunks generated:** {result['chunks_generated']}"
                )

                st.write(
                    f"**Total chunks in database:** "
                    f"{result['total_chunks_in_database']}"
                )

                if result["filename"] not in st.session_state.uploaded_files:
                    st.session_state.uploaded_files.append(
                        result["filename"]
                    )

            else:
                st.error(
                    f"Upload failed: {response.text}"
                )

        except requests.RequestException as error:
            st.error(f"Backend connection error: {error}")

    st.divider()

    st.subheader("📚 Uploaded Documents")

    if st.session_state.uploaded_files:

        for filename in st.session_state.uploaded_files:
            st.write(f"📄 {filename}")

    else:
        st.caption("Upload a PDF to get started.")

    st.divider()

    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


# --------------------------------------------------
# Chat Instructions
# --------------------------------------------------

st.subheader("💬 Ask Questions About Your Documents")

st.caption(
    "Ask questions about the uploaded NDT documents. "
    "Answers are generated using document retrieval and Gemini."
)


# --------------------------------------------------
# Display Previous Messages
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            verification = message.get("verification", {})

            status = verification.get(
                "status",
                "Not fully supported"
            )

            if status == "Supported":
                st.success("Verification: Supported")
            else:
                st.warning("Verification: Not fully supported")

            reason = verification.get("reason")

            if reason:
                with st.expander("Verification Details"):
                    st.write(reason)

            sources = message.get("sources", [])

            if sources:

                with st.expander(
                    f"📚 View Sources ({len(sources)})"
                ):

                    for source in sources:

                        st.markdown(
                            f"**[{source['source_id']}] "
                            f"{source['filename']} "
                            f"– Page {source['page_number']}**"
                        )

                        st.write(source["text"])

                        st.divider()


# --------------------------------------------------
# Chat Input
# --------------------------------------------------

question = st.chat_input(
    "Ask something about your NDT documents..."
)


# --------------------------------------------------
# Process User Question
# --------------------------------------------------

if question:

    if not backend_online:

        st.error(
            "Backend is offline. Please start FastAPI first."
        )

    else:

        # Save user message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        # Display user message
        with st.chat_message("user"):
            st.markdown(question)

        # Generate answer
        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Searching documents and generating your answer..."
                ):

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={
                            "question": question
                        },
                        timeout=180
                    )

                if response.status_code == 200:

                    result = response.json()

                    answer = result.get(
                        "answer",
                        "No answer generated."
                    )

                    sources = result.get(
                        "sources",
                        []
                    )

                    verification = result.get(
                        "verification",
                        {}
                    )

                    # Display answer
                    st.markdown(answer)

                    # Display verification
                    if verification.get("status") == "Supported":

                        st.success("Verification: Supported")

                    else:

                        st.warning(
                            "Verification: Not fully supported"
                        )

                    # Display verification reason
                    with st.expander("Verification Details"):
                        st.write(
                            verification.get(
                                "reason",
                                "No verification details available."
                            )
                        )

                    # Display citations
                    if sources:

                        with st.expander(
                            f"📚 View Sources ({len(sources)})"
                        ):

                            for source in sources:

                                st.markdown(
                                    f"**[{source['source_id']}] "
                                    f"{source['filename']} "
                                    f"– Page {source['page_number']}**"
                                )

                                st.write(source["text"])

                                st.divider()

                    else:

                        st.info("No supporting sources were retrieved.")

                    # Save assistant response
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                            "verification": verification
                        }
                    )

                else:

                    st.error(
                        f"Request failed: {response.text}"
                    )

            except requests.RequestException as error:

                st.error(
                    f"Could not connect to the backend: {error}"
                )
