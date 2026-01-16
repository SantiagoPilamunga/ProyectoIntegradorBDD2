from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Float, Integer, String, Date, Boolean, DateTime

Base = declarative_base()

# =========================
# CATEQUIZANDO (YA EXISTE)
# =========================
class Catequizando(Base):
    __tablename__ = 'Catequizando'
    __table_args__ = {'schema': 'dbo'}

    catequizandoId = Column(Integer, primary_key=True, autoincrement=False)
    nombreCatequizando = Column(String(50))
    apellidoCatequizando = Column(String(50))
    fechaNacimientoCatequizando = Column(Date)
    genero = Column(String(50))
    direccionCatequizando = Column(String(100))
    telefonoCatequizando = Column(Integer)
    emailCatequizando = Column(String(50))
    nombrePadre = Column(String(100))
    nombreMadre = Column(String(100))
    estado = Column(String(50))


# =========================
# CATEQUISTA
# =========================
class Catequista(Base):
    __tablename__ = 'Catequista'
    __table_args__ = {'schema': 'dbo'}

    catequistaId = Column(Integer, primary_key=True, autoincrement=False)
    telefonoCatequista = Column(Integer)
    Usuario_usuarioId = Column(Integer)


# =========================
# PARROQUIA
# =========================
class Parroquia(Base):
    __tablename__ = 'Parroquia'
    __table_args__ = {'schema': 'dbo'}

    parroquiaID = Column(Integer, primary_key=True, autoincrement=False)
    nombreParro = Column(String(100))
    direccionParro = Column(String(150))
    telefonoParro = Column(Integer)
    emailParro = Column(String(100))


# =========================
# NIVEL
# =========================
class Nivel(Base):
    __tablename__ = 'Nivel'
    __table_args__ = {'schema': 'dbo'}

    nivelId = Column(Integer, primary_key=True, autoincrement=False)
    nombreNivel = Column(String(50))
    descripcion = Column(String(150))

# =========================
# USUARIO
# =========================
class Usuario(Base):
    __tablename__ = 'Usuario'
    __table_args__ = {'schema': 'dbo'}

    usuarioId = Column(Integer, primary_key=True, autoincrement=False)
    nombreUsu = Column(String(100))
    apellidoUsu = Column(String(100))
    emailUsu = Column(String(100))
    Parroquia_parroquiaID = Column(Integer)
    Rol_rolId = Column(Integer)

# =========================
# ROL
# =========================
class Rol(Base):
    __tablename__ = 'Rol'
    __table_args__ = {'schema': 'dbo'}

    rolId = Column(Integer, primary_key=True, autoincrement=False)
    nombreRol = Column(String(100))

# =========================
# INSCRIPCION
# =========================
class Inscripcion(Base):
    __tablename__ = 'Inscripcion'
    __table_args__ = {'schema': 'dbo'}

    inscripcionId = Column(Integer, primary_key=True, autoincrement=False)

    cicloInicio = Column(DateTime)
    cicloFin = Column(DateTime)
    fechaInscripcion = Column(Date)
    certificadoGenerado = Column(Boolean)

    Catequizando_catequizandoId = Column(Integer)
    Parroquia_parroquiaID = Column(Integer)
    Nivel_nivelId = Column(Integer)
    Catequista_catequistaId = Column(Integer)

# =========================
# ASISTENCIA
# =========================
class Asistencia(Base):
    __tablename__ = 'Asistencia'
    __table_args__ = {'schema': 'dbo'}

    asistenciaId = Column(Integer, primary_key=True, autoincrement=False)
    fecha = Column(Date)
    estado = Column(String(50))
    observacion = Column(String(200))

    Inscripcion_inscripcionId = Column(Integer)
# =========================
# CERTIFICADO
# =========================
class Certificado(Base):
    __tablename__ = 'Certificado'
    __table_args__ = {'schema': 'dbo'}

    certificadoId = Column(Integer, primary_key=True, autoincrement=False)
    fechaEmision = Column(Date)
    numeroCertificado = Column(String(50))
    Inscripcion_inscripcionId = Column(Integer)
# =========================
# SACRAMENTO
# =========================
class Sacramento(Base):
    __tablename__ = 'Sacramento'
    __table_args__ = {'schema': 'dbo'}

    sacramentoId = Column(Integer, primary_key=True, autoincrement=False)
    tipo = Column(String(50))
    fechaSacramento = Column(Date)
    lugarSacramento = Column(String(150))
    padrinos = Column(String(150))
    Catequizando_catequizandoId = Column(Integer)
# =========================
# EVALUACIÓN
# =========================
class Evaluacion(Base):
    __tablename__ = 'Evaluacion'
    __table_args__ = {'schema': 'dbo'}

    evaluacionId = Column(Integer, primary_key=True, autoincrement=False)
    fechaEvaluacion = Column(Date)
    notaEvaluacion = Column(Float)
    estadoEvaluacion = Column(String(50))
    observacionEvaluacion = Column(String(200))
    Inscripcion_inscripcionId = Column(Integer)

