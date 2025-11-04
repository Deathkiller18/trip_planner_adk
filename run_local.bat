\
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
copy /Y .env.example .env
adk web app.py
