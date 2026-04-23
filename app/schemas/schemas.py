from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime


# ── Auth ──

class UsuarioRegistro(BaseModel):
    nombre: str
    email: EmailStr
    password: str
    sucursal: Optional[str] = None

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UsuarioOut(BaseModel):
    id: int
    nombre: str
    email: str
    sucursal: Optional[str]
    rol: str
    creado_en: datetime

    class Config:
        from_attributes = True


# ── Pacientes ──

class PacienteCreate(BaseModel):
    nombre: str
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    fecha_nacimiento: Optional[date] = None
    expediente: Optional[str] = None
    notas: Optional[str] = None

class PacienteUpdate(BaseModel):
    nombre: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    fecha_nacimiento: Optional[date] = None
    expediente: Optional[str] = None
    notas: Optional[str] = None

class PacienteOut(BaseModel):
    id: int
    nombre: str
    telefono: Optional[str]
    email: Optional[str]
    fecha_nacimiento: Optional[date]
    expediente: Optional[str]
    notas: Optional[str]
    creado_en: datetime
    total_consultas: Optional[int] = 0

    class Config:
        from_attributes = True


# ── Consultas ──

class DiagnosticoSchema(BaseModel):
    miopia: bool = False
    hipermetropia: bool = False
    astigmatismo: bool = False
    anisometropia: bool = False
    presbicia: bool = False
    ambliopia: bool = False

class OjoRx(BaseModel):
    esfera: float = 0
    cilindro: float = 0
    eje: int = 0
    adicion: float = 0

class ConsultaCreate(BaseModel):
    paciente_id: int
    fecha_consulta: date
    sucursal: Optional[str] = None
    od: OjoRx = OjoRx()
    oi: OjoRx = OjoRx()
    diagnostico: DiagnosticoSchema = DiagnosticoSchema()
    observaciones: Optional[str] = None

class ConsultaOut(BaseModel):
    id: int
    paciente_id: int
    fecha_consulta: date
    sucursal: Optional[str]
    od: OjoRx
    oi: OjoRx
    diagnostico: DiagnosticoSchema
    observaciones: Optional[str]
    creado_en: datetime

    class Config:
        from_attributes = True


# ── Evolución (reporte comparativo) ──

class CambioOjo(BaseModel):
    esf_anterior: float
    esf_actual: float
    delta_esfera: float
    pct_esfera: float
    cil_anterior: float
    cil_actual: float
    delta_cilindro: float
    pct_cilindro: Optional[float]
    eje_anterior: int
    eje_actual: int
    status_esfera: str
    status_cilindro: str

class EvolucionOut(BaseModel):
    paciente: PacienteOut
    consulta_anterior: ConsultaOut
    consulta_actual: ConsultaOut
    od: CambioOjo
    oi: CambioOjo

class ProductoBase(BaseModel):
    nombre: str
    categoria: Optional[str] = "General"
    precio: float
    stock: int

class ProductoRead(ProductoBase):
    id: int
    class Config:
        from_attributes = True

class MovimientoCajaBase(BaseModel):
    concepto: str
    monto: float
    tipo: str

class MovimientoCajaRead(MovimientoCajaBase):
    id: int
    fecha: datetime
    class Config:
        from_attributes = True