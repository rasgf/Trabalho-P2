import requests
import time
import random

# URL da nossa nova API (rodando via Docker)
API_URL = "http://localhost:8000/registros"

def simular_leitura_arduino():
    """ Simula a leitura que viria do cabo Serial do seu HC-SR04 """
    distancia = round(random.uniform(3.0, 15.0), 1)
    
    # Lógica simples: se estiver a menos de 6cm, postura degradada
    status = "DEGRADADA" if distancia < 6.0 else "OK"
    
    return distancia, status

print("Iniciando ponte IoT -> API...")
print("Pressione Ctrl+C para parar.\n")

try:
    while True:
        # 1. Lê o sensor (neste caso, simulado)
        dist, status = simular_leitura_arduino()
        
        # 2. Monta o pacote JSON EXATAMENTE como nossa API FastAPI espera
        payload = {
            "distancia_cm": dist,
            "status_postura": status
        }
        
        # 3. Dispara via HTTP POST
        try:
            resposta = requests.post(API_URL, json=payload, timeout=2)
            
            if resposta.status_code == 201:
                print(f"✅ Enviado: {dist}cm [{status}] -> Banco de Dados Atualizado!")
            else:
                print(f"❌ Erro na API: {resposta.status_code} - {resposta.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Erro de Conexão: A API está rodando? (docker compose up -d --build)")
            
        # Espera 2 segundos até a próxima leitura
        time.sleep(2)

except KeyboardInterrupt:
    print("\nSimulação encerrada.")
