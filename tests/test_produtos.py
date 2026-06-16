def test_criar_registro_sucesso(client):
    payload = {"distancia_cm": 5.5, "status_postura": "OK"}
    response = client.post("/registros", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["distancia_cm"] == 5.5
    assert data["status_postura"] == "OK"
    assert "id" in data
    assert "timestamp" in data

def test_criar_registro_erro_validacao(client):
    # Passando string no lugar de float para forçar erro 422
    payload = {"distancia_cm": "invalido", "status_postura": "OK"}
    response = client.post("/registros", json=payload)
    assert response.status_code == 422

def test_criar_registro_falta_campo(client):
    # Faltando o status_postura
    payload = {"distancia_cm": 5.5}
    response = client.post("/registros", json=payload)
    assert response.status_code == 422

def test_listar_registros_vazio(client):
    response = client.get("/registros")
    assert response.status_code == 200
    assert response.json() == []

def test_listar_registros_com_dados(client):
    # Cria primeiro
    client.post("/registros", json={"distancia_cm": 10.0, "status_postura": "DEGRADADA"})
    
    response = client.get("/registros")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status_postura"] == "DEGRADADA"

def test_buscar_registro_sucesso(client):
    # Cria primeiro
    create_resp = client.post("/registros", json={"distancia_cm": 12.0, "status_postura": "OK"})
    registro_id = create_resp.json()["id"]
    
    # Busca depois
    response = client.get(f"/registros/{registro_id}")
    assert response.status_code == 200
    assert response.json()["id"] == registro_id
    assert response.json()["distancia_cm"] == 12.0

def test_buscar_registro_nao_encontrado(client):
    response = client.get("/registros/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Registro não encontrado"

def test_atualizar_registro_sucesso(client):
    # Cria primeiro
    create_resp = client.post("/registros", json={"distancia_cm": 8.0, "status_postura": "OK"})
    registro_id = create_resp.json()["id"]
    
    # Atualiza depois
    payload_atualizado = {"distancia_cm": 8.0, "status_postura": "DEGRADADA"}
    response = client.put(f"/registros/{registro_id}", json=payload_atualizado)
    
    assert response.status_code == 200
    assert response.json()["status_postura"] == "DEGRADADA"

def test_atualizar_registro_nao_encontrado(client):
    payload_atualizado = {"distancia_cm": 8.0, "status_postura": "DEGRADADA"}
    response = client.put("/registros/999", json=payload_atualizado)
    assert response.status_code == 404

def test_deletar_registro_sucesso(client):
    # Cria primeiro
    create_resp = client.post("/registros", json={"distancia_cm": 15.0, "status_postura": "OK"})
    registro_id = create_resp.json()["id"]
    
    # Deleta depois
    response = client.delete(f"/registros/{registro_id}")
    assert response.status_code == 204
    
    # Verifica se deletou mesmo
    busca_resp = client.get(f"/registros/{registro_id}")
    assert busca_resp.status_code == 404

def test_deletar_registro_nao_encontrado(client):
    response = client.delete("/registros/999")
    assert response.status_code == 404
