# Daily Diet API 🥗

API REST desenvolvida com **Python, Flask e SQLite** para registrar refeições diárias e indicar se cada uma está dentro ou fora da dieta.

## Funcionalidades

- CRUD completo de refeições.
- Registro de nome, descrição, data/hora e situação na dieta.
- Filtros por situação na dieta e por data.
- Resumo com totais de refeições dentro e fora da dieta.
- Validação de dados e respostas de erro em JSON.
- Persistência em banco SQLite, criado automaticamente.

## Tecnologias

Python 3.10+, Flask, Flask-SQLAlchemy, SQLite e Pytest.

## Como executar

1. Clone o repositório:

    git clone https://github.com/DavidRdss/Daily-Diet-API.git
    cd Daily-Diet-API

2. Crie e ative o ambiente virtual:

**Windows PowerShell**
    
    python -m venv .venv
    .venv\Scripts\Activate.ps1

**Linux/macOS**

    python3 -m venv .venv
    source .venv/bin/activate

3. Instale as dependências:

    pip install -r requirements.txt

4. Inicie a API:

    python app.py

A API estará disponível em http://127.0.0.1:5000. O SQLite será criado automaticamente em instance/daily_diet.db. Opcionalmente, copie .env.example para .env para personalizar as configurações.

## Modelo de refeição

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| id | integer | Gerado | Identificador único |
| name | string | Sim | Nome da refeição, até 120 caracteres |
| description | string | Sim | Descrição, pode ser vazia |
| date_time | string | Sim | Data e hora em ISO 8601 |
| in_diet | boolean | Sim | true dentro da dieta, false fora |
| created_at | string | Gerado | Data/hora de criação em UTC |
| updated_at | string | Gerado | Data/hora da última atualização em UTC |

Exemplo de JSON:

    {
      "name": "Almoço",
      "description": "Arroz, feijão, frango grelhado e salada",
      "date_time": "2026-12-07T12:30:00-03:00",
      "in_diet": true
    }

Datas com fuso horário são convertidas para UTC antes do armazenamento. Prefira enviar o fuso no valor ISO 8601.

## Endpoints

Base URL local: http://127.0.0.1:5000

| Método | Rota | Descrição |
|---|---|---|
| GET | / | Verifica se a API está online |
| POST | /meals | Cadastra uma refeição |
| GET | /meals | Lista todas as refeições |
| GET | /meals?in_diet=true | Filtra pela situação na dieta |
| GET | /meals?date=2026-12-07 | Filtra por dia |
| GET | /meals/<id> | Busca uma refeição pelo ID |
| PUT | /meals/<id> | Atualiza todos os campos |
| PATCH | /meals/<id> | Atualiza somente os campos enviados |
| DELETE | /meals/<id> | Exclui uma refeição |
| GET | /meals/summary | Exibe os totais da dieta |

### Exemplos com curl

Criar refeição:

    curl -X POST http://127.0.0.1:5000/meals -H "Content-Type: application/json" -d '{"name":"Almoço","description":"Frango e salada","date_time":"2026-12-07T12:30:00-03:00","in_diet":true}'

Atualizar parcialmente:

    curl -X PATCH http://127.0.0.1:5000/meals/1 -H "Content-Type: application/json" -d '{"in_diet":false}'

Listar refeições dentro da dieta:

    curl "http://127.0.0.1:5000/meals?in_diet=true"

## Respostas HTTP

- 201: refeição cadastrada.
- 200: consulta, atualização ou exclusão concluída.
- 400: JSON ou campo inválido.
- 404: refeição ou rota não encontrada.
- 405: método HTTP não permitido.
- 500: falha interna ao acessar o banco.

Envie Content-Type: application/json nas requisições de criação e atualização.

## Testes

Com as dependências instaladas, execute:

    pytest -v

Os testes usam um banco SQLite temporário e não alteram o banco de desenvolvimento.

## Estrutura

    Daily-Diet-API/
    ├── app.py
    ├── daily_diet/
    │   ├── __init__.py
    │   ├── extensions.py
    │   ├── models.py
    │   ├── routes.py
    │   └── validation.py
    ├── tests/
    │   ├── conftest.py
    │   └── test_meals.py
    ├── .env.example
    ├── .gitignore
    ├── requirements.txt
    └── README.md

---
Projeto de estudo de construção de APIs REST com Flask.
