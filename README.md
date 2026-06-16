# API de Monitoramento de Postura (IoT)

Este projeto consiste em uma API REST desenvolvida com FastAPI para registrar dados de um sensor ultrassônico utilizado em um sistema IoT de Monitoramento de Postura. A aplicação utiliza PostgreSQL gerenciado via Docker e possui uma suíte completa de testes automatizados com cobertura superior a 85%.

Apesar de ser entregue como parte de um trabalho acadêmico de backend (que solicitou uma entidade base para as operações de CRUD), o projeto foi adaptado para transcender um exemplo genérico (como "Produtos" ou "Usuários") e servir como o backend oficial de um caso de uso real de engenharia: um **Monitor de Postura IoT**.

### Motivação da Entidade (`RegistroPostura`)
O objetivo de utilizar a entidade `RegistroPostura` é conectar a teoria da disciplina com a prática. A API está estruturada para receber requisições de um microcontrolador (Arduino/ESP) que lê um sensor ultrassônico, persistindo as distâncias lidas e o status da postura do usuário no PostgreSQL. Dessa forma, atendemos 100% dos requisitos de avaliação do professor, ao mesmo tempo que construímos uma ferramenta útil para o mundo real.

## Pré-requisitos
- Docker e Docker Compose instalados na máquina.
- Python 3.11+ para execução local (opcional).

## Como executar a aplicação com Docker

Para iniciar a aplicação em conjunto com o banco de dados principal, basta rodar o comando:

```bash
docker compose up -d --build
```
A API estará acessível em `http://localhost:8000`. Acesse `http://localhost:8000/docs` para interagir com o Swagger/OpenAPI e testar os endpoints de CRUD.

---

## Instruções para execução dos Testes Automatizados

O projeto contém uma suíte de testes que avalia o comportamento da API simulando as requisições (Happy path e fluxos de erro).

### 1. Subir o banco de teste com Docker
É obrigatório subir um banco de dados efêmero separado, dedicado exclusivamente aos testes, antes de executá-los:
```bash
docker compose up -d db_test
```
*(Opcional: aguarde alguns segundos para que o banco inicialize completamente ou verifique se está "healthy").*

### 2. Comando exato para executar os testes
Após o `db_test` estar no ar, instale as dependências localmente (caso ainda não tenha feito) e execute o comando exato de testes com o pytest na raiz do projeto:

```bash
pytest --cov=main -v
```

### 3. Saída esperada do pytest
Ao rodar os testes, a saída esperada é a aprovação de todas as verificações, validando também que a cobertura do `main.py` está acima do esperado (93%):

```text
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-8.2.0, pluggy-1.6.0
cachedir: .pytest_cache
rootdir: /home/rasgf/Tarefa_P2_API_REST
configfile: pytest.ini
testpaths: tests
plugins: cov-5.0.0, anyio-4.14.0
collecting ... collected 11 items                                                             

tests/test_produtos.py::test_criar_registro_sucesso PASSED               [  9%]
tests/test_produtos.py::test_criar_registro_erro_validacao PASSED        [ 18%]
tests/test_produtos.py::test_criar_registro_falta_campo PASSED           [ 27%]
tests/test_produtos.py::test_listar_registros_vazio PASSED               [ 36%]
tests/test_produtos.py::test_listar_registros_com_dados PASSED           [ 45%]
tests/test_produtos.py::test_buscar_registro_sucesso PASSED              [ 54%]
tests/test_produtos.py::test_buscar_registro_nao_encontrado PASSED       [ 63%]
tests/test_produtos.py::test_atualizar_registro_sucesso PASSED           [ 72%]
tests/test_produtos.py::test_atualizar_registro_nao_encontrado PASSED    [ 81%]
tests/test_produtos.py::test_deletar_registro_sucesso PASSED             [ 90%]
tests/test_produtos.py::test_deletar_registro_nao_encontrado PASSED      [100%]

---------- coverage: platform linux, python 3.12.3-final-0 -----------
Name      Stmts   Miss  Cover
-----------------------------
main.py      71      5    93%
-----------------------------
TOTAL        71      5    93%

======================== 11 passed, 2 warnings in 0.38s ========================
```

---

## Isolamento entre os testes

O isolamento é um pilar fundamental neste projeto para evitar que o estado deixado por um teste influencie no resultado do próximo (ex: sujeira no banco alterando o tamanho da listagem num GET).

**Como o isolamento funciona no projeto:**
1. **Banco Dedicado**: O container `db_test` roda em uma porta diferente e armazena dados separados do banco principal.
2. **Fixture Central**: Utilizamos uma fixture chamada `client` em `conftest.py` com o `scope="function"`. Essa fixture roda antes e depois de cada um dos testes.
3. **Setup (Antes do teste)**: O método `Base.metadata.create_all` cria todas as tabelas vazias do zero. Em seguida, injetamos nossa sessão local de testes na API usando `app.dependency_overrides[get_db]`.
4. **Teardown (Depois do teste)**: Assim que o teste termina (após o `yield`), o método `Base.metadata.drop_all` é chamado, apagando completamente todas as tabelas e dados. Dessa forma, o próximo teste vai encontrar o banco no seu estado original e totalmente vazio.
