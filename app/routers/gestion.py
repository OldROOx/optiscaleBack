from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import models
from app.schemas import schemas

# IMPORTANTE: Asegúrate de importar tu función para obtener al usuario actual.
# Dependiendo de tu código, suele estar en auth.py
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/gestion", tags=["Gestión"])

@router.get("/inventario", response_model=List[schemas.ProductoRead])
def listar_inventario(db: Session = Depends(get_db), current_user: models.Usuario = Depends(get_current_user)):
    return db.query(models.Producto).filter(models.Producto.usuario_id == current_user.id).all()

@router.post("/inventario", response_model=schemas.ProductoRead)
def crear_producto(item: schemas.ProductoBase, db: Session = Depends(get_db), current_user: models.Usuario = Depends(get_current_user)):
    db_item = models.Producto(**item.dict(), usuario_id=current_user.id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.get("/caja", response_model=List[schemas.MovimientoCajaRead])
def listar_caja(db: Session = Depends(get_db), current_user: models.Usuario = Depends(get_current_user)):
    return db.query(models.MovimientoCaja).filter(models.MovimientoCaja.usuario_id == current_user.id).order_by(models.MovimientoCaja.id.desc()).all()

@router.post("/caja", response_model=schemas.MovimientoCajaRead)
def registrar_caja(mov: schemas.MovimientoCajaBase, db: Session = Depends(get_db), current_user: models.Usuario = Depends(get_current_user)):
    db_mov = models.MovimientoCaja(**mov.dict(), usuario_id=current_user.id)
    db.add(db_mov)
    db.commit()
    db.refresh(db_mov)
    return db_mov