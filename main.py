# main.py
from fastapi import FastAPI
from utils.request import InputData
from utils.inference import load_artifacts, predict
from utils.config import APP_NAME, APP_VERSION

app = FastAPI(title=APP_NAME, version=APP_VERSION)

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Hemoglobin Prediction API!",
        "usage": "Send a POST request to /predict with Infra_Red_au, Gender, and Age_year."
    }

@app.post("/predict")
def predict_hgb(data: InputData):
    model, preprocessor = load_artifacts()
    prediction = predict(data, model, preprocessor)
    return {"predicted_hemoglobin": prediction}
