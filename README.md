# 🎫 Ticket AI Model

Auto-classifies and answers support tickets using rule-based NLP with pattern matching.

---

## 📁 Project Structure

```
ticket-ai/
├── ticket_ai.py      # Core AI model (classifier + knowledge base)
├── server.py         # FastAPI REST API server
├── demo.html         # Interactive web demo (open in browser)
├── requirements.txt  # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### Option A — Python CLI demo
```bash
python ticket_ai.py
```

### Option B — Web API Server
```bash
pip install -r requirements.txt
uvicorn server:app --reload
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### Option C — Open demo.html in browser
No server needed — the demo uses the Anthropic API directly from the browser.

---

## 🗂️ Ticket Grouping

| Category | Covers |
|---|---|
| **Authentication** | Password reset, forgot password |
| **Account Access** | Login failures, wrong password, lockouts |
| **HR / Leave** | Leave balance, remaining days, vacation |
| **Unclassified** | Requires manual agent review |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/classify` | Classify a single ticket |
| `POST` | `/classify/batch` | Classify multiple tickets + group |
| `GET` | `/categories` | List all categories |

### Example Request
```json
POST /classify
{
  "id": 1,
  "text": "I forgot my password, how to reset it?"
}
```

### Example Response
```json
{
  "id": 1,
  "text": "I forgot my password, how to reset it?",
  "category": "Authentication",
  "intent": "Password Reset",
  "confidence": 0.67,
  "answer": "To reset your password:\n1. Go to..."
}
```

---

## 🧠 How It Works

1. **Text Normalization** — lowercase, clean input
2. **Pattern Matching** — regex rules mapped to intents
3. **Scoring** — confidence = matched patterns / total patterns
4. **Knowledge Base Lookup** — best-match key retrieves pre-written answer
5. **Grouping** — tickets grouped by category for agent dashboard

---

## ➕ Adding New Intents

In `ticket_ai.py`:

1. Add entry to `KNOWLEDGE_BASE` dict
2. Add rule with regex patterns to `RULES` list
3. That's it — no retraining needed

---

## 📄 License
MIT — free to use and modify.
