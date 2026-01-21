# Medical Insurance Policy Chatbot

A full-stack RAG-based chatbot application that allows users to upload medical insurance policy PDFs and ask questions about coverage, exclusions, claims, waiting periods, and more.

## Architecture

### Frontend (Next.js)
- **Landing Page**: Upload interface for PDF policies
- **Chat Interface**: ChatGPT-like interface for Q&A
- **API Routes**: Proxy endpoints for file upload and chat

### Backend (FastAPI)
- **PDF Processing**: Extract text from PDF files
- **Text Chunking**: Split documents into overlapping chunks (1000 chars, 200 overlap)
- **Vector Storage**: JSON-based local storage for embeddings and metadata
- **RAG Retrieval**: Cosine similarity search for relevant chunks

### LLM Integration (Google Gemini)
- **text-embedding-004**: Generate embeddings for chunks and queries
- **gemini-flash-latest**: Generate context-grounded answers
- **System Prompt**: Ensures answers stay within policy document scope

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- Google API Key (for Gemini API access)

### Installation

1. **Frontend Setup**
```bash
npm install
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
```

3. **Environment Variables**
Create a `.env.local` file in the root directory:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
GOOGLE_API_KEY=your_google_api_key_here
```

### Running the Application

1. **Start the Frontend** (Terminal 1)
```bash
npm run dev
# Runs on http://localhost:3000
```

2. **Start the Backend** (Terminal 2)
```bash
cd backend
python main.py
# Runs on http://localhost:8000
```

## Features

### 1. PDF Upload & Processing
- Upload medical insurance policy PDFs
- Automatic text extraction and chunking
- Real-time embedding generation
- Progress indicators during processing

### 2. Intelligent Q&A
- Ask questions about coverage, exclusions, claims
- Retrieve answers directly from the uploaded policy
- View source page references
- Cite relevant sections

### 3. RAG Pipeline
- Semantic similarity search using cosine similarity
- Top-k chunk retrieval (default: 5)
- Context augmentation for LLM
- Safety guardrails to prevent hallucination

### 4. System Safeguards
- Strict context-only answering
- Clear messaging when information unavailable
- No external knowledge injection
- Professional insurance terminology

## API Endpoints

### `/api/upload`
**POST** - Upload and process a PDF file
```json
Request:
{
  "file": "<PDF File>"
}

Response:
{
  "filename": "policy.pdf",
  "status": "success",
  "chunks": 42
}
```

### `/api/chat`
**POST** - Ask a question about the uploaded policy
```json
Request:
{
  "question": "What is the waiting period for hospitalization?"
}

Response:
{
  "answer": "The waiting period for general illnesses is 30 days...",
  "sources": [
    {
      "page": 2,
      "section": "Waiting Periods",
      "similarity": 0.95
    }
  ]
}
```

## Core Concepts

### Vector Storage
Chunks and embeddings are stored in `vector_storage/current_vectors.json`:
```json
{
  "filename": "policy.pdf",
  "chunks": [
    {
      "id": 0,
      "text": "...",
      "embedding": [0.1, 0.2, ...],
      "page": "1",
      "section": "Coverage"
    }
  ]
}
```

### Chunking Strategy
- **Chunk Size**: 1000 characters
- **Overlap**: 200 characters
- **Rationale**: Balanced context window for Gemini while preserving meaning

### Retrieval
Uses cosine similarity to find most relevant chunks:
```
similarity = (vec1 · vec2) / (||vec1|| · ||vec2||)
```

## System Prompt

The model uses this system prompt to ensure grounded responses:

```
You are a professional medical insurance assistant.

Use ONLY the provided policy context to answer the user's question.
If the answer is not present in the context, respond with:
"I'm sorry, this information is not available in the provided policy document."

Always:
- Be concise and factual
- Use insurance-appropriate language
- Cite the relevant section or page number
- Never guess or hallucinate
- Never use external knowledge
```

## Optional Enhancements

- [ ] Clear chat history button
- [ ] Upload new policy without page reload
- [ ] Export chat history
- [ ] Multiple policy comparison
- [ ] Policy highlights and summaries
- [ ] Batch question processing
- [ ] Advanced search filters
- [ ] Multi-language support

## Deployment

### Frontend (Vercel)
```bash
npm run build
vercel deploy
```

### Backend (Any Cloud Provider)
```bash
# Build Docker image
docker build -t medical-chatbot-backend .

# Deploy to cloud (AWS, GCP, Azure, etc.)
```

## Troubleshooting

**"No policy document uploaded" error**
- Ensure PDF was successfully uploaded before asking questions
- Check that the upload process completed without errors

**"This information is not available..." response**
- The question may require knowledge outside the policy document
- Try rephrasing your question more specifically
- Check if the information exists in your policy

**API connection errors**
- Verify backend server is running on port 8000
- Check CORS configuration if frontend can't reach backend
- Review network tab in browser DevTools

## License

MIT

## Support

For issues, questions, or feature requests, please reach out through GitHub Issues.
