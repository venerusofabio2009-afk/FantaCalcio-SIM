FantaCalcio-SIM

Un'app di esempio per gestire tornei di calcio (backend Flask + SQLite + template semplice).

Quick start

1. Creare un virtualenv e installare dipendenze:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Avviare l'app:

```bash
python run.py
```

3. Aprire il browser su http://127.0.0.1:5000

Files principali:
- `app/` : codice Flask e modelli SQLAlchemy
- `templates/` : template Jinja2 per interfaccia minima
- `static/` : risorse statiche (CSS)

Vuoi che aggiunga API REST extra o una UI React più completa? Rispondi e procedo.

API REST

- Gli endpoint JSON sono disponibili sotto `/api/*`.
- Per modificare dati via API invia header `X-API-Key` con valore dell'env var `API_KEY` (default `devkey`).

Client

- È presente un client minimale in `static/frontend.html` che usa React via CDN per consumare le API.

Frontend Vite (opzionale)

- C'è una versione client completa in `frontend/` basata su Vite + React. Per eseguire il client:

```bash
cd frontend
npm install
npm run dev
```

Testing

- Eseguire i test con `pytest`.

Documentazione API

- La documentazione Swagger è disponibile su `http://127.0.0.1:5000/docs` dopo l'avvio del server.

Autenticazione

- Usa `/api/auth/register` e `/api/auth/login` per ottenere un `access_token` JWT. Il token va inviato con l'header `Authorization: Bearer <token>` per le operazioni di scrittura.



