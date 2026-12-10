# LOADORA Backend

Python FastAPI + PostgreSQL backend for LOADORA freight management platform.

## Features

- **Authentication**: JWT-based user authentication with role-based access
- **User Management**: User registration, profiles, trust scores
- **Company Management**: Company accounts with verification and sponsorship
- **Load Management**: Full CRUD for freight loads with advanced search/filtering
- **Vehicle Management**: Vehicle listings with availability tracking
- **Bidding System**: Load/vehicle matching with bid acceptance/rejection
- **Messaging**: Real-time messaging between users
- **Notifications**: System and user notifications
- **Route Management**: Route creation and optimization
- **Admin Panel**: Full admin control with stats, user management, content moderation

## Tech Stack

- FastAPI 0.104
- SQLAlchemy 2.0
- PostgreSQL
- JWT Authentication
- Pydantic validation

## Setup

1. Install PostgreSQL and create database:
```bash
createdb loadora
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. Initialize database:
```bash
python seed.py
```

5. Run server:
```bash
uvicorn main:app --reload --port 8000
```

## API Documentation

Once running, open the shared web interface at http://localhost:8000/app/. It lists active loads and lets registered users publish loads to the configured database.

For API documentation, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Default Accounts

- **Admin**: admin@loadora.com / admin123
- **Demo User**: demo@loadora.com / demo123

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Loads
- `GET /api/loads/` - Search loads (with filters)
- `POST /api/loads/` - Create load
- `GET /api/loads/{id}` - Get load details
- `PUT /api/loads/{id}` - Update load
- `DELETE /api/loads/{id}` - Delete load
- `POST /api/loads/{id}/favorite` - Toggle favorite

### Vehicles
- `GET /api/vehicles/` - Search vehicles
- `POST /api/vehicles/` - Create vehicle
- `GET /api/vehicles/{id}` - Get vehicle details
- `PUT /api/vehicles/{id}` - Update vehicle
- `DELETE /api/vehicles/{id}` - Delete vehicle

### Bids
- `POST /api/bids/` - Create bid
- `GET /api/bids/load/{load_id}` - Get load bids
- `PUT /api/bids/{id}/accept` - Accept bid
- `PUT /api/bids/{id}/reject` - Reject bid

### Messages
- `POST /api/messages/` - Send message
- `GET /api/messages/` - Get messages
- `PUT /api/messages/{id}/read` - Mark as read
- `GET /api/messages/unread/count` - Get unread count

### Notifications
- `GET /api/notifications/` - Get notifications
- `PUT /api/notifications/{id}/read` - Mark as read
- `PUT /api/notifications/read-all` - Mark all as read
- `GET /api/notifications/unread/count` - Get unread count

### Routes
- `GET /api/routes/` - Search routes
- `POST /api/routes/` - Create route
- `POST /api/routes/optimize` - Optimize route

### Users
- `GET /api/users/me` - Get profile
- `PUT /api/users/me` - Update profile
- `GET /api/users/{id}` - Get user

### Admin
- `GET /api/admin/stats` - Get platform stats
- `GET /api/admin/users` - List users
- `PUT /api/admin/users/{id}/toggle-active` - Toggle user active
- `GET /api/admin/loads` - List all loads
- `DELETE /api/admin/loads/{id}` - Delete load
- `GET /api/admin/companies` - List companies
- `PUT /api/admin/companies/{id}/sponsor` - Toggle sponsor

## License

MIT

## Approved partner feeds

Start FastAPI once against the intended database to initialize the tables. Configure only feeds whose publisher authorizes redistribution and whose active LOADORA company account has agreed to own the imported listings.

```bash
export LOADORA_APPROVED_FEEDS='{"partner":{"url":"https://partner.example.org/loads.json","owner_id":42}}'
python import_feeds.py
# Or run as a supervised worker, polling every 15 minutes:
python import_feeds.py --interval 900
```

Each feed is a JSON array of `LoadCreate` objects with a stable, unique `external_id` per listing and a positive `weight`. Feed identifiers and external IDs prevent repeat imports, including after an imported listing is removed. The worker imports new entries. An existing listing is managed through LOADORA after publication.
