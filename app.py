import os
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


def run_rag_project():
    pdf_path = "sample.pdf"
    persist_directory = "./chroma_db"

    print("📦 Initializing local embedding model...")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    # --- MEMORY FIX: Check if database exists on disk before reading PDF ---
    if os.path.exists(persist_directory) and os.listdir(persist_directory):
        print("💾 Found existing vector database. Loading from disk instantly...")
        vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
    else:
        # Only process PDF and generate embeddings if database doesn't exist
        print(f"🔄 Loading {pdf_path}...")
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""

        print("✂️ Splitting text into chunks...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        splits = text_splitter.create_documents([text])

        print("📦 Generating local embeddings and saving to disk (saves RAM)...")
        vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=embeddings,
            persist_directory=persist_directory
        )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # --- MEMORY FIX: Using llama3.2:3b instead of 8B llama3 to avoid VRAM overload ---
    print("🤖 Initializing local Llama3.2 (3B) model...")
    llm = ChatOllama(model="llama3.2:3b", temperature=0)

    system_prompt = (
        "You are an assistant for question-answering tasks. "
        "Use the following pieces of retrieved context to answer "
        "the question. If you don't know the answer, say that you "
        "don't know.\n\n"
        "Context:\n{context}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    rag_chain = (
        {"context": retriever | format_docs, "input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    print("\n✅ System ready! You can now ask questions about your document.")
    print("(Type 'exit' or 'quit' to stop the program)\n")

    # --- Interactive Loop for User Queries ---
    while True:
        try:
            query = input("❓ Enter your question: ").strip()

            if query.lower() in ['exit', 'quit']:
                print("👋 Exiting program. Goodbye!")
                break

            if not query:
                continue

            print("🤖 Thinking...")
            response = rag_chain.invoke(query)

            print("\n🤖 Answer:")
            print(response)
            print("-" * 50 + "\n")

        except KeyboardInterrupt:
            print("\n👋 Exiting program. Goodbye!")
            break


if __name__ == "__main__":
    # If the DB doesn't exist yet, we absolutely need the PDF
    if not os.path.exists("./chroma_db") and not os.path.exists("sample.pdf"):
        print(
            "❌ Error: Please place a PDF named 'sample.pdf' in this folder to initialize.")
    else:
        run_rag_project()
