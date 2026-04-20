from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.models import Usuario, Paciente, Consulta
from app.schemas.schemas import PacienteCreate, PacienteUpdate, PacienteOut
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/pacientes", tags=["Pacientes"])


def paciente_con_total(p: Paciente, db: Session) -> dict:
    total = db.query(func.count(Consulta.id)).filter(Consulta.paciente_id == p.id).scalar()
    data = {c.key: getattr(p, c.key) for c in p.__table__.columns}
    data["total_consultas"] = total
    return data


@router.get("/", response_model=List[PacienteOut])
def listar(
    buscar: str = Query(None, description="Buscar por nombre o expediente"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    q = db.query(Paciente).filter(Paciente.usuario_id == usuario.id)
    if buscar:
        q = q.filter(
            (Paciente.nombre.ilike(f"%{buscar}%")) | (Paciente.expediente.ilike(f"%{buscar}%"))
        )
    pacientes = q.order_by(Paciente.nombre).offset(skip).limit(limit).all()
    return [paciente_con_total(p, db) for p in pacientes]


@router.get("/{paciente_id}", response_model=PacienteOut)
def obtener(paciente_id: int, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    p = db.query(Paciente).filter(Paciente.id == paciente_id, Paciente.usuario_id == usuario.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return paciente_con_total(p, db)


@router.post("/", response_model=PacienteOut, status_code=201)
def crear(data: PacienteCreate, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    if data.expediente:
        existe = db.query(Paciente).filter(Paciente.expediente == data.expediente).first()
        if existe:
            raise HTTPException(status_code=400, detail="El expediente ya existe")

    paciente = Paciente(**data.model_dump(), usuario_id=usuario.id)
    db.add(paciente)
    db.commit()
    db.refresh(paciente)
    return paciente_con_total(paciente, db)


@router.put("/{paciente_id}", response_model=PacienteOut)
def actualizar(
    paciente_id: int,
    data: PacienteUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    p = db.query(Paciente).filter(Paciente.id == paciente_id, Paciente.usuario_id == usuario.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(p, key, val)
    db.commit()
    db.refresh(p)
    return paciente_con_total(p, db)


@router.delete("/{paciente_id}", status_code=204)
def eliminar(paciente_id: int, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    p = db.query(Paciente).filter(Paciente.id == paciente_id, Paciente.usuario_id == usuario.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    db.delete(p)
    db.commit()
