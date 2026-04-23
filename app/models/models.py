from sqlalchemy import Boolean, Date, Text, DECIMAL, Enum, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from datetime import datetime

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    sucursal = Column(String(100))
    rol = Column(Enum("optometrista", "admin"), default="optometrista")
    activo = Column(Boolean, default=True)
    creado_en = Column(TIMESTAMP, server_default=func.now())
    actualizado_en = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    pacientes = relationship("Paciente", back_populates="usuario")
    consultas = relationship("Consulta", back_populates="usuario")


class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    telefono = Column(String(20))
    email = Column(String(150))
    fecha_nacimiento = Column(Date)
    expediente = Column(String(50), unique=True, index=True)
    notas = Column(Text)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    creado_en = Column(TIMESTAMP, server_default=func.now())
    actualizado_en = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    usuario = relationship("Usuario", back_populates="pacientes")
    consultas = relationship("Consulta", back_populates="paciente", order_by="desc(Consulta.fecha_consulta)")


class Consulta(Base):
    __tablename__ = "consultas"

    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    fecha_consulta = Column(Date, nullable=False)
    sucursal = Column(String(100))

    od_esfera = Column(DECIMAL(5, 2), default=0)
    od_cilindro = Column(DECIMAL(5, 2), default=0)
    od_eje = Column(Integer, default=0)
    od_adicion = Column(DECIMAL(5, 2), default=0)

    oi_esfera = Column(DECIMAL(5, 2), default=0)
    oi_cilindro = Column(DECIMAL(5, 2), default=0)
    oi_eje = Column(Integer, default=0)
    oi_adicion = Column(DECIMAL(5, 2), default=0)

    dx_miopia = Column(Boolean, default=False)
    dx_hipermetropia = Column(Boolean, default=False)
    dx_astigmatismo = Column(Boolean, default=False)
    dx_anisometropia = Column(Boolean, default=False)
    dx_presbicia = Column(Boolean, default=False)
    dx_ambliopia = Column(Boolean, default=False)

    observaciones = Column(Text)
    creado_en = Column(TIMESTAMP, server_default=func.now())

    paciente = relationship("Paciente", back_populates="consultas")
    usuario = relationship("Usuario", back_populates="consultas")


class Producto(Base):
    __tablename__ = "productos"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    categoria = Column(String(50))
    precio = Column(DECIMAL(10, 2), default=0.00)
    stock = Column(Integer, default=0)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))

    usuario = relationship("Usuario")


class MovimientoCaja(Base):
    __tablename__ = "caja"
    id = Column(Integer, primary_key=True, index=True)
    concepto = Column(String(200), nullable=False)
    monto = Column(DECIMAL(10, 2), nullable=False)
    tipo = Column(String(20))  # 'ingreso' o 'egreso'
    fecha = Column(TIMESTAMP, server_default=func.now())
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))

    usuario = relationship("Usuario")