# LOADORA — Global Freight Network

Premium dark dashboard for freight/logistics load management. Full-stack platform with Python FastAPI backend and Electron desktop app.

## Features

### P0 — Core System
- **Persistent Database**: PostgreSQL with SQLAlchemy ORM
- **User Authentication**: JWT-based auth with role-based access (user, company, admin)
- **Company Accounts**: Firm management with verification and trust scores
- **Load Management**: Full CRUD with advanced search and filtering
- **API Security**: Bearer token authentication, CORS, input validation

### P1 — Logistics Features
- **Vehicle Listings**: Vehicle management with availability tracking
- **Load/Vehicle Matching**: Bidding system with acceptance/rejection
- **Return Loads**: Special flag for return cargo optimization
- **Route Management**: Route creation and optimization
- **Real-time Notifications**: System and user notifications
- **Messaging**: Direct messaging between users
- **Smart Features**: Trust scores, route optimization, sponsored listings

### Platform Features
- **Admin Panel**: Full platform control with stats and moderation
- **Sponsored Companies**: Advertising and sponsorship system
- **Trust Score System**: User and company reputation tracking
- **Advanced Filtering**: Multi-criteria search for loads and vehicles

## Tech Stack

### Backend
- Python 3.11+
- FastAPI 0.104
- SQLAlchemy 2.0
- PostgreSQL
- JWT Authentication
- Pydantic validation

### Frontend
- Electron 28 (Windows desktop)
- HTML / CSS / JavaScript (vanilla)
- Inter font, Font Awesome icons
- Dark theme with amber accent

## Project Structure

```
loadora/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── routers/     # API endpoints
│   │   ├── auth.py      # Authentication
│   │   └── database.py  # Database config
│   ├── main.py          # FastAPI app
│   ├── seed.py          # Demo data seeder
│   └── requirements.txt
├── src/                 # Frontend source
│   ├── api.js           # API client
│   ├── app.js           # Application logic
│   └── styles.css       # Styles
├── index.html           # Main HTML
├── main.js              # Electron main
├── preload.js           # Electron preload
└── package.json         # Node dependencies
```

## Setup

### Backend

1. Install PostgreSQL and create database:
```bash
createdb loadora
```

2. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. Initialize database with demo data:
```bash
python seed.py
```

5. Run backend server:
```bash
uvicorn main:app --reload --port 8000
```

API documentation: http://localhost:8000/docs

### Frontend

1. Install Node dependencies:
```bash
npm install
```

2. Run Electron app:
```bash
npm start
```

For the shared browser workspace, open http://127.0.0.1:8000/app/ while FastAPI is running.

The Windows app tries the same local server at startup and opens the local workspace if it is unavailable. The **LOADORA** menu lets you reconnect or switch workspaces. To connect to a deployed server, launch the installed app with the `LOADORA_SERVER_URL` environment variable set to the server's HTTPS origin. For example, in PowerShell:

```powershell
$env:LOADORA_SERVER_URL = 'https://loadora.example.com'
& 'C:\Path\To\LOADORA.exe'
```

Local listings stay in the local workspace. Listings published in the shared workspace use the configured server's PostgreSQL database.

## Default Accounts

- **Admin**: admin@loadora.com / admin123
- **Demo User**: demo@loadora.com / demo123

## API Endpoints

See [backend/README.md](backend/README.md) for full API documentation.

## Self-hosted preview

Copy `.env.deploy.example` to `.env`. Generate and store two independent secrets using `python -c "import secrets; print(secrets.token_hex(32))"`, then fill in `POSTGRES_PASSWORD` and `SECRET_KEY`.

```bash
docker compose up --build --wait
docker compose exec api python create_admin.py --email operator@example.org --username operator
```

The web preview is at http://127.0.0.1:8000/app/. PostgreSQL data lives in the Compose volume. The Windows app can connect to the same preview on this computer. For remote clients, put an HTTPS reverse proxy in front of the API and pass its HTTPS origin through `LOADORA_SERVER_URL`.

Set `ROUTING_OSRM_URL` to an approved OSRM origin for road routing. To run OSRM with the preview, preprocess a Türkiye OpenStreetMap extract with the OSRM v6.0.0 car profile using `osrm-extract` and `osrm-contract`. Place the resulting `turkey.osrm*` files in `routing-data/` and run `docker compose -f compose.yaml -f compose.osrm.yaml up --build --wait`. The road estimate uses a car profile. Commercial vehicle limits require a suitable routing profile. To enable scheduled partner imports, set `LOADORA_APPROVED_FEEDS` and start the optional worker with `docker compose --profile feeds up -d`.

## Build EXE

```bash
npm run dist
```

## License

MIT
