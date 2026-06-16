import os
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel

# -------------------------------------
# CONFIGURAÇÃO DO BANCO DE DADOS
# -------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/posturedb")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# -------------------------------------
# MODELOS DO SQLAlchemy (Banco de Dados)
# -------------------------------------
class RegistroPostura(Base):
    __tablename__ = "registros_postura"

    id = Column(Integer, primary_key=True, index=True)
    distancia_cm = Column(Float, nullable=False)
    status_postura = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

# -------------------------------------
# SCHEMAS DO Pydantic (Validação de Dados)
# -------------------------------------
class RegistroPosturaCreate(BaseModel):
    distancia_cm: float
    status_postura: str

class RegistroPosturaResponse(BaseModel):
    id: int
    distancia_cm: float
    status_postura: str
    timestamp: datetime

    class Config:
        orm_mode = True

# -------------------------------------
# INICIALIZAÇÃO DA API
# -------------------------------------
app = FastAPI(title="API Monitoramento de Postura")

@app.on_event("startup")
def startup_event():
    # Cria as tabelas se não existirem (apenas fora do ambiente de testes)
    if not os.getenv("TESTING"):
        Base.metadata.create_all(bind=engine)

# Dependência para pegar a sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------------------
# ROTAS (Endpoints CRUD)
# -------------------------------------

@app.post("/registros", response_model=RegistroPosturaResponse, status_code=201)
def criar_registro(registro: RegistroPosturaCreate, db: Session = Depends(get_db)):
    novo_registro = RegistroPostura(
        distancia_cm=registro.distancia_cm,
        status_postura=registro.status_postura
    )
    db.add(novo_registro)
    db.commit()
    db.refresh(novo_registro)
    return novo_registro

@app.get("/registros", response_model=list[RegistroPosturaResponse])
def listar_registros(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    registros = db.query(RegistroPostura).offset(skip).limit(limit).all()
    return registros

@app.get("/registros/{registro_id}", response_model=RegistroPosturaResponse)
def buscar_registro(registro_id: int, db: Session = Depends(get_db)):
    registro = db.query(RegistroPostura).filter(RegistroPostura.id == registro_id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    return registro

@app.put("/registros/{registro_id}", response_model=RegistroPosturaResponse)
def atualizar_registro(registro_id: int, registro_atualizado: RegistroPosturaCreate, db: Session = Depends(get_db)):
    registro = db.query(RegistroPostura).filter(RegistroPostura.id == registro_id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    registro.distancia_cm = registro_atualizado.distancia_cm
    registro.status_postura = registro_atualizado.status_postura
    
    db.commit()
    db.refresh(registro)
    return registro

@app.delete("/registros/{registro_id}", status_code=204)
def deletar_registro(registro_id: int, db: Session = Depends(get_db)):
    registro = db.query(RegistroPostura).filter(RegistroPostura.id == registro_id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    db.delete(registro)
    db.commit()
    return None
