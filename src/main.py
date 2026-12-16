from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router
from src.config import get_settings
from src.db.session import init_db
from src.mcp.client import mcp_registry
from src.utils.logger import logger

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle event handler for database initialization and MCP tool pre-flight."""
    logger.info(f"[*] Starting {settings.APP_NAME} in '{settings.APP_ENV}' mode...")
    await init_db()
    tools = mcp_registry.list_available_tools()
    logger.info(f"[*] Pre-flight check: {len(tools)} MCP tools discovered and ready.")
    yield
    logger.info("[*] Shutting down AI Client Query Resolution Engine...")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="LangGraph-orchestrated multi-agent system integrated with MCP servers for automated client query resolution.",
    lifespan=lifespan
)

# Enable CORS for frontend clients / dashboards
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register API router
app.include_router(router)


@app.get("/health", tags=["Health"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "mcp_tools_available": len(mcp_registry.list_available_tools()),
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host=settings.HOST, port=settings.PORT, reload=True)
