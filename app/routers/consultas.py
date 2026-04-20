from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.models import Usuario, Paciente, Consulta
from app.schemas.schemas import (
    ConsultaCreate, ConsultaOut, OjoRx, DiagnosticoSchema,
    EvolucionOut, CambioOjo, PacienteOut,
)
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/consultas", tags=["Consultas"])


def consulta_to_out(c: Consulta) -> dict:
    return {
        "id": c.id,
        "paciente_id": c.paciente_id,
        "fecha_consulta": c.fecha_consulta,
        "sucursal": c.sucursal,
        "od": OjoRx(esfera=float(c.od_esfera), cilindro=float(c.od_cilindro), eje=c.od_eje, adicion=float(c.od_adicion)),
        "oi": OjoRx(esfera=float(c.oi_esfera), cilindro=float(c.oi_cilindro), eje=c.oi_eje, adicion=float(c.oi_adicion)),
        "diagnostico": DiagnosticoSchema(
            miopia=c.dx_miopia, hipermetropia=c.dx_hipermetropia,
            astigmatismo=c.dx_astigmatismo, anisometropia=c.dx_anisometropia,
            presbicia=c.dx_presbicia, ambliopia=c.dx_ambliopia,
        ),
        "observaciones": c.observaciones,
        "creado_en": c.creado_en,
    }


@router.get("/paciente/{paciente_id}", response_model=List[ConsultaOut])
def listar_por_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id, Paciente.usuario_id == usuario.id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    consultas = (
        db.query(Consulta)
        .filter(Consulta.paciente_id == paciente_id)
        .order_by(Consulta.fecha_consulta.desc())
        .all()
    )
    return [consulta_to_out(c) for c in consultas]


@router.get("/{consulta_id}", response_model=ConsultaOut)
def obtener(consulta_id: int, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    c = db.query(Consulta).filter(Consulta.id == consulta_id, Consulta.usuario_id == usuario.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")
    return consulta_to_out(c)


@router.post("/", response_model=ConsultaOut, status_code=201)
def crear(data: ConsultaCreate, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    paciente = db.query(Paciente).filter(Paciente.id == data.paciente_id, Paciente.usuario_id == usuario.id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    consulta = Consulta(
        paciente_id=data.paciente_id,
        usuario_id=usuario.id,
        fecha_consulta=data.fecha_consulta,
        sucursal=data.sucursal,
        od_esfera=data.od.esfera,
        od_cilindro=data.od.cilindro,
        od_eje=data.od.eje,
        od_adicion=data.od.adicion,
        oi_esfera=data.oi.esfera,
        oi_cilindro=data.oi.cilindro,
        oi_eje=data.oi.eje,
        oi_adicion=data.oi.adicion,
        dx_miopia=data.diagnostico.miopia,
        dx_hipermetropia=data.diagnostico.hipermetropia,
        dx_astigmatismo=data.diagnostico.astigmatismo,
        dx_anisometropia=data.diagnostico.anisometropia,
        dx_presbicia=data.diagnostico.presbicia,
        dx_ambliopia=data.diagnostico.ambliopia,
        observaciones=data.observaciones,
    )
    db.add(consulta)
    db.commit()
    db.refresh(consulta)
    return consulta_to_out(consulta)


@router.delete("/{consulta_id}", status_code=204)
def eliminar(consulta_id: int, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    c = db.query(Consulta).filter(Consulta.id == consulta_id, Consulta.usuario_id == usuario.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")
    db.delete(c)
    db.commit()


# ── Evolución: compara las 2 consultas más recientes ──

def calc_pct(old: float, new: float) -> float:
    if old == 0 and new == 0:
        return 0.0
    if old == 0:
        return 100.0 if new > 0 else -100.0
    return ((new - old) / abs(old)) * 100

def get_status(pct: float) -> str:
    if pct <= 0:
        return "estable"
    if abs(pct) <= 25:
        return "leve"
    return "notable"


@router.get("/evolucion/{paciente_id}", response_model=EvolucionOut)
def evolucion(paciente_id: int, db: Session = Depends(get_db), usuario: Usuario = Depends(get_current_user)):
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id, Paciente.usuario_id == usuario.id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    consultas = (
        db.query(Consulta)
        .filter(Consulta.paciente_id == paciente_id)
        .order_by(Consulta.fecha_consulta.desc())
        .limit(2)
        .all()
    )

    if len(consultas) < 2:
        raise HTTPException(status_code=400, detail="Se necesitan al menos 2 consultas para calcular evolución")

    actual = consultas[0]
    anterior = consultas[1]

    def build_cambio(ant, act, campo_esf, campo_cil, campo_eje):
        esf_ant = float(getattr(ant, campo_esf))
        esf_act = float(getattr(act, campo_esf))
        cil_ant = float(getattr(ant, campo_cil))
        cil_act = float(getattr(act, campo_cil))
        eje_ant = getattr(ant, campo_eje)
        eje_act = getattr(act, campo_eje)
        delta_esf = esf_act - esf_ant
        delta_cil = cil_act - cil_ant
        pct_esf = calc_pct(esf_ant, esf_act)
        pct_cil = None if (cil_ant == 0 and cil_act == 0) else calc_pct(cil_ant, cil_act)
        return CambioOjo(
            esf_anterior=esf_ant, esf_actual=esf_act,
            delta_esfera=round(delta_esf, 2), pct_esfera=round(pct_esf, 1),
            cil_anterior=cil_ant, cil_actual=cil_act,
            delta_cilindro=round(delta_cil, 2),
            pct_cilindro=round(pct_cil, 1) if pct_cil is not None else None,
            eje_anterior=eje_ant, eje_actual=eje_act,
            status_esfera=get_status(pct_esf),
            status_cilindro="sin_cambio" if pct_cil is None else get_status(pct_cil),
        )

    total_consultas = db.query(func.count(Consulta.id)).filter(Consulta.paciente_id == paciente.id).scalar()
    pac_data = {c.key: getattr(paciente, c.key) for c in paciente.__table__.columns}
    pac_data["total_consultas"] = total_consultas

    return EvolucionOut(
        paciente=pac_data,
        consulta_anterior=consulta_to_out(anterior),
        consulta_actual=consulta_to_out(actual),
        od=build_cambio(anterior, actual, "od_esfera", "od_cilindro", "od_eje"),
        oi=build_cambio(anterior, actual, "oi_esfera", "oi_cilindro", "oi_eje"),
    )
