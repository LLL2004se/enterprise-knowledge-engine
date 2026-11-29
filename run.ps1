$ErrorActionPreference = 'Stop'
if (-not (Test-Path '.venv')) { py -3.11 -m venv .venv }
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/generate_data.py
python -m app.ingest
python -m uvicorn app.main:app --reload
