from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import admin, auth, query
from .database import init_db
from .services.azure_search import azure_search_service
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Norwegian Educational Regulations RAG System")

# Configure CORS
origins = [
    "http://localhost:5173",  # Vite dev server
    "http://localhost:5174",  # Vite dev server (alternate port)
    "http://localhost:3000",
    "https://witty-bush-0e4191803.6.azurestaticapps.net",  # Azure Static Web Apps (production)
    "https://witty-bush-0e4191803-preview.westeurope.6.azurestaticapps.net",  # Azure Static Web Apps (preview)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(query.router)

@app.on_event("startup")
async def on_startup():
    # Database tables are created by Alembic migrations in startup.sh
    # Create or update Azure Cognitive Search index schema
    try:
        azure_search_service.create_or_update_index()
        logger.info("Azure Cognitive Search index schema initialized successfully")
    except Exception as e:
        logger.warning(f"Failed to initialize Azure Cognitive Search index: {str(e)}")
        logger.warning("Continuing without Azure Search - API endpoints may not work properly")
        # Don't raise - allow the app to start for development

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/")
async def root():
    return {"message": "Welcome to the Norwegian Educational Regulations RAG System API"}
