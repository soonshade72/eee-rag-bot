# EEE Department RAG Chatbot (`eee_rag_bot`)

An internal Retrieval-Augmented Generation (RAG) web chatbot built for the Electrical & Electronics Engineering (EEE) department to answer queries using departmental documents, syllabus notes, manuals, and guidelines.

> **Important:** Always verify critical academic, safety, or administrative decisions against official departmental documents.

---

## Project Structure

```text
eee_rag_bot/
├── app.py                  # Web application server and routes
├── Rag_model.py            # Document retrieval, embeddings, and LLM response pipeline
├── templates/              # HTML frontend templates
├── static/                 # CSS, JavaScript, and static UI assets
├── chroma_db/              # Local Chroma vector database (generated locally, ignored in Git)
├── requirements.txt        # Python dependencies
└── .gitignore              # Git ignore rules for local environment and database files
