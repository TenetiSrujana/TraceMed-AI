# 🩺 TraceMed AI

AI-powered Medical Requirement Traceability & Test Case Generation Platform.

---

## 📌 Overview

TraceMed AI automates the process of analyzing medical device requirement documents. It extracts requirements from PDF files, organizes them into a hierarchical structure, stores them in a database, and generates AI-powered software validation test cases.

The platform helps QA teams reduce manual effort, improve requirement traceability, and accelerate medical device software validation.

---

## ✨ Features

- 📄 Upload medical requirement PDFs
- 📑 Automatic requirement extraction
- 🌳 Requirement hierarchy generation
- 💾 SQLite database storage
- 🤖 AI-powered test case generation using Gemini
- 🔗 Requirement traceability
- 📖 Interactive Swagger API documentation

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| Backend | FastAPI |
| Language | Python |
| Database | SQLite |
| AI | Google Gemini API |
| PDF Parsing | PyMuPDF |
| API Testing | Swagger UI |

---

## 📂 Project Structure

```
TraceMed-AI/
│
├── app/
│   ├── api/
│   ├── database/
│   ├── parser/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
│
├── data/
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/TenetiSrujana/TraceMed-AI.git
```

Move into the project

```bash
cd TraceMed-AI
```

Create a virtual environment

```bash
python -m venv venv
```

Activate it

### macOS/Linux

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=YOUR_API_KEY
```

---

## ▶️ Run the Application

```bash
uvicorn app.main:app --reload
```

Open Swagger UI

```
http://127.0.0.1:8000/docs
```

---

## 📡 API Endpoints

### Upload PDF

```
POST /upload
```

Uploads and parses a medical requirement PDF.

---

### Generate Test Cases

```
POST /generate/{document_id}
```

Generates AI-based validation test cases for extracted requirements.

---

### Health Check

```
GET /
```

Returns the application status.

---

## 🔄 Workflow

1. Upload PDF
2. Extract Requirements
3. Build Requirement Hierarchy
4. Store in SQLite Database
5. Generate AI Test Cases
6. Maintain Requirement Traceability

---

## 🚀 Future Enhancements

- Export test cases to Excel
- Support multiple document versions
- Requirement comparison dashboard
- User authentication
- Cloud database integration
- CI/CD deployment

---
## Known Limitations

- AI-generated test cases require a valid Google Gemini API key.
- If the API quota is exhausted, the generation endpoint completes successfully but no test cases are generated.
  
---

## 👩‍💻 Author

**Teneti Srujana**

GitHub: https://github.com/TenetiSrujana
