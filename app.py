import os
from flask import Flask, render_template, request, jsonify

from langchain_community.document_loaders import WebBaseLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_core.runnables import RunnableParallel, RunnablePassthrough

app = Flask(__name__)
urls = [
    "https://currents.nitt.edu/",
    "https://currents.nitt.edu/instructions",
    "https://currents.nitt.edu/schedule",
    "https://currents.nitt.edu/team"
    "https://currents.nitt.edu/activities",
    "https://currents.nitt.edu/instructions",
    "https://currents.nitt.edu/schedule",
    "https://currents.nitt.edu/tronicals"
]
GOOGLE_API_KEY = "AQ.Ab8RN6JWj-AJs5Mii_4tiFHhdsdeaq7nU59a67mmN15MqioZ9g"

print("Initializing AI model and embeddings...")
model = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", google_api_key=GOOGLE_API_KEY)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

print("Scraping and indexing target website...")
loader = WebBaseLoader(urls)
docs = loader.load()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = text_splitter.split_documents(docs)

vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory='chroma_db',
    collection_name='sample'
)

retriever = vector_store.as_retriever(search_type="mmr", search_kwargs={"k": 10, "fetch_k": 30})

def format_docs(results):
    return "\n\n".join(doc.page_content for doc in results)

prompt = PromptTemplate(
    template="""You are an official AI assistant for the website context provided below.
Answer the user's question clearly using strictly the provided context.
If the information is not present in the context, politely state that you don't know based on the website data.

<context>
{context}
</context>

Question: {question}
Answer:""",
    input_variables=['context', 'question']
)

parallel_chain = RunnableParallel({
    'context': retriever | format_docs,
    'question': RunnablePassthrough()
})

parser = StrOutputParser()
main_chain = parallel_chain | prompt | model | parser
print("RAG System Ready!")
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"reply": "Please ask a question."})

    try:
        reply = main_chain.invoke(user_message)
    except Exception as e:
        print(f"Error processing question: {e}")
        reply = "Sorry, I ran into an error trying to process your request."

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)