from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Date

Base = declarative_base()

class Catequizando(Base):
    __tablename__ = 'Catequizando'
    __table_args__ = {'schema': 'dbo'}
    catequizandoId = Column(Integer, primary_key=True, autoincrement=False, nullable=False)
    nombreCatequizando = Column('nombreCatequizando', String(50))
    apellidoCatequizando = Column('apellidoCatequizando', String(50))
    fechaNacimientoCatequizando = Column('fechaNacimientoCatequizando', Date)
    genero = Column('genero', String(50))
    direccionCatequizando = Column('direccionCatequizando', String(100))
    telefonoCatequizando = Column('telefonoCatequizando', Integer)
    emailCatequizando = Column('emailCatequizando', String(50))
    nombrePadre = Column('nombrePadre', String(100))
    nombreMadre = Column('nombreMadre', String(100))
    estado = Column('estado', String(50))
