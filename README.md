# AI Code Evaluator API

A FastAPI-based code review service powered by Groq (`openai/gpt-oss-120b`) that analyzes code snippets and returns structured review feedback.

## Features
- **Code Analysis (`POST /analyze`)**: Evaluates code for bugs, edge cases, security/performance concerns, and improvements.

- **Feedback Language Support**: Supports English (`en`) and Arabic (`ar`) review output.
- **Interactive API Docs**: Built-in Swagger UI available at https://ai-code-evaluator-x5s0.onrender.com/docs

## Setup & Run

1. Install dependencies:
```bash
pip install -r requirements.txt
