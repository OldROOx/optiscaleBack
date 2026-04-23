from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Producto, MovimientoCaja

router = APIRouter(prefix="/api", tags=["Inventario y Caja"])

@router.get("/productos")
def get_productos(db: Session = Depends(get_db)):
    return db.query(Producto).all()

@router.get("/caja")
def get_caja(db: Session = Depends(get_db)):
    return db.query(MovimientoCaja).all()

@router.post("/caja")
def registrar_movimiento(concepto: str, monto: float, tipo: str, db: Session = Depends(get_db)):
    nuevo_mov = MovimientoCaja(concepto=concepto, monto=monto, tipo=tipo)
    db.add(nuevo_mov)
    db.commit()
    return {"message": "Registrado"}