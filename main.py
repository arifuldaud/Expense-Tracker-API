"""JSON-file-backed API for tracking expenses and income."""

import json
import re
from datetime import date
from pathlib import Path as FilePath
from typing import Literal

from fastapi import FastAPI, HTTPException, Path, Query, status
from pydantic import BaseModel, ConfigDict, Field


DATA_FILE = FilePath(__file__).with_name("expenses.json")
app = FastAPI(title="Expense Tracker API", version="1.0.0")


class ExpenseInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=120)
    amount: float = Field(gt=0, allow_inf_nan=False)
    category: str = Field(min_length=1, max_length=60)
    type: Literal["income", "expense"]
    date: date
    payment_method: str = Field(min_length=1, max_length=60)
    description: str = Field(default="", max_length=500)


def load_data() -> dict[str, dict]:
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail="Expense data file contains invalid JSON") from exc
    if not isinstance(data, dict):
        raise HTTPException(status_code=500, detail="Expense data must be a JSON object")
    return data


def save_data(data: dict[str, dict]) -> None:
    temporary_file = DATA_FILE.with_suffix(".json.tmp")
    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
            file.write("\n")
        temporary_file.replace(DATA_FILE)
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Could not save expense data") from exc


def next_expense_id(data: dict[str, dict]) -> str:
    numbers = [int(match.group(1)) for key in data if (match := re.fullmatch(r"E(\d+)", key))]
    return f"E{max(numbers, default=0) + 1:03d}"


@app.get("/", tags=["General"])
def home():
    return {"message": "Expense Tracker API", "docs": "/docs"}


@app.get("/about", tags=["General"])
def about():
    return {"message": "API for managing income and expenses."}


@app.get("/view", tags=["Expenses"])
def view_expenses(
    category: str | None = None,
    expense_type: Literal["income", "expense"] | None = Query(default=None, alias="type"),
):
    data = load_data()
    if category is None and expense_type is None:
        return data
    return {
        expense_id: expense
        for expense_id, expense in data.items()
        if (category is None or expense.get("category", "").casefold() == category.casefold())
        and (expense_type is None or expense.get("type") == expense_type)
    }


@app.get("/view/{expense_id}", tags=["Expenses"])
def view_expense(expense_id: str = Path(..., description="ID of the expense", examples=["E001"])):
    data = load_data()
    if expense_id not in data:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"id": expense_id, **data[expense_id]}


@app.get("/sort", tags=["Expenses"])
def view_sorted_expenses(
    sorted_by: Literal["title", "amount", "category", "type", "date", "payment_method"] = "date",
    order: Literal["asc", "desc"] = "asc",
):
    data = load_data()
    rows = [{"id": expense_id, **expense} for expense_id, expense in data.items()]
    if sorted_by == "amount":
        rows.sort(key=lambda item: item.get("amount", 0), reverse=order == "desc")
    else:
        rows.sort(key=lambda item: str(item.get(sorted_by, "")).casefold(), reverse=order == "desc")
    return rows


@app.post("/create", status_code=status.HTTP_201_CREATED, tags=["Expenses"])
def create_expense(expense: ExpenseInput):
    data = load_data()
    expense_id = next_expense_id(data)
    data[expense_id] = expense.model_dump(mode="json")
    save_data(data)
    return {"id": expense_id, **data[expense_id]}


@app.put("/update/{expense_id}", tags=["Expenses"])
def update_expense(expense: ExpenseInput, expense_id: str = Path(..., description="ID of the expense")):
    data = load_data()
    if expense_id not in data:
        raise HTTPException(status_code=404, detail="Expense not found")
    data[expense_id] = expense.model_dump(mode="json")
    save_data(data)
    return {"id": expense_id, **data[expense_id]}


@app.delete("/delete/{expense_id}", status_code=status.HTTP_200_OK, tags=["Expenses"])
def delete_expense(expense_id: str = Path(..., description="ID of the expense")):
    data = load_data()
    if expense_id not in data:
        raise HTTPException(status_code=404, detail="Expense not found")
    deleted = data.pop(expense_id)
    save_data(data)
    return {"message": "Expense deleted", "id": expense_id, "expense": deleted}


@app.get("/summary", tags=["Reports"])
def expense_summary():
    expenses = load_data().values()
    income = sum(float(item.get("amount", 0)) for item in expenses if item.get("type") == "income")
    spent = sum(float(item.get("amount", 0)) for item in expenses if item.get("type") == "expense")
    return {"total_income": income, "total_expense": spent, "balance": income - spent}
