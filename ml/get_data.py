import os
from datetime import datetime, timedelta

import pandas as pd
import requests

TICKERS = [
    "SBER","GAZP","VTBR","LKOH","ROSN","NVTK","MGNT","MOEX","CHMF","ALRS",
    "GMKN","RUAL","PLZL","AFLT","PHOR","IRAO","TATN","SNGS","MTSS","YDEX",

    "MAGN","HYDR","FEES","OGKB","TGKA","LSRG","PIKK","MRKP","MRKC",
    "MRKV","MRKZ","MRKS","MRKU","MRKY",

    "BANEP","BANE","TRNFP","TRNFP_p","AKRN","APTK","BSPB","CBOM","RNFT","ENPG",
    "ELFV","KMAZ","KAZT","KAZTP","KLSB","KRKN","KRKNP","KROT",

    "KROTP","LSNG","LSNGP","MFGS","MFGSP","MSRS","MSNG",
    "NLMK","NKNC","NKNCP","NMTP","NSVZ","OKEY","OMZZP","PRMB",

    "QIWI","RASP","RTKM","RTKMP","SFIN","SIBN","SNGSP","STSB","STSBP","SVAV",
    "TGKN","TTLK","UGLD","USBN","UWGN","VGSB","VGSBP"
]
DAYS_BACK = 400


def fetch_moex_candles(ticker: str, from_date: str, till_date: str) -> pd.DataFrame:
    url = (
        f"https://iss.moex.com/iss/engines/stock/markets/shares/"
        f"securities/{ticker}/candles.json"
    )

    params = {
        "from": from_date,
        "till": till_date,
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
        return pd.DataFrame()

    df = pd.DataFrame(rows, columns=columns)

    needed_columns = ["begin", "open", "high", "low", "close", "volume"]
    missing = [col for col in needed_columns if col not in df.columns]
    if missing:
        raise ValueError(f"{ticker}: отсутствуют колонки {missing}")

    df = df[needed_columns].copy()
    df.rename(columns={"begin": "date"}, inplace=True)

    df["date"] = pd.to_datetime(df["date"]).dt.date

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna().sort_values("date").reset_index(drop=True)
    return df


def main() -> None:
    os.makedirs("data", exist_ok=True)

    today = datetime.today().date()
    from_date = today - timedelta(days=DAYS_BACK)

    from_str = from_date.strftime("%Y-%m-%d")
    till_str = today.strftime("%Y-%m-%d")

    print(f"Загружаем данные за период: {from_str} -> {till_str}")

    for ticker in TICKERS:
        try:
            print(f"\nЗагрузка {ticker}...")
            df = fetch_moex_candles(ticker, from_str, till_str)

            if df.empty:
                print(f"{ticker}: данные не найдены")
                continue

            output_path = f"data/{ticker}.csv"
            df.to_csv(output_path, index=False)

            print(f"{ticker}: сохранено {len(df)} строк")
            print(df.tail(3))

        except Exception as e:
            print(f"{ticker}: ошибка -> {e}")


if __name__ == "__main__":
    main()