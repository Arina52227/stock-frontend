from pathlib import Path
from datetime import datetime, timedelta
import subprocess
import sys
import os
from dotenv import load_dotenv
import random
import joblib
import pandas as pd
import requests
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel
from passlib.context import CryptContext
from backend.models import Base, PredictionHistory, User, PasswordResetCode, Portfolio, PortfolioAsset
from backend.database import engine, SessionLocal
from datetime import datetime
from zoneinfo import ZoneInfo
import backend.models
from backend.email_service import  send_reset_code_email


load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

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



bearer_scheme = HTTPBearer()

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class StockFeatures(BaseModel):
    return_7d: float
    return_14d: float
    volatility_30d: float
    price_to_ma30: float
    avg_volume_30d: float


class RegisterRequest(BaseModel):
    full_name: str
    username: str
    email: str
    password: str
    confirm_password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    username: str
    current_password: str
    new_password: str
    confirm_new_password: str


class RequestPasswordResetRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    email: str
    code: str
    new_password: str
    confirm_new_password: str


class CreatePortfolioRequest(BaseModel):
    name: str


class AddPortfolioAssetRequest(BaseModel):
    ticker: str
    weight: float | None = None

class UpdatePortfolioRequest(BaseModel):
    name: str


def get_moscow_time():
    return datetime.now(ZoneInfo("Europe/Moscow"))

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)

def generate_code():
    return str(random.randint(100000, 999999))

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    if expires_delta:
        expire = get_moscow_time() + expires_delta
    else:
        expire = get_moscow_time() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials

    credentials_exception = HTTPException(
        status_code=401,
        detail="Не удалось проверить токен",
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == int(user_id)).first()
        if user is None:
            raise credentials_exception
        return user
    finally:
        db.close()

def reload_model():
    global model
    model = joblib.load(MODEL_PATH)




def decode_class(class_id: int) -> str:
    mapping = {
        0: "Высокий уровень риска",
        1: "Низкая инвестиционная привлекательность",
        2: "Умеренная инвестиционная привлекательность",
        3: "Высокая инвестиционная привлекательность",
    }
    return mapping.get(class_id, "На данный момент не удалось определить класс инвестиционной оценки")
 
def get_signal_level(class_id: int) -> str:
    mapping = {
        0: "Очень низкий",
        1: "Низкий",
        2: "Средний",
        3: "Высокий",
    }
    return mapping.get(class_id, "Не определён") 

def get_recommendation(class_id: int) -> str:
    mapping = {
        0: "Рекомендуется избегать включения в инвестиционный портфель",
        1: "Целесообразно наблюдение без активных инвестиционных действий",
        2: "Допускается рассмотрение для включения в инвестиционный портфель",
        3: "Рекомендуется к включению в инвестиционный портфель",
    }
    return mapping.get(class_id, "На данный момент рекомендация  отсутствует")

def get_explanation(class_id: int) -> str:
    mapping = {
        0: "Анализ показывает неблагоприятные характеристики актива: высокая волатильность, отрицательная доходность или значительные просадки. Такие параметры указывают на повышенные риски инвестирования.",
        
        1: "Анализ демонстрирует слабые инвестиционные показатели. Актив не обладает выраженными положительными характеристиками, что делает его малопривлекательным для включения в портфель.",
        
        2: "Анализ выявляет умеренно положительные характеристики актива. Наблюдается баланс между риском и доходностью, что делает его потенциально интересным для инвестирования при дополнительном анализе.",
        
        3: "Анализ показывает сильные инвестиционные характеристики: стабильная доходность, контролируемый уровень риска и положительная динамика. Актив является привлекательным для включения в инвестиционный портфель.",
    }
    return mapping.get(class_id, "Недостаточно данных для формирования объяснения")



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

def explain_by_features(features: dict, class_id: int) -> dict:
    positive_factors = []
    negative_factors = []

    return_30d = features.get("return_30d", 0)
    return_90d = features.get("return_90d", 0)
    volatility_30d = features.get("volatility_30d", 0)
    price_to_ma30 = features.get("price_to_ma30", 1)
    price_to_ma90 = features.get("price_to_ma90", 1)
    max_drawdown_90d = features.get("max_drawdown_90d", 0)
    sharpe_like_30d = features.get("sharpe_like_30d", 0)

    #Доходность
    if return_30d > 0.08:
        positive_factors.append("Высокая положительная доходность за 30 дней")
    elif return_30d > 0:
        positive_factors.append("Умеренно положительная доходность за 30 дней")
    elif return_30d < -0.08:
        negative_factors.append("Сильная отрицательная доходность за 30 дней")
    elif return_30d < 0:
        negative_factors.append("Отрицательная доходность за 30 дней")

    if return_90d > 0.12:
        positive_factors.append("Положительная динамика за 90 дней")
    elif return_90d < 0:
        negative_factors.append("Отрицательная динамика за 90 дней")

    # Волатильность
    if volatility_30d > 0.05:
        negative_factors.append("Высокая волатильность (повышенный риск)")
    elif volatility_30d > 0.03:
        negative_factors.append("Умеренная волатильность")
    else:
        positive_factors.append("Низкая волатильность")

    # Скользящие средние
    if price_to_ma30 > 1:
        positive_factors.append("Цена выше 30-дневной средней")
    else:
        negative_factors.append("Цена ниже 30-дневной средней")

    if price_to_ma90 > 1:
        positive_factors.append("Цена выше 90-дневной средней")
    else:
        negative_factors.append("Цена ниже 90-дневной средней")

    #Просадка
    if max_drawdown_90d < -0.15:
        negative_factors.append("Сильная просадка за 90 дней")
    elif max_drawdown_90d < -0.08:
        negative_factors.append("Умеренная просадка")
    else:
        positive_factors.append("Отсутствие значительной просадки")

    #Sharpe
    if sharpe_like_30d > 1:
        positive_factors.append("Хорошее соотношение доходности и риска")
    elif sharpe_like_30d > 0:
        positive_factors.append("Умеренное соотношение доходности и риска")
    else:
        negative_factors.append("Неблагоприятное соотношение доходности и риска")

    #Итог
    if class_id == 0:
        summary_explanation = "Преобладают негативные факторы и высокий риск."
    elif class_id == 1:
        summary_explanation = "Инвестиционная привлекательность низкая."
    elif class_id == 2:
        summary_explanation = "Баланс риска и доходности."
    elif class_id == 3:
        summary_explanation = "Высокая инвестиционная привлекательность."
    else:
        summary_explanation = "Недостаточно данных."

    return {
        "positive_factors": positive_factors,
        "negative_factors": negative_factors,
        "summary_explanation": summary_explanation,
    }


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


def predict_by_features(features: dict) -> dict:
    input_df = pd.DataFrame(
        [
            {
                "return_7d": features["return_7d"],
                "return_14d": features["return_14d"],
                "return_30d": features["return_30d"],
                "return_90d": features["return_90d"],
                "volatility_30d": features["volatility_30d"],
                "price_to_ma30": features["price_to_ma30"],
                "price_to_ma90": features["price_to_ma90"],
                "avg_volume_30d": features["avg_volume_30d"],
                "max_drawdown_90d": features["max_drawdown_90d"],
                "sharpe_like_30d": features["sharpe_like_30d"],
            }
        ]
    )

    prediction = int(model.predict(input_df)[0])
    probabilities = model.predict_proba(input_df)[0]
    confidence = float(probabilities[prediction])

    feature_details = explain_by_features(features, prediction)

    return {
        "class_id": prediction,
        "category": decode_class(prediction),
        "signal_level": get_signal_level(prediction),
        "recommendation": get_recommendation(prediction),
        "explanation": get_explanation(prediction),
        "summary_explanation": feature_details["summary_explanation"],
        "positive_factors": feature_details["positive_factors"],
        "negative_factors": feature_details["negative_factors"],
        "confidence": round(confidence, 4),
        "probabilities": {
            str(class_id): round(float(prob), 4)
            for class_id, prob in zip(model.classes_, probabilities)
        },
    }


@app.get("/")
def root():
    return {"message": "Backend is running"}


@app.get("/tickers")
def get_tickers():
    return {"tickers": AVAILABLE_TICKERS}

@app.post("/auth/register")
def register(payload: RegisterRequest):
    db = SessionLocal()
    try:
        if payload.password != payload.confirm_password:
            raise HTTPException(status_code=400, detail="Пароли не совпадают")

        existing_user = db.query(User).filter(User.username == payload.username).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Логин уже занят")

        existing_email = db.query(User).filter(User.email == payload.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email уже используется")

        user = User(
            full_name=payload.full_name,
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        from backend.email_service import send_registration_email, send_reset_code_email
        return {
            "message": "Пользователь зарегистрирован",
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
        }
    finally:
        db.close()


@app.post("/auth/login")
def login(payload: LoginRequest):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == payload.username).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        if not verify_password(payload.password, user.password_hash):
            raise HTTPException(status_code=400, detail="Неверный пароль")

        user.last_login_at = get_moscow_time()
        db.commit()

        access_token = create_access_token(
            data={"sub": str(user.id)}
        )

        return {
            "message": "Вход выполнен",
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user.id,
            "username": user.username,
        }
    finally:
        db.close()


@app.post("/auth/change-password")
def change_password(payload: ChangePasswordRequest):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == payload.username).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        if not verify_password(payload.current_password, user.password_hash):
            raise HTTPException(status_code=400, detail="Текущий пароль неверный")

        if payload.new_password != payload.confirm_new_password:
            raise HTTPException(status_code=400, detail="Новые пароли не совпадают")

        user.password_hash = hash_password(payload.new_password)
        db.commit()

        return {"message": "Пароль изменён"}
    finally:
        db.close()


@app.post("/auth/request-password-reset")
def request_password_reset(payload: RequestPasswordResetRequest):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == payload.email).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        code = generate_code()
        expires_at = get_moscow_time() + timedelta(minutes=5)

        reset_code = PasswordResetCode(
            user_id=user.id,
            code=code,
            expires_at=expires_at,
            is_used=False,
        )

        db.add(reset_code)
        db.commit()

        send_reset_code_email(user.email, code)

        return {"message": "Код отправлен на email"}
    finally:
        db.close()


@app.post("/auth/reset-password")
def reset_password(payload: ResetPasswordRequest):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == payload.email).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        if payload.new_password != payload.confirm_new_password:
            raise HTTPException(status_code=400, detail="Пароли не совпадают")

        reset_code = (
            db.query(PasswordResetCode)
            .filter(
                PasswordResetCode.user_id == user.id,
                PasswordResetCode.code == payload.code,
                PasswordResetCode.is_used == False,
            )
            .order_by(PasswordResetCode.id.desc())
            .first()
        )

        if not reset_code:
            raise HTTPException(status_code=400, detail="Неверный код")

        if get_moscow_time() > reset_code.expires_at:
            raise HTTPException(status_code=400, detail="Код истёк")

        reset_code.is_used = True
        user.password_hash = hash_password(payload.new_password)
        db.commit()

        return {"message": "Пароль восстановлен"}
    finally:
        db.close()


@app.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "username": current_user.username,
        "email": current_user.email,
        "last_login_at": current_user.last_login_at.isoformat() if current_user.last_login_at else None,
    }

@app.put("/portfolios/{portfolio_id}")
def update_portfolio(portfolio_id: int, payload: UpdatePortfolioRequest, current_user: User = Depends(get_current_user)):
    db = SessionLocal()
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()

        if not portfolio:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        portfolio.name = payload.name
        db.commit()

        return {"message": "Портфель обновлён"}
    finally:
        db.close() 

@app.post("/portfolios")
def create_portfolio(
    payload: CreatePortfolioRequest,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        portfolio = Portfolio(
            user_id=current_user.id,
            name=payload.name
        )
        db.add(portfolio)
        db.commit()
        db.refresh(portfolio)

        return {
            "message": "Портфель создан",
            "portfolio_id": portfolio.id,
            "name": portfolio.name,
            "user_id": current_user.id,
        }
    finally:
        db.close()

@app.get("/portfolios")
def get_portfolios(current_user: User = Depends(get_current_user)):
    db = SessionLocal()
    try:
        portfolios = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()

        return [
            {
                "id": p.id,
                "name": p.name,
                "created_at": p.created_at.isoformat(),
            }
            for p in portfolios
        ]
    finally:
        db.close()



@app.post("/portfolios/{portfolio_id}/assets")
def add_asset_to_portfolio(
    portfolio_id: int,
    payload: AddPortfolioAssetRequest,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        portfolio = (
            db.query(Portfolio)
            .filter(Portfolio.id == portfolio_id, Portfolio.user_id == current_user.id)
            .first()
        )

        if not portfolio:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        ticker = validate_ticker(payload.ticker)

        asset = PortfolioAsset(
            portfolio_id=portfolio.id,
            ticker=ticker,
            weight=payload.weight,
        )
        db.add(asset)
        db.commit()
        db.refresh(asset)

        return {
            "message": "Акция добавлена в портфель",
            "portfolio_id": portfolio.id,
            "asset_id": asset.id,
            "ticker": asset.ticker,
            "weight": asset.weight,
        }
    finally:
        db.close()

@app.get("/portfolios/{portfolio_id}")
def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        portfolio = (
            db.query(Portfolio)
            .filter(Portfolio.id == portfolio_id, Portfolio.user_id == current_user.id)
            .first()
        )

        if not portfolio:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        return {
            "portfolio_id": portfolio.id,
            "name": portfolio.name,
            "user_id": portfolio.user_id,
            "assets": [
                {
                    "asset_id": asset.id,
                    "ticker": asset.ticker,
                    "weight": asset.weight,
                }
                for asset in portfolio.assets
            ],
        }
    finally:
        db.close()



@app.get("/portfolios/{portfolio_id}")
def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        portfolio = (
            db.query(Portfolio)
            .filter(Portfolio.id == portfolio_id, Portfolio.user_id == current_user.id)
            .first()
        )

        if not portfolio:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        return {
            "portfolio_id": portfolio.id,
            "name": portfolio.name,
            "user_id": portfolio.user_id,
            "assets": [
                {
                    "asset_id": asset.id,
                    "ticker": asset.ticker,
                    "weight": asset.weight,
                }
                for asset in portfolio.assets
            ],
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
@app.get("/portfolios/{portfolio_id}/analyze")
def analyze_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        portfolio = (
            db.query(Portfolio)
            .filter(
                Portfolio.id == portfolio_id,
                Portfolio.user_id == current_user.id
            )
            .first()
        )

        if not portfolio:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        if not portfolio.assets:
            raise HTTPException(status_code=400, detail="Портфель пустой")

        results = []

        for asset in portfolio.assets:
            try:
                ticker = validate_ticker(asset.ticker)
                features = calculate_features_from_csv(ticker)
                prediction_result = predict_by_features(features)

                results.append(
                    {
                        "ticker": ticker,
                        "weight": asset.weight,
                        "class_id": prediction_result["class_id"],
                        "category": prediction_result["category"],
                        "signal_level": prediction_result["signal_level"],
                        "recommendation": prediction_result["recommendation"],
                        "explanation": prediction_result["explanation"],
                        "summary_explanation": prediction_result["summary_explanation"],
                        "positive_factors": prediction_result["positive_factors"],
                        "negative_factors": prediction_result["negative_factors"],
                        "confidence": prediction_result["confidence"],
                        "probabilities": prediction_result["probabilities"],
                    }
                )

            except Exception as e:
                results.append(
                    {
                        "ticker": asset.ticker,
                        "weight": asset.weight,
                        "error": str(e),
                    }
                )

        valid_results = [r for r in results if "class_id" in r]

        if not valid_results:
            raise HTTPException(
                status_code=400,
                detail="Не удалось проанализировать ни одну акцию из портфеля"
            )

        total_assets = len(valid_results)
        high_risk = sum(1 for r in valid_results if r["class_id"] == 0)
        low_attr = sum(1 for r in valid_results if r["class_id"] == 1)
        moderate_attr = sum(1 for r in valid_results if r["class_id"] == 2)
        high_attr = sum(1 for r in valid_results if r["class_id"] == 3)

        avg_confidence = round(
            sum(r["confidence"] for r in valid_results) / total_assets,
            4
        )

        if high_attr >= max(high_risk, low_attr, moderate_attr):
            portfolio_recommendation = (
                "Портфель в целом демонстрирует высокий инвестиционный потенциал: "
                "в нём преобладают бумаги с положительными характеристиками."
            )
        elif high_risk >= max(low_attr, moderate_attr, high_attr):
            portfolio_recommendation = (
                "Портфель характеризуется повышенным уровнем риска: "
                "значительная часть активов имеет неблагоприятные параметры."
            )
        elif moderate_attr >= max(high_risk, low_attr, high_attr):
            portfolio_recommendation = (
                "Портфель выглядит умеренно сбалансированным: "
                "в нём преобладают активы со средним уровнем инвестиционной привлекательности."
            )
        else:
            portfolio_recommendation = (
                "Портфель требует дополнительного анализа: "
                "выраженного положительного сигнала по составу не наблюдается."
            )

        return {
            "portfolio_id": portfolio.id,
            "portfolio_name": portfolio.name,
            "summary": {
                "total_assets": total_assets,
                "high_risk_count": high_risk,
                "low_attractiveness_count": low_attr,
                "moderate_attractiveness_count": moderate_attr,
                "high_attractiveness_count": high_attr,
                "average_confidence": avg_confidence,
                "portfolio_recommendation": portfolio_recommendation,
            },
            "results": results,
        }

    finally:
        db.close()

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
        "return_30d": features.return_30d,
        "return_90d": features.return_90d,
        "volatility_30d": features.volatility_30d,
        "price_to_ma30": features.price_to_ma30,
        "price_to_ma90": features.price_to_ma90,
        "avg_volume_30d": features.avg_volume_30d,
        "max_drawdown_90d": features.max_drawdown_90d,
        "sharpe_like_30d": features.sharpe_like_30d,
    }

    prediction_result = predict_by_features(features_dict)

    return {
        "features": features_dict,
        **prediction_result,
    }


@app.get("/chart/{ticker}")
def get_chart(ticker: str, limit: int = 120):
    ticker = validate_ticker(ticker)

    file_path = DATA_DIR / f"{ticker}.csv"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Нет данных")

    df = pd.read_csv(file_path)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").tail(limit)

    #Добавляем индикаторы
    df["ma_30"] = df["close"].rolling(30).mean()
    df["ma_7"] = df["close"].rolling(7).mean()

    return {
        "ticker": ticker,
        "chart": [
            {
                "date": str(row["date"].date()),
                "close": float(row["close"]),
                "ma_7": float(row["ma_7"]) if not pd.isna(row["ma_7"]) else None,
                "ma_30": float(row["ma_30"]) if not pd.isna(row["ma_30"]) else None,
                "volume": float(row["volume"]),
            }
            for _, row in df.iterrows()
        ]
    }
   

@app.get("/my-predictions")
def get_my_predictions(current_user: User = Depends(get_current_user)):
    db = SessionLocal()
    try:
        predictions = (
            db.query(PredictionHistory)
            .filter(PredictionHistory.user_id == current_user.id)
            .order_by(PredictionHistory.created_at.desc())
            .all()
        )

        return {
            "user_id": current_user.id,
            "username": current_user.username,
            "count": len(predictions),
            "predictions": [
                {
                    "prediction_id": p.id,
                    "ticker": p.ticker,
                    "class_id": p.class_id,
                    "category": p.category,
                    "signal_level": p.signal_level,
                    "recommendation": p.recommendation,
                    "confidence": p.confidence,
                    "created_at": p.created_at.isoformat() if p.created_at else None,
                }
                for p in predictions
            ],
        }
    finally:
        db.close()

@app.get("/features/{ticker}")
def get_features_by_ticker(ticker: str):
    ticker = validate_ticker(ticker)
    features = calculate_features_from_csv(ticker)

    return {
        "ticker": ticker,
        "features": features,
    }

@app.get("/chart-with-predictions/{ticker}")
def chart_with_predictions(ticker: str, limit: int = 120):
    ticker = validate_ticker(ticker)

    file_path = DATA_DIR / f"{ticker}.csv"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Нет данных")

    df = pd.read_csv(file_path)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # признаки
    df["return_7d"] = df["close"].pct_change(7)
    df["return_14d"] = df["close"].pct_change(14)
    df["return_30d"] = df["close"].pct_change(30)
    df["return_90d"] = df["close"].pct_change(90)

    df["daily_return"] = df["close"].pct_change()
    df["volatility_30d"] = df["daily_return"].rolling(30).std()

    df["ma_30"] = df["close"].rolling(30).mean()
    df["ma_90"] = df["close"].rolling(90).mean()

    df["price_to_ma30"] = df["close"] / df["ma_30"]
    df["price_to_ma90"] = df["close"] / df["ma_90"]

    df["avg_volume_30d"] = df["volume"].rolling(30).mean()

    df["max_drawdown_90d"] = (
        df["close"] / df["close"].rolling(90).max() - 1
    )

    df["sharpe_like_30d"] = (
        df["return_30d"] / df["volatility_30d"]
    )

    df = df.dropna().tail(limit)

    # предсказания
    results = []

    for _, row in df.iterrows():
        features = {
            "return_7d": row["return_7d"],
            "return_14d": row["return_14d"],
            "return_30d": row["return_30d"],
            "return_90d": row["return_90d"],
            "volatility_30d": row["volatility_30d"],
            "price_to_ma30": row["price_to_ma30"],
            "price_to_ma90": row["price_to_ma90"],
            "avg_volume_30d": row["avg_volume_30d"],
            "max_drawdown_90d": row["max_drawdown_90d"],
            "sharpe_like_30d": row["sharpe_like_30d"],
        }

        pred = int(model.predict(pd.DataFrame([features]))[0])

        results.append({
            "date": str(row["date"].date()),
            "close": float(row["close"]),
            "class_id": pred
        })

    return {
        "ticker": ticker,
        "data": results
    }

@app.get("/history/{ticker}")
def get_history_by_ticker(ticker: str,current_user: User = Depends(get_current_user), limit: int = 100):
    ticker = validate_ticker(ticker)
    history = load_history_from_csv(ticker, limit)

    return {
        "ticker": ticker,
        "count": len(history),
        "history": history,
    }


@app.get("/predict-from-ticker/{ticker}")
def predict_from_ticker(
    ticker: str,
    current_user: User = Depends(get_current_user)
):
    ticker = validate_ticker(ticker)
    features = calculate_features_from_csv(ticker)
    prediction_result = predict_by_features(features)

    db = SessionLocal()
    try:
        prediction = PredictionHistory(
            user_id=current_user.id,
            ticker=ticker,
            class_id=prediction_result["class_id"],
            category=prediction_result["category"],
            signal_level=prediction_result["signal_level"],
            recommendation=prediction_result["recommendation"],
            confidence=prediction_result["confidence"],
        )
        db.add(prediction)
        db.commit()
        db.refresh(prediction)

        return {
            "prediction_id": prediction.id,
            "user_id": current_user.id,
            "ticker": ticker,
            "features": features,
            **prediction_result,
        }
    finally:
        db.close()

@app.get("/test-email")
def test_email(email: str):
    return send_reset_code_email(email, "123456")

