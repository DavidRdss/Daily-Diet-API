# Daily Diet API

API REST para registrar e acompanhar refeições diárias, desenvolvida com Python, Flask e SQLite.

## Funcionalidades

- Criar, listar, consultar, atualizar e excluir refeições.
- Registrar nome, descrição, data/hora e se a refeição está dentro da dieta.
- Filtrar refeições por data e situação da dieta.
- Consultar um resumo com o total de refeições dentro e fora da dieta.
- Validação dos dados e respostas de erro em JSON.
- Persistência local com SQLite.

## Tecnologias

- Python 3.10+
- Flask
- Flask-SQLAlchemy
- SQLite
- Pytest

## Como executar

1. Clone o repositório:

   ```bash
   git clone https://github.com/DavidRdss/Daily-Diet-API.git
   cd Daily-Diet-API
   ```

2. Crie e ative um ambiente virtual:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **Linux/macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Inicie a API:

   ```bash
   python run.py
   ```

A API ficará disponível em `http://127.0.0.1:5000`. O banco `instance/daily_diet.db` e as tabelas são criados automaticamente na primeira execução.

## Modelo de refeição

```json
{
  "id": 1,
  "name": "Almoço",
  "description": "Arroz, feijão e frango",
  "date_time": "2026-12-07T15:30:00Z",
  "in_diet": true,
  "created_at": "2026-12-07T15:35:00Z",
  "updated_at": "2026-12-07T15:35:00Z"
}
```

Na criação, envie `name` e `date_time`. `description` é opcional e `in_diet` assume `true` quando omitido. Datas devem estar em ISO 8601; horários com fuso são convertidos para UTC.

## Rotas

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/` | Verifica se a API está funcionando |
| POST | `/api/meals` | Cadastra uma refeição |
| GET | `/api/meals` | Lista refeições |
| GET | `/api/meals/<id>` | Consulta uma refeição |
| PUT | `/api/meals/<id>` | Substitui todos os campos editáveis |
| PATCH | `/api/meals/<id>` | Atualiza parcialmente uma refeição |
| DELETE | `/api/meals/<id>` | Exclui uma refeição |
| GET | `/api/meals/summary` | Retorna resumo da dieta |

### Criar refeição

```http
POST /api/meals
Content-Type: application/json
```

```json
{
  "name": "Café da manhã",
  "description": "Pão, ovos e café",
  "date_time": "2026-12-07T08:00:00-03:00",
  "in_diet": true
}
```

### Filtrar refeições

- `GET /api/meals?in_diet=true`
- `GET /api/meals?in_diet=false`
- `GET /api/meals?date=2026-12-07`

Os filtros podem ser combinados: `/api/meals?date=2026-12-07&in_diet=true`.

### Atualização parcial

```http
PATCH /api/meals/1
Content-Type: application/json
```

```json
{
  "in_diet": false
}
```

## Códigos HTTP

- `200 OK`: consulta, atualização ou exclusão concluída.
- `201 Created`: refeição criada.
- `400 Bad Request`: JSON ou campo inválido.
- `404 Not Found`: refeição ou rota não encontrada.
- `405 Method Not Allowed`: método não permitido.

## Executar os testes

```bash
pytest -v
```

Os testes usam um banco SQLite temporário e não alteram o banco de desenvolvimento.

## Estrutura do projeto

```text
Daily-Diet-API/
├── app/
│   ├── __init__.py
│   ├── models.py
│   └── routes.py
├── tests/
│   └── test_meals.py
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## Observação

Este projeto é uma API de estudo. Para uso em produção, recomenda-se configurar variáveis de ambiente, autenticação, migrações de banco e uma configuração de servidor adequada.
