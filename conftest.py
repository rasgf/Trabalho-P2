import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ["TESTING"] = "1"
from main import app, get_db, Base

# Conexão com o banco de testes que roda no docker-compose (porta 5433)
SQLALCHEMY_DATABASE_URL = "postgresql://test_user:test_password@localhost:5433/posturedb_test"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def client():
    # Setup: Cria as tabelas antes do teste
    Base.metadata.create_all(bind=engine)
    
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
            
    # Sobrescreve a dependência do banco para usar o banco de testes
    app.dependency_overrides[get_db] = override_get_db
    
    # Entrega o client para o teste
    with TestClient(app) as c:
        yield c
        
    # Teardown: Limpa as tabelas após o teste (Garante isolamento perfeito)
    Base.metadata.drop_all(bind=engine)
