# Expense Tracker API

A FastAPI application for recording income and expenses. Records are stored in `expenses.json` as a JSON object keyed by automatically generated IDs such as `E001`.

## Requirements

- Python 3.10 or newer
- pip

## Install and run

From the project directory:

```bash
python -m venv .venv
```

Activate the virtual environment, then install dependencies and start the development server:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

The API is available at `http://127.0.0.1:8000`. Interactive Swagger documentation is at `/docs`; ReDoc is at `/redoc`.

## Data model

Each expense or income record has this shape:

```json
{
  "title": "Grocery Shopping",
  "amount": 2500,
  "category": "Food",
  "type": "expense",
  "date": "2026-12-01",
  "payment_method": "Cash",
  "description": "Monthly grocery shopping"
}
```

| Field | Type | Rules |
| --- | --- | --- |
| `title` | string | Required; 1–120 characters |
| `amount` | number | Required; greater than zero; finite |
| `category` | string | Required; 1–60 characters |
| `type` | string | Required; `income` or `expense` |
| `date` | string | Required; valid ISO date, `YYYY-MM-DD` |
| `payment_method` | string | Required; 1–60 characters |
| `description` | string | Optional; up to 500 characters; defaults to an empty string |

Leading and trailing whitespace is stripped from string values. IDs are assigned by the API and do not go in the request body.

## Endpoints

All endpoints return JSON. For error responses, FastAPI returns an object with a `detail` field.

### General

#### `GET /`

Returns an API welcome message and the docs path.

#### `GET /about`

Returns a short description of the API.

### Expenses and income

#### `GET /view`

Returns all records as an object keyed by ID. Optional query parameters can filter the results:

- `category`: exact category match, case-insensitive
- `type`: `income` or `expense`

Examples:

```text
GET /view
GET /view?category=Food
GET /view?type=income
GET /view?category=Food&type=expense
```

Example response:

```json
{
  "E001": {
    "title": "Grocery Shopping",
    "amount": 2500,
    "category": "Food",
    "type": "expense",
    "date": "2026-12-01",
    "payment_method": "Cash",
    "description": "Monthly grocery shopping"
  }
}
```

#### `GET /view/{expense_id}`

Returns one record, including its ID. Returns `404` if the ID does not exist.

```text
GET /view/E001
```

#### `GET /sort`

Returns all records as a list, each including its ID. Query parameters:

- `sorted_by`: `title`, `amount`, `category`, `type`, `date`, or `payment_method` (default: `date`)
- `order`: `asc` or `desc` (default: `asc`)

Examples:

```text
GET /sort
GET /sort?sorted_by=amount&order=desc
GET /sort?sorted_by=category&order=asc
```

#### `POST /create`

Creates a record and returns it with its generated ID. Responds with `201 Created`.

```http
POST /create
Content-Type: application/json
```

```json
{
  "title": "Bus Ticket",
  "amount": 100,
  "category": "Transport",
  "type": "expense",
  "date": "2026-12-02",
  "payment_method": "Cash",
  "description": "Daily transportation"
}
```

Example response:

```json
{
  "id": "E011",
  "title": "Bus Ticket",
  "amount": 100,
  "category": "Transport",
  "type": "expense",
  "date": "2026-12-02",
  "payment_method": "Cash",
  "description": "Daily transportation"
}
```

#### `PUT /update/{expense_id}`

Replaces all editable fields of an existing record. Send the same body shape as `POST /create`. Returns the updated record, or `404` if it does not exist.

```text
PUT /update/E001
```

#### `DELETE /delete/{expense_id}`

Deletes a record and returns the deleted record. Returns `404` if the ID does not exist.

```text
DELETE /delete/E001
```

### Reports

#### `GET /summary`

Returns total income, total expense, and balance (`total_income - total_expense`).

Example response:

```json
{
  "total_income": 55000.0,
  "total_expense": 9750.0,
  "balance": 45250.0
}
```

## Status codes

| Status | Meaning |
| --- | --- |
| `200` | Request succeeded |
| `201` | Record created |
| `404` | Requested record was not found |
| `422` | Request validation failed (for example, invalid type, date, or amount) |
| `500` | Expense JSON file is invalid or could not be saved |

## Storage

Data is read from and written to `expenses.json` beside `main.py`. The JSON file must contain an object whose values are records matching the data model. The API assigns the next ID based on existing IDs of the form `E<number>`.
