from fastapi import FastAPI

from admin.routers.blocked_dates import router as blocked_dates_router
from admin.routers.bookings import router as bookings_router
from admin.routers.calendar import router as calendar_router
from admin.routers.excursions import router as excursions_router
from admin.routers.users import router as users_router

app = FastAPI(title="GAC Voyage Admin")

app.include_router(excursions_router)
app.include_router(bookings_router)
app.include_router(blocked_dates_router)
app.include_router(calendar_router)
app.include_router(users_router)


@app.get("/")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
