1. Imports and Setup
   These lines import the necessary libraries to handle file reading, text splitting, local vector storage, and orchestration of the LLM chain.

Python
import os
What it does: Imports Python's built-in operating system module.

Purpose: Used later to check if the target PDF file actually exists before running the script.

Python
from pypdf import PdfReader
What it does: Imports PdfReader from the pypdf library.

Purpose: Extracts raw text from local PDF files.

Python
from langchain_text_splitters import RecursiveCharacterTextSplitter
What it does: Imports a specific utility for breaking down large blocks of text.

Purpose: Prevents overwhelming the LLM by cutting the document into smaller, manageable chunks.

Python
from langchain_ollama import OllamaEmbeddings, ChatOllama # Swapped to Ollama
What it does: Imports LangChain’s integration modules for Ollama.

Purpose: OllamaEmbeddings converts text chunks into mathematical vectors, and ChatOllama allows you to talk to a locally running LLM (like Llama3).

Python
from langchain_chroma import Chroma
What it does: Imports the Chroma vector database wrapper.

Purpose: Acts as a local storage system where your text vectors are saved and searched.

Python
from langchain_core.prompts import ChatPromptTemplate
What it does: Imports LangChain's template engine for structuring prompts.

Purpose: Standardizes how instructions and context are presented to the LLM.

Python
from langchain_core.output_parsers import StrOutputParser
What it does: Imports a basic output utility.

Purpose: Converts the LLM’s complex internal response object into a clean, readable Python string.

Python
from langchain_core.runnables import RunnablePassthrough
What it does: Imports a LangChain utility tool that passes data through unchanged.

Purpose: Allows the user's raw question to skip modification and go straight into the prompt template.

2. Helper Functions
   Python
   def format_docs(docs):
   return "\n\n".join(doc.page_content for doc in docs)
   What it does: A utility function that takes a list of retrieved document chunks and joins them together with double newlines.

Purpose: Formats the raw database results into a single clean string of text so the LLM can read it easily as "Context".

3. Main Project Execution
   Python
   def run_rag_project():
   pdf_path = "sample.pdf"
   print(f"🔄 Loading {pdf_path}...")
   What it does: Defines the main function and sets the filename variable to "sample.pdf", then prints a status message.

Document Loading
Python
reader = PdfReader(pdf_path)
text = ""
for page in reader.pages:
text += page.extract_text() or ""
What it does: Initializes PdfReader on your file, loops through every single page, extracts its text, and appends it to a massive master string called text.

Note: or "" prevents errors if a page is completely blank or an image.

Text Splitting (Chunking)
Python
print("✂️ Splitting text into chunks...")
text_splitter = RecursiveCharacterTextSplitter(
chunk_size=1000, chunk_overlap=200)
What it does: Configures a text splitter. It targets chunks of roughly 1,000 characters each.

Key Detail: chunk_overlap=200 means the last 200 characters of Chunk 1 will repeat at the start of Chunk 2. This ensures no sentences/contexts are awkwardly sliced in half.

Python
splits = text_splitter.create_documents([text])
What it does: Takes the massive master string (text) and actually slices it into an array of smaller LangChain Document objects based on the configuration above.

Embeddings and Vector Store
Python
print("📦 Creating LOCAL vector embeddings and saving to database...")
embeddings = OllamaEmbeddings(model="nomic-embed-text")
What it does: Triggers your local Ollama instance to load the nomic-embed-text model. This model converts human text into high-dimensional geometric vectors (numbers representing meaning).

Python
vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)
What it does: Passes your text chunks (splits) through the embeddings engine, maps them out, and stores them inside a temporary, in-memory Chroma database.

Python
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
What it does: Converts the database into a "Retriever" object.

Key Detail: {"k": 3} instructs the database to fetch exactly the top 3 most relevant text chunks whenever a question is asked.

Model and Prompt Configuration
Python
print("🤖 Initializing local Llama3 model...")
llm = ChatOllama(model="llama3", temperature=0)
What it does: Connects to your local llama3 model via Ollama.

Key Detail: temperature=0 sets the creativity to absolute zero, making the model factual, consistent, and less prone to hallucinating.

Python
system_prompt = (
"You are an assistant for question-answering tasks. "
"Use the following pieces of retrieved context to answer "
"the question. If you don't know the answer, say that you "
"don't know.\n\n"
"Context:\n{context}"
)
What it does: A hardcoded string setting the rules for the AI. It creates a placeholder {context} where the database chunks will be injected.

Python
prompt = ChatPromptTemplate.from_messages([
("system", system_prompt),
("human", "{input}"),
])
What it does: Combines the system's rules and a placeholder for the user's question ({input}) into a structural prompt template.

The RAG Chain LCEL (LangChain Expression Language)
Python
rag_chain = (
{"context": retriever | format_docs, "input": RunnablePassthrough()}
| prompt
| llm
| StrOutputParser()
)
What it does: This is the core pipeline (using the | pipe operator). It dictates a 4-step sequence:

Data Prep: Take the user's question. Run it through the retriever and format_docs to get the context. Use RunnablePassthrough to map the raw question directly to input.

Prompt Injection: Stuff both variables into the prompt template.

LLM Generation: Send the filled template to local llm (Llama3).

Output Parsing: Clean up the LLM's raw response object into a pure string.

Execution
Python
query = "What is the main summary of this document?"
print(f"\n❓ Asking local LLM: '{query}'\n")
What it does: Sets your test question and prints it to the terminal.

Python
response = rag_chain.invoke(query)
What it does: Actually fires up the chain engine, pushing the query through the 4-step pipeline defined above.

Python
print("🤖 Answer:")
print(response)
What it does: Prints out Llama3's final answer based purely on the text extracted from your PDF.

4. Script Entry Point
   Python
   if **name** == "**main**":
   if not os.path.exists("sample.pdf"):
   print("❌ Error: Please place a PDF named 'sample.pdf' in this folder.")
   else:
   run_rag_project()
   What it does: Standard Python safety check. If you run this script directly, it checks if sample.pdf exists in the local directory. If it finds it, it kicks off run_rag_project(). If not, it gracefully warns you instead of crashing.
