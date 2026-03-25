from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Stock ML API")

MODEL_PATH = Path("ml/model.pkl")
model = joblib.load(MODEL_PATH)


class StockFeatures(BaseModel):
    return_7d: float
    return_14d: float
    volatility_30d: float
    price_to_ma30: float
    avg_volume_30d: float


def decode_class(class_id: int) -> str:
    mapping = {
        0: "Рискованная",
        1: "Нейтральная",
        2: "Привлекательная",
    }
    return mapping.get(class_id, "Неизвестно")


def calculate_features_from_csv(ticker: str):
    file_path = Path(f"data/{ticker}.csv")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Файл для тикера {ticker} не найден")

    df = pd.read_csv(file_path)

    if df.empty:
        raise HTTPException(status_code=400, detail=f"Файл {ticker}.csv пустой")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    # считаем признаки
    df["return_7d"] = df["close"].pct_change(7)
    df["return_14d"] = df["close"].pct_change(14)
    df["return_30d"] = df["close"].pct_change(30)

    df["daily_return"] = df["close"].pct_change()
    df["volatility_30d"] = df["daily_return"].rolling(30).std()

    df["ma_30"] = df["close"].rolling(30).mean()
    df["avg_volume_30d"] = df["volume"].rolling(30).mean()
    df["price_to_ma30"] = df["close"] / df["ma_30"]

    prepared_df = df.dropna()

    if prepared_df.empty:
        raise HTTPException(status_code=400, detail=f"Недостаточно данных для расчёта признаков по {ticker}")

    last_row = prepared_df.iloc[-1]

    return {
        "return_7d": float(last_row["return_7d"]),
        "return_14d": float(last_row["return_14d"]),
        "volatility_30d": float(last_row["volatility_30d"]),
        "price_to_ma30": float(last_row["price_to_ma30"]),
        "avg_volume_30d": float(last_row["avg_volume_30d"]),
    }


@app.get("/")
def root():
    return {"message": "Backend is running"}


@app.post("/predict")
def predict(features: StockFeatures):
    input_df = pd.DataFrame(
        [
            {
                "return_7d": features.return_7d,
                "return_14d": features.return_14d,
                "volatility_30d": features.volatility_30d,
                "price_to_ma30": features.price_to_ma30,
                "avg_volume_30d": features.avg_volume_30d,
            }
        ]
    )

    prediction = model.predict(input_df)[0]

    return {
        "class_id": int(prediction),
        "class_name": decode_class(int(prediction)),
    }


@app.get("/predict-from-ticker/{ticker}")
def predict_from_ticker(ticker: str):
    ticker = ticker.upper()

    features = calculate_features_from_csv(ticker)
    input_df = pd.DataFrame([features])
    prediction = model.predict(input_df)[0]

    return {
        "ticker": ticker,
        "features": features,
        "class_id": int(prediction),
        "class_name": decode_class(int(prediction)),
    }