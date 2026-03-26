from pathlib import Path
from datetime import datetime, timedelta
import subprocess
import sys
import joblib
import pandas as pd
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.database import engine, SessionLocal
from backend.models import Base
import backend.models
import random
from backend.sms_service import send_sms_code, normalize_phone
from backend.models import Base, PredictionHistory, User, LoginCode

app = FastAPI(title="Stock ML API")
Base.metadata.create_all(bind=engine)
MODEL_PATH = Path("ml/model.pkl")
DATA_DIR = Path("data")
DAYS_BACK = 400

AVAILABLE_TICKERS = [
    "SBER", "GAZP", "VTBR", "LKOH", "ROSN", "NVTK", "MGNT", "MOEX", "CHMF", "ALRS",
    "GMKN", "RUAL", "PLZL", "AFLT", "PHOR", "IRAO", "TATN", "SNGS", "MTSS", "YDEX",
    "MAGN", "HYDR", "FEES", "OGKB", "TGKA", "LSRG", "PIKK", "MRKP", "MRKC",
    "MRKV", "MRKZ", "MRKS", "MRKU", "MRKY",
    "BANEP", "BANE", "TRNFP", "TRNFP_p", "AKRN", "APTK", "BSPB", "CBOM", "RNFT", "ENPG",
    "ELFV", "KMAZ", "KAZT", "KAZTP", "KLSB", "KRKN", "KRKNP", "KROT",
    "KROTP", "LSNG", "LSNGP", "MFGS", "MFGSP", "MSRS", "MSNG",
    "NLMK", "NKNC", "NKNCP", "NMTP", "NSVZ", "OKEY", "OMZZP", "PRMB",
    "QIWI", "RASP", "RTKM", "RTKMP", "SFIN", "SIBN", "SNGSP", "STSB", "STSBP", "SVAV",
    "TGKN", "TTLK", "UGLD", "USBN", "UWGN", "VGSB", "VGSBP"
]

if not MODEL_PATH.exists():
    raise RuntimeError("Файл модели не найден, необходимо обучить модель")

model = joblib.load(MODEL_PATH)

def reload_model():
    global model
    model = joblib.load(MODEL_PATH)

class StockFeatures(BaseModel):
    return_7d: float
    return_14d: float
    volatility_30d: float
    price_to_ma30: float
    avg_volume_30d: float

class PhoneRequest(BaseModel):
    phone: str


class VerifyCodeRequest(BaseModel):
    phone: str
    code: str

def decode_class(class_id: int) -> str:
    mapping = {
        0: "Рискованная",
        1: "Нейтральная",
        2: "Привлекательная",
    }
    return mapping.get(class_id, "Неизвестно")


def get_recommendation(class_id: int) -> str:
    mapping = {
        0: "Избегать",
        1: "Наблюдать",
        2: "Рассмотреть",
    }
    return mapping.get(class_id, "Нет рекомендации")


def validate_ticker(ticker: str) -> str:
    ticker = ticker.upper()
    if ticker not in AVAILABLE_TICKERS:
        raise HTTPException(
            status_code=400,
            detail=f"Тикер {ticker} не поддерживается. Доступные: {', '.join(AVAILABLE_TICKERS)}"
        )
    return ticker

def generate_verification_code() -> str:
    return str(random.randint(100000, 999999))


def get_or_create_user_by_phone(db, phone: str) -> User:
    user = db.query(User).filter(User.phone == phone).first()
    if user:
        return user

    user = User(phone=phone)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def fetch_moex_candles(ticker: str, days_back: int = DAYS_BACK):
    today = datetime.today().date()
    from_date = today - timedelta(days=days_back)

    url = (
        f"https://iss.moex.com/iss/engines/stock/markets/shares/"
        f"securities/{ticker}/candles.json"
    )

    params = {
        "from": from_date.strftime("%Y-%m-%d"),
        "till": today.strftime("%Y-%m-%d"),
        "interval": 24,
        "start": 0,
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    candles = data.get("candles", {})
    rows = candles.get("data", [])
    columns = candles.get("columns", [])

    if not rows or not columns:
        raise HTTPException(
            status_code=404,
            detail=f"Данные MOEX по тикеру {ticker} не найдены"
        )

    df = pd.DataFrame(rows, columns=columns)

    needed_columns = ["begin", "open", "high", "low", "close", "volume"]
    missing = [col for col in needed_columns if col not in df.columns]
    if missing:
        raise HTTPException(
            status_code=500,
            detail=f"У {ticker} отсутствуют колонки: {missing}"
        )

    df = df[needed_columns].copy()
    df.rename(columns={"begin": "date"}, inplace=True)

    df["date"] = pd.to_datetime(df["date"]).dt.date

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna().sort_values("date").reset_index(drop=True)

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"После очистки данных для {ticker} не осталось строк"
        )

    return df


def refresh_ticker_data(ticker: str):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = fetch_moex_candles(ticker)
    file_path = DATA_DIR / f"{ticker}.csv"
    df.to_csv(file_path, index=False)

    return {
        
        "ticker": ticker,
        "rows_saved": len(df),
        "file_path": str(file_path),
        "last_date": str(df.iloc[-1]["date"]),
        
    }


def calculate_features_from_csv(ticker: str):
    file_path = DATA_DIR / f"{ticker}.csv"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Файл для тикера {ticker} не найден")

    df = pd.read_csv(file_path)

    if df.empty:
        raise HTTPException(status_code=400, detail=f"Файл {ticker}.csv пустой")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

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
        raise HTTPException(
            status_code=400,
            detail=f"Недостаточно данных для расчёта признаков по {ticker}"
        )

    last_row = prepared_df.iloc[-1]

    return {
        "date": str(last_row["date"].date()),
        "close": float(last_row["close"]),
        "return_7d": float(last_row["return_7d"]),
        "return_14d": float(last_row["return_14d"]),
        "return_30d": float(last_row["return_30d"]),
        "volatility_30d": float(last_row["volatility_30d"]),
        "price_to_ma30": float(last_row["price_to_ma30"]),
        "avg_volume_30d": float(last_row["avg_volume_30d"]),
    }


def load_history_from_csv(ticker: str, limit: int = 100):
    file_path = DATA_DIR / f"{ticker}.csv"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Файл для тикера {ticker} не найден")

    df = pd.read_csv(file_path)

    if df.empty:
        raise HTTPException(status_code=400, detail=f"Файл {ticker}.csv пустой")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    if limit > 0:
        df = df.tail(limit)

    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "date": str(row["date"].date()),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]),
            }
        )

    return records


def predict_by_features(features: dict) -> int:
    input_df = pd.DataFrame(
        [
            {
                "return_7d": features["return_7d"],
                "return_14d": features["return_14d"],
                "volatility_30d": features["volatility_30d"],
                "price_to_ma30": features["price_to_ma30"],
                "avg_volume_30d": features["avg_volume_30d"],
            }
        ]
    )

    prediction = model.predict(input_df)[0]
    return int(prediction)


@app.get("/")
def root():
    return {"message": "Backend is running"}


@app.get("/tickers")
def get_tickers():
    return {"tickers": AVAILABLE_TICKERS}

@app.post("/auth/request-code")
def request_code(payload: PhoneRequest):
    db = SessionLocal()
    try:
        phone = normalize_phone(payload.phone)
        user = get_or_create_user_by_phone(db, phone)

        code = generate_verification_code()
        expires_at = datetime.utcnow() + timedelta(minutes=5)

        login_code = LoginCode(
            user_id=user.id,
            code=code,
            expires_at=expires_at,
            is_used=False,
        )

        db.add(login_code)
        db.commit()

        sms_result = send_sms_code(phone, code)

        return {
            "message": "Код отправлен",
            "phone": phone,
            "sms_provider_response": sms_result,
        }
    finally:
        db.close()



@app.post("/auth/verify-code")
def verify_code(payload: VerifyCodeRequest):
    db = SessionLocal()
    try:
        phone = normalize_phone(payload.phone)

        user = db.query(User).filter(User.phone == phone).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        login_code = (
            db.query(LoginCode)
            .filter(
                LoginCode.user_id == user.id,
                LoginCode.code == payload.code,
                LoginCode.is_used == False,
            )
            .order_by(LoginCode.id.desc())
            .first()
        )

        if not login_code:
            raise HTTPException(status_code=400, detail="Неверный код")

        if datetime.utcnow() > login_code.expires_at:
            raise HTTPException(status_code=400, detail="Срок действия кода истёк")

        login_code.is_used = True
        db.commit()

        return {
            "message": "Авторизация подтверждена",
            "user_id": user.id,
            "phone": user.phone,
        }
    finally:
        db.close()


@app.post("/refresh-data/{ticker}")
def refresh_data_by_ticker(ticker: str):
    ticker = validate_ticker(ticker)
    result = refresh_ticker_data(ticker)

    return {
        "message": f"Данные по {ticker} обновлены",
        "result": result,
    }


@app.post("/refresh-data")
def refresh_all_data():
    results = []
    errors = []

    for ticker in AVAILABLE_TICKERS:
        try:
            result = refresh_ticker_data(ticker)
            results.append(result)
        except Exception as e:
            errors.append(
                {
                    "ticker": ticker,
                    "error": str(e),
                }
            )

    return {
        "message": "Обновление завершено",
        "updated_count": len(results),
        "error_count": len(errors),
        "updated": results,
        "errors": errors,
    }

@app.post("/retrain-model")
def retrain_model():
    try:
        prepare_result = subprocess.run(
            [sys.executable, "ml/prepare_dataset.py"],
            capture_output=True,
            text=True,
            check=True
        )

        train_result = subprocess.run(
            [sys.executable, "ml/train_model.py"],
            capture_output=True,
            text=True,
            check=True
        )

        reload_model()

        return {
            "message": "Успешно",
            "prepare_dataset_output": prepare_result.stdout,
            "train_model_output": train_result.stdout,
        }

    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Ошибка",
                "stdout": e.stdout,
                "stderr": e.stderr,
            }
        )


@app.post("/predict")
def predict(features: StockFeatures):
    features_dict = {
        "return_7d": features.return_7d,
        "return_14d": features.return_14d,
        "volatility_30d": features.volatility_30d,
        "price_to_ma30": features.price_to_ma30,
        "avg_volume_30d": features.avg_volume_30d,
    }

    class_id = predict_by_features(features_dict)

    return {
        "features": features_dict,
        "class_id": class_id,
        "class_name": decode_class(class_id),
        "recommendation": get_recommendation(class_id),
    }


@app.get("/features/{ticker}")
def get_features_by_ticker(ticker: str):
    ticker = validate_ticker(ticker)
    features = calculate_features_from_csv(ticker)

    return {
        "ticker": ticker,
        "features": features,
    }


@app.get("/history/{ticker}")
def get_history_by_ticker(ticker: str, limit: int = 100):
    ticker = validate_ticker(ticker)
    history = load_history_from_csv(ticker, limit)

    return {
        "ticker": ticker,
        "count": len(history),
        "history": history,
    }


@app.get("/predict-from-ticker/{ticker}")
def predict_from_ticker(ticker: str):
    ticker = validate_ticker(ticker)
    features = calculate_features_from_csv(ticker)
    class_id = predict_by_features(features)

    return {
        "ticker": ticker,
        "features": features,
        "class_id": class_id,
        "class_name": decode_class(class_id),
        "recommendation": get_recommendation(class_id),
    }