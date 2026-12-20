# ⚖️ CogniClause
### AI-Powered Contract Intelligence & Risk Evaluation

**CogniClause** is a state-of-the-art legal tech platform designed to streamline contract review. It uses Natural Language Processing (NLP) to parse legal documents, categorize clauses, and identify potential risks before they become liabilities.

---

## ✨ Key Features
- **🔍 Semantic Clause Analysis**: Automatically extracts and identifies specific legal clauses (Indemnification, Liability, Termination, etc.) using semantic similarity.
- **⚠️ Risk Scoring engine**: Evaluates each clause and assigns a risk level (Low, Medium, High) based on legal benchmarks.
- **🤖 AI-Driven Optimization**: Leverages LLMs (via OpenRouter, Groq, or local Ollama) to suggest safer, more balanced legal language.
- **📄 Document Support**: Native support for PDF and DOCX uploads with high-fidelity text extraction.
- **📊 Intelligence Dashboard**: Track contract history and visualize risk distribution across your legal portfolio.

---

## 🛠️ Tech Stack
- **Frontend**: React + Vite, Tailwind CSS, Framer Motion (Animations), Three.js (3D Visuals).
- **Backend**: FastAPI (Python), Sentence-Transformers (NLP), PyMuPDF (Parser).
- **Database**: Supabase (Postgres) with Row Level Security (RLS).
- **AI/LLM**: Support for OpenRouter (GPT-4o), Groq (Llama 3.3), and Ollama.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- Node.js 18+

### 2. Installation
```bash
# Clone the repo
git clone https://github.com/Nitya-Kalola/CogniClause.git
cd CogniClause

# Run the automated setup
npm run setup
```

### 3. Configuration
Copy `.env.example` to `.env` in both `frontend` and `backend` directories and fill in your Supabase and LLM credentials.

For production, configure these values in the Vercel and Render service settings:

- **Vercel (frontend):** `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, and `VITE_API_BASE`. The API base must be the deployed Render backend URL.
- **Render (backend):** `SUPABASE_URL`, `SUPABASE_KEY` (the Supabase service role key), `ALLOWED_ORIGINS` (the exact Vercel site origin), and `OPENROUTER_API_KEY` for AI suggestions.
- Render's Python version is pinned to `3.10.13` in the repository root. If the service has a `PYTHON_VERSION` environment variable, set it to `3.10.13`; Render gives that variable precedence over `.python-version`.
- Keep `SUPABASE_KEY` and `OPENROUTER_API_KEY` only in Render's secret environment settings. The frontend key is public and must be the Supabase anon/publishable key.
- In Supabase Authentication, enable Email and the OAuth providers you use. Set the Vercel site as the Site URL and add it to Redirect URLs. OAuth providers also need Supabase's callback URL in their provider settings.
- Keep Row Level Security enabled on `contracts` and use policies that restrict reads to rows where `user_id = auth.uid()`.

### 4. Run Development
```bash
npm run dev
```

---

## 🔒 Security
CogniClause is built with privacy in mind. Using Supabase RLS ensures that your legal documents are only visible to you. For maximum privacy, you can switch the backend provider to **Ollama** to run logic entirely on your own hardware.
