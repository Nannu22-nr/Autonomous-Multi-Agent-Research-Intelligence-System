#!/bin/sh
export API_BASE_URL="${API_BASE_URL:-http://127.0.0.1:8000}"

uvicorn app.main:app --host 127.0.0.1 --port 8000 &

exec streamlit run frontend/dashboard.py \
  --server.address 0.0.0.0 \
  --server.port "${PORT:-8501}" \
  --server.headless true \
  --browser.gatherUsageStats false
