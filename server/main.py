from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.database.main_db import init_db
from src.auth.routes import auth_router
from src.routines.routes import routine_router
from src.tasks.routes import task_router
from src.database.redis import redis_connection
from pathlib import Path

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application startup")
    await init_db()
    await redis_connection()
    yield
    print("Application shutdown")



version = "1"
app = FastAPI(version=version,title="Blurz Routine service",
              description="a high performance routine web service",
              lifespan=lifespan,
              redoc_url=f"/api/{version}/redocs",
              docs_url=f"/api/{version}/docs",
              contact={"email":"[EMAIL_ADDRESS]"},
                          
 ) 

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=f"/api/{version}/auth",tags="auth") 
app.include_router(routine_router, prefix=f"/api/{version}/routines",tags="routines") 
app.include_router(task_router, prefix=f"/api/{version}/tasks",tags="tasks") 

# Serve uploaded files (profile images, etc.)
UPLOADS_DIR = Path(__file__).resolve().parent / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")