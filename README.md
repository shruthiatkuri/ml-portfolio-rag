---
title: Ml Portfolio Rag
emoji: 🚀
colorFrom: red
colorTo: red
sdk: docker
app_port: 8501
tags:
- streamlit
pinned: false
short_description: A RAG-powered Q&A system over my ML project documentation.
license: mit
---

# ML Portfolio RAG

> A Retrieval-Augmented Generation chatbot that answers technical questions about my ML projects — built entirely from scratch with sentence-transformers, ChromaDB, LangChain, and GPT-4o-mini.

**Try it:** ask any question about my ML portfolio in the chat box. Examples:
- *"Why did I choose Wav2Vec2 for the Accent Detector?"*
- *"How did I use ResNet differently across projects?"*
- *"Walk me through the Heart Disease project."*

---

## Projects covered in the knowledge base

| Project | Domain | Key tech |
|---|---|---|
| Heart Disease Prediction | Healthcare ML | SVM, ANN, Random Forest, Flask |
| English Accent Detector | Speech NLP | Wav2Vec2, Logistic Regression, Streamlit |
| Suspicious Activity Detection | Video CV | CNN-LSTM, ResNet18, PyTorch |
| Crime Scene Forensics UI | Object detection + ReID | YOLOv8, ByteTrack, ResNet50 |
| Warehouse Robot RL | Reinforcement learning | Monte Carlo, custom Gym env |

---

##  Architecture
User question
│
▼
Embedding model (all-MiniLM-L6-v2, local)
│
▼
ChromaDB vector search (HNSW, top-6 retrieval)
│
▼
Prompt template (grounded + cited + refusal rules)
│
▼
GPT-4o-mini (temperature=0)
│
▼
Grounded answer with source citations
**Stack:**
-  Python 3.10
-  LangChain (orchestration)
-  sentence-transformers (`all-MiniLM-L6-v2` — local, free, 384-dim embeddings)
-  ChromaDB (vector store with HNSW index)
-  OpenAI GPT-4o-mini (LLM, temperature=0 for grounded answers)
-  Streamlit (web UI)
-  Docker (deployment)

---

##  Evaluation results

Built a 20-question evaluation framework across 4 categories: fact lookup, reasoning, multi-project comparison, and out-of-scope refusal. Scoring used **LLM-as-judge** (GPT-4o-mini grading on a 1–5 rubric) instead of brittle string matching.

| Metric | Score |
|---|---|
| **Retrieval Accuracy** | 100% |
| **Avg Answer Quality** | 4.15/5 |
| **Answer Pass Rate** (≥4/5) | 80% |
| **Refusal Accuracy** (out-of-scope) | 100% |
| **Hallucination Rate** | 0% |

The 0% hallucination rate is achieved through strict prompt-engineering rules: the model is instructed to answer only from retrieved context and explicitly say *"I don't have enough information"* when retrieval is insufficient.

---

##  How it works

**Indexing phase** (runs once at app startup):
1. Load 6 .docx study guides → 309 text chunks (1000 chars, 200 overlap)
2. Embed each chunk with sentence-transformers (384-dim)
3. Store vectors in ChromaDB with HNSW index for fast similarity search

**Query phase** (runs per user message):
1. Embed user question with the same model
2. Retrieve top-6 most similar chunks via cosine similarity
3. Build a grounded prompt with retrieved context
4. Call GPT-4o-mini to generate a citable answer
5. Return answer + source filenames

---

##  Why RAG ?

- The corpus is **private** (my own documentation, not in any LLM's training data)
- The goal is **knowledge retrieval**, not changing the model's style or behavior
- The corpus may **change over time** (re-indexable in minutes)
- I need **cited sources** for trust and verifiability
- Only 6 documents — well below the 1000+ examples needed for stable fine-tuning

Fine-tuning would teach the model HOW to talk; RAG teaches it WHAT to know. For this use case, RAG is the correct technical choice.

---

## About

Built by **Shruthi Atkuri** as a portfolio piece demonstrating production-style GenAI engineering: retrieval, prompt engineering, evaluation, and deployment.

Connect: [LinkedIn](www.linkedin.com/in/shruthiatkuri) · [GitHub](https://github.com/shruthiatkuri)