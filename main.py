from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, pacientes, consultas

# Crear tablas si no existen (en dev; en prod usar schema.sql)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OptiScale API",
    description="API para registro y evolución de graduación visual — Ópticas",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción poner el dominio del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(pacientes.router)
app.include_router(consultas.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "app": "OptiScale API",
        "version": "1.0.0",
        "docs": "/docs",
    }
