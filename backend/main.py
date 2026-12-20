from dotenv import load_dotenv
import os
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import routes_contracts, routes_health, routes_optimization

app = FastAPI(title="CogniClause API")

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]


app.add_middleware(
    CORSMiddleware,
    # API authentication uses Supabase bearer tokens, not cross-site cookies.
    allow_origins=allowed_origins or ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
app.include_router(routes_health.router, prefix="/health", tags=["Health"])
app.include_router(routes_contracts.router, prefix="/contracts", tags=["Contracts"])
app.include_router(routes_optimization.router, prefix="/optimize", tags=["Optimization"])

@app.get("/")
def root():
    return {"message": "Welcome to CogniClause Backend"}
