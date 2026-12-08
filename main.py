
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
