
from fastapi import FastAPI,HTTPException,Path
import json

app = FastAPI()


def load_data():
    with open('expenses.json', 'r') as f:
        data = json.load(f)
        return data


@app.get("/")
def home():
    return "Hello World"


@app.get("/about")
def about():
    return "This is an about page"


@app.get("/view")
def view_expenses():
    data = load_data()
    return data

@app.get("/view/{expense_id}")
def view_expenses_uniuqe(expense_id:str=Path(...,description='ID of Expense',example='E001')):
    data = load_data()

    if expense_id in data:
        return data[expense_id]
    else:
        raise HTTPException(status_code=404,detail='Expense not found')


@app.get("/sort")
def view_sorted_expenses(sorted_by:str):
    data = load_data()
    sorted_data = list(data.values())
    sorted_data.sort(key=lambda x:x[sorted_by])
    return sorted_data