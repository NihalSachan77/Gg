# GuildGlory Railway Safe Panel

This is a minimal, authenticated, read-only Railway web panel.
It intentionally does not include or load the Android-compiled game engine,
account-creation modules, bot-generation controls, or guild automation.

## Railway setup

Build command (optional; Railpack detects requirements.txt):
    pip install -r requirements.txt

Start command:
    gunicorn --bind 0.0.0.0:$PORT web_pannel:app

Add these Railway service variables before opening the panel:
    PANEL_USER=admin
    PANEL_PASSWORD=<choose a long, unique password>

Python version is pinned to 3.13 because the original uploaded bytecode files
have Python 3.13 magic headers. This safe panel itself uses ordinary Python
source and Flask.

Public health endpoint:
    /health

The home page requires HTTP Basic Authentication.
