DEVELOPER-ZONE BY ANURAG SINGH 

# uv install karke exact Python 3.11 .venv banayein
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.11
uv venv --python 3.11 .venv
source .venv/bin/activate
uv pip install -r requirements.txt

source .venv/bin/activate
PYTHONPATH=.:app_payload:engine python run_cli.py



