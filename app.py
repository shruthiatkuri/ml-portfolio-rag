"""
ML Portfolio RAG — Streamlit App
Built by Shruthi Atkuri
A RAG-powered Q&A system over my ML project documentation.
"""

import os
import streamlit as st
from dotenv import load_dotenv

from langchain_community.document_loaders import Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load API key from .env file
load_dotenv(override=True)


# ═══════════════════════════════════════════════════════════════
# PAGE CONFIG (must be the first Streamlit command)
# ═══════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="ML Portfolio RAG — Shruthi Atkuri",
    page_icon="💡",
    layout="wide",
)


# ═══════════════════════════════════════════════════════════════
# HEAVY SETUP — runs ONCE per session thanks to @st.cache_resource
# ═══════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner="Loading RAG system (first time takes ~1 min)...")
def build_rag_chain():
    """Build the entire RAG pipeline. Cached so it only runs once."""
    
    # 1. Load all .docx files from data/ folder
    data_folder = "data"
    docx_files = sorted([f for f in os.listdir(data_folder) if f.endswith('.docx')])
    
    all_documents = []
    for filename in docx_files:
        filepath = os.path.join(data_folder, filename)
        loader = Docx2txtLoader(filepath)
        all_documents.extend(loader.load())
    
    # 2. Chunk the documents
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(all_documents)
    
    # 3. Load embedding model (downloaded first time, ~80MB)
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    # 4. Build vector store (in-memory; rebuilt each session)
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="study_guides"
    )
    
    # 5. Set up the retriever (top-6 chunks per query)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 6})
    
    # 6. Initialize the LLM
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    # 7. Build the prompt template
    prompt = ChatPromptTemplate.from_template("""
You are a technical interview assistant who helps explain the ML projects 
documented in the provided study guides by Shruthi Atkuri.

Use ONLY the context below to answer the question. Follow these rules strictly:

1. Base your answer entirely on the provided context. Do not use outside knowledge.
2. If the context does not contain enough information to answer the question, 
   respond with: "I don't have enough information in the study guides to answer 
   that confidently."
3. Be concise — aim for 3-6 sentences unless the question genuinely requires more.
4. When making a specific claim, mention which project it's from.
5. Do not invent statistics, model names, or technical details.

Context from the study guides:
{context}

Question: {question}

Answer:
""")
    
    # 8. Helper to format retrieved docs into a clean context string
    def format_docs(docs):
        formatted = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get('source', 'unknown').split(os.sep)[-1]
            formatted.append(f"[Source {i}: {source}]\n{doc.page_content}")
        return "\n\n---\n\n".join(formatted)
    
    # 9. Build the chain
    rag_chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain, retriever


# Build the chain (cached after first run)
rag_chain, retriever = build_rag_chain()


# ═══════════════════════════════════════════════════════════════
# UI — SIDEBAR
# ═══════════════════════════════════════════════════════════════

with st.sidebar:
    st.title("🤖 ML Portfolio RAG")
    st.markdown("""
    A **Retrieval-Augmented Generation** system over my ML project documentation.
    
    Ask me anything about my projects:
    - 🫀 Heart Disease Prediction
    - 🎙️ Accent Detection (Wav2Vec2)
    - 📹 Suspicious Activity Detection (CNN-LSTM)
    - 🔍 Forensics UI (YOLOv8 + ByteTrack)
    - 🤖 Warehouse RL (Monte Carlo)
    """)
    
    st.divider()
    st.markdown("### 💡 Try asking:")
    st.markdown("""
    - *Why did I choose Wav2Vec2?*
    - *How did I use ResNet differently across projects?*
    - *Walk me through the Heart Disease project*
    - *What was the hardest debugging story?*
    """)
    
    st.divider()
    st.markdown("### 🛠️ Tech stack")
    st.markdown("""
    - **LLM:** GPT-4o-mini
    - **Embeddings:** all-MiniLM-L6-v2
    - **Vector DB:** ChromaDB (HNSW)
    - **Framework:** LangChain + Streamlit
    """)
    
    st.divider()
    st.caption("Built by Shruthi Atkuri")


# ═══════════════════════════════════════════════════════════════
# UI — MAIN CHAT
# ═══════════════════════════════════════════════════════════════

st.title("Ask about my ML projects")
st.caption("Powered by RAG over my own project documentation")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("📚 Sources used"):
                for src in msg["sources"]:
                    st.markdown(f"- `{src}`")

# Chat input
if user_question := st.chat_input("Ask about a project..."):
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_question)
    st.session_state.messages.append({"role": "user", "content": user_question})
    
    # Generate and display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            
            # Get retrieved sources for transparency
            retrieved_docs = retriever.invoke(user_question)
            sources = list(set(
                doc.metadata.get('source', 'unknown').split(os.sep)[-1]
                for doc in retrieved_docs
            ))
            
            # Get answer
            answer = rag_chain.invoke(user_question)
        
        st.markdown(answer)
        with st.expander("📚 Sources used"):
            for src in sources:
                st.markdown(f"- `{src}`")
    
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })