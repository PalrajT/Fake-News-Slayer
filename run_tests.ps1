Write-Host "Installing test dependencies and running pytest..."
python -m pip install -r requirements.txt
python -m pip install pytest
pytest -q
