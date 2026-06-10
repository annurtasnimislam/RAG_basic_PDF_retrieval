Imagine you have a **100-page book** (your PDF), and you want to ask a question about it. You could hand the whole book to an AI, but that wastes time and money, and some AI models can't handle massive books all at once.

Instead, we use a strategy called **RAG** (Retrieval-Augmented Generation). Think of RAG as a two-step process: **Find** the relevant information first, then **Answer** using only what you found.

Here is the step-by-step breakdown of how this script accomplishes that, from scratch.

---

## Step 1: Cutting Up the Book (Chunking)

An AI can't read a file format like a PDF directly; it needs raw text.

First, the script opens `sample.pdf` and extracts all the letters and words into one giant, messy string of text. Because this text is too massive to search through efficiently, the script slices it into smaller, bite-sized pieces called **chunks** (in your code, about 1,000 characters each).

> **The Overlap Trick:** When cutting text into chunks, the script purposely repeats the last few sentences of one chunk at the beginning of the next (overlap). This ensures a critical sentence doesn't accidentally get chopped in half, losing its meaning.

---

## Step 2: Translating Text to Math (Embeddings)

Computers don't actually understand words like "apple" or "galaxy." They understand math.

The script takes every text chunk and passes it through an **Embedding Model** (`nomic-embed-text`). This model translates human text into a long string of numbers called a **Vector**.

What makes vectors magical is that **words with similar meanings get assigned similar numbers**.

- The phrase _"The puppy slept on the rug"_ and _"A canine napped on the mat"_ will have vectors that sit right next to each other mathematically, even though they use completely different words.

---

## Step 3: Storing Chunks in a Smart Warehouse (Vector Database)

Now that your chunks are turned into mathematical vectors, they are saved into a specialized database called **Chroma**.

Think of Chroma as a giant library where books aren't organized alphabetically by title, but **by topic and meaning**. All the chunks about "finances" are placed in one corner, chunks about "marketing" in another, and chunks about "legal rules" in another.

---

## Step 4: Searching the Warehouse (Retrieval)

When you finally ask a question—like _"What is the main summary of this document?"_—the script performs a neat trick:

1. It turns your **question** into a vector (numbers).
2. It sends that question-vector into the Chroma database.
3. The database looks around and finds the **top 3 chunks** whose math numbers look closest to the question's numbers.

You don't scan the whole PDF. You instantly pull out the 3 most relevant paragraphs.

---

## Step 5: The "Open Book" Exam (Generation)

Now, the script packages everything up neatly for the local brain, **Llama3**. It constructs a strict prompt that acts like instructions for a student taking an exam:

> _"Hey Llama3, you are a helpful assistant. I want you to answer this question: **[Insert Your Question Here]**. However, you are ONLY allowed to use the following 3 paragraphs to answer it: **[Insert the 3 chunks retrieved from Chroma here]**."_

Llama3 reads the specific context, extracts the answer, and prints it out to your screen. Because you set the `temperature=0`, you told the AI: _"Do not guess, do not be creative. If the answer isn't in those 3 paragraphs, just tell me you don't know."_

---

## Why go through all this trouble?

By using this exact workflow, you get three massive benefits:

- **Privacy:** Everything runs locally on your own computer via Ollama. Your PDF data is never uploaded to the internet or shared with outside companies.
- **Accuracy:** By forcing the AI to look at specific paragraphs, you drastically reduce "hallucinations" (the AI making stuff up).
- **Speed:** Searching a vector database for 3 paragraphs is thousands of times faster than making an AI read an entire manual every single time you ask a question.
