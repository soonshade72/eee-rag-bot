import sys
from langchain_community.document_loaders import  WebBaseLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_core.runnables import RunnableParallel, RunnablePassthrough

GOOGLE_API_KEY = "AQ.Ab8RN6JWj-AJs5Mii_4tiFHhdsdeaq7nU59a67mmN15MqioZ9g"

model = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", google_api_key=GOOGLE_API_KEY)
TARGET_URL = "https://currents.nitt.edu/"
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
loader = WebBaseLoader(TARGET_URL)
docs = loader.load()
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks=text_splitter.split_documents(docs)
vector_store = Chroma(
    embedding_function=embeddings,
    persist_directory='chroma_db',
    collection_name='sample'
)
vector_store.add_documents(chunks)
br = vector_store.as_retriever(search_type="mmr",search_kwargs={"k":10,"fetch_k":30})
def format_docs(results):
  context_text="\n\n".join(doc.page_content for doc in results)
  return context_text
prompt = PromptTemplate(
    template="""
        You are a helpful  assistant.
        Answer Only from the provided context.
        If the context is insufficient,just say you don't know.
        {context}
        Question: {question}
""",
    input_variables = ['context','question']
)
parallel_chain = RunnableParallel({
    'context':br | format_docs,
    'question': RunnablePassthrough()
})
parser = StrOutputParser()
main_chain = parallel_chain | prompt | model | parser
query = "When is the event?"
answer = main_chain.invoke(query)

print(answer)