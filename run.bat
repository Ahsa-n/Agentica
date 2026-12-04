@echo off
cd /d "%~dp0"
rem One-time: fetch the knowledge-base reranker (~90 MB) so Agentica works fully offline afterwards.
rem Does nothing when it is already in data\models.
python kb.py --download-if-missing
python server.py --open %*
