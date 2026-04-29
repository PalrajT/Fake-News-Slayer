# Fake News Slayer

Lightweight Flask app for headline-level fake-news detection. Combines a TF-IDF + LogisticRegression model with simple, explainable heuristic signals for robustness and explainability.

Quick start (recommended inside a virtualenv):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python FakeNewsSlayer.py   # generate CSVs and train model
python app.py
```

Run tests:

```powershell
pip install -r requirements.txt
pip install pytest
pytest
```

CI: a GitHub Actions workflow is included at `.github/workflows/ci.yml`.
