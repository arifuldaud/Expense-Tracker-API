
from fastapi import FastAPI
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
def view_expenses_uniuqe(expense_id:str):
    data = load_data()

    if expense_id in data:
        return data[expense_id]
    else:
        return 'Expense Not Found'
