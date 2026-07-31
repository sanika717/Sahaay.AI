# AI Banking Guide Frontend

## Overview
This frontend provides:
- Document upload + SHA-256 hash computation
- Guided permission-based redirects to government banking portals
- Extraction demo connected to backend `/api/v1/extract`

## Run locally
1. Start the backend:
   ```bash
   cd "c:/Users/sanik/OneDrive/Desktop/Ai assiastant"
   .venv/Scripts/python.exe -m uvicorn app.main:app --reload
   ```
2. Serve the frontend files.
   Option 1: use a simple static server:
   ```bash
   python -m http.server 8080
   ```
   Option 2: use any local web server.
3. Open `http://127.0.0.1:8080` in your browser.

## Notes
- Backend must be running at `http://127.0.0.1:8000`.
- Uploaded documents are hashed client-side and sent to the backend for secure persistence.
- Every redirect to a banking portal asks for user confirmation first.
