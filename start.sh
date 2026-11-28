#!/bin/bash
# Starts TraceMed AI on your computer: backend + frontend.
# Run:  ./start.sh     then open http://localhost:5173
# Stop: press Ctrl+C

cd "$(dirname "$0")"

# 1. Python environment (first run only)
if [ ! -d venv ]; then
  echo "Setting up Python environment (first time only)..."
  python3 -m venv venv
fi
venv/bin/python -m pip install -q -r requirements.txt

# 2. Frontend packages (first run only)
if [ ! -d frontend/node_modules ]; then
  echo "Installing frontend packages (first time only)..."
  npm --prefix frontend install --no-fund --no-audit
fi

if [ ! -f .env ]; then
  echo "Note: no .env file. Copy .env.example to .env and add GEMINI_API_KEY for AI features."
fi

# 3. Start both; stop both when you press Ctrl+C
export DATABASE_URL="sqlite:///./tracemed_app.db"
venv/bin/python -m uvicorn app.main:app --port 8000 &
BACKEND=$!
trap 'kill $BACKEND 2>/dev/null' EXIT

echo ""
echo "TraceMed AI is starting. Open http://localhost:5173 in your browser."
echo "Press Ctrl+C to stop."
echo ""
npm --prefix frontend run dev
