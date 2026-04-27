# GAC Voyage v2

Production-oriented MVP for a Telegram booking platform for Moscow auto excursions.

## Stack
- Python 3.11
- aiogram 3.x bot
- FastAPI admin panel
- PostgreSQL + SQLAlchemy async ORM
- Alembic migrations
- Jinja2 + WeasyPrint PDF contracts
- Docker + docker-compose

## Project structure
- `bot/` — Telegram handlers and FSM states only
- `services/` — business logic
- `db/` — models, schemas, repositories, async session
- `admin/` — FastAPI admin API
- `pdf/` — contract generation
- `utils/` — shared helpers
- `config/` — environment config

## Run locally
1. Copy environment:
   ```bash
   cp .env.example .env
   ```
2. Start infra:
   ```bash
   docker compose up --build
   ```
3. Run migrations:
   ```bash
   docker compose exec bot alembic upgrade head
   ```

## Admin API endpoints
- `GET /excursions`, `POST /excursions`, `PUT /excursions/{id}`, `DELETE /excursions/{id}`
- `GET /bookings`
- `POST /blocked-dates`, `DELETE /blocked-dates/{excursion_id}/{date}`
- `GET /calendar/{excursion_id}?days=30`
- `GET /users`

## Booking flow in bot
1. User chooses excursion from DB
2. User picks date from calculated availability calendar
3. User enters personal data and consent
4. Booking created with anti-overbooking checks
5. Payment record created (cash/mock)
6. Contract PDF generated and sent
