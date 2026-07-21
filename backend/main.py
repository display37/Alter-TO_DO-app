from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import all API routers
from app.api.auth import router as auth_router
from app.api.todo_lists import router as todo_list_router
from app.api.todo_items import router as todo_item_router
from app.api.tags import router as tag_router
from app.api.stats import router as stats_router
from app.api.share import router as share_router

app = FastAPI(
    title="Todo App API",
    description="A Production-Ready Todo Application built with FastAPI",
    version="1.0.0",
)

# CORS Configuration
origins = [
    "http://localhost:5173",   # React (Vite)
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(auth_router)
app.include_router(todo_list_router)
app.include_router(todo_item_router)
app.include_router(tag_router)
app.include_router(stats_router)
app.include_router(share_router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "🚀 Todo App API is running successfully!",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Todo App API",
    }