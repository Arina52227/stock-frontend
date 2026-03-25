import os
import pandas as pd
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

def classify(row):
    # 0 — высокий риск
    if (
        row["return_30d"] < -0.08
        or row["volatility_30d"] > 0.05
        or row["max_drawdown_90d"] < -0.15
    ):
        return 0

    # 1 — слабая позиция
    if (
        -0.08 <= row["return_30d"] < 0
        or row["price_to_ma30"] < 1
    ):
        return 1

    # 3 — сильный сигнал
    if (
        row["return_30d"] >= 0.08
        and row["return_90d"] >= 0.12
        and row["volatility_30d"] < 0.03
        and row["price_to_ma30"] > 1
        and row["price_to_ma90"] > 1
        and row["max_drawdown_90d"] > -0.10
        and row["sharpe_like_30d"] > 1.0
    ):
        return 3

    # 2 — умеренный потенциал
    return 2


def main():
    all_data = []

    for ticker in TICKERS:
        file_path = f"data/{ticker}.csv"

        if not os.path.exists(file_path):
            continue

        df = pd.read_csv(file_path)

        if df.empty:
            continue

        df["ticker"] = ticker
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)

        # БАЗОВЫЕ ПРИЗНАКИ (ВСЕ ВНУТРИ ЦИКЛА!)
        df["return_7d"] = df["close"].pct_change(7)
        df["return_14d"] = df["close"].pct_change(14)
        df["return_30d"] = df["close"].pct_change(30)
        df["return_90d"] = df["close"].pct_change(90)

        df["daily_return"] = df["close"].pct_change()
        df["volatility_30d"] = df["daily_return"].rolling(30).std()

        df["ma_30"] = df["close"].rolling(30).mean()
        df["ma_90"] = df["close"].rolling(90).mean()

        df["avg_volume_30d"] = df["volume"].rolling(30).mean()

        df["price_to_ma30"] = df["close"] / df["ma_30"]
        df["price_to_ma90"] = df["close"] / df["ma_90"]

        rolling_max_90 = df["close"].rolling(window=90).max()
        df["max_drawdown_90d"] = (df["close"] - rolling_max_90) / rolling_max_90

        df["sharpe_like_30d"] = df["return_30d"] / df["volatility_30d"]

        # КЛАСС
        df["class"] = df.apply(classify, axis=1)

        all_data.append(df)
    # объединяем все данные
    if not all_data:
        print("Нет данных для объединения")
        return

    final_df = pd.concat(all_data)

    final_df = final_df.dropna().reset_index(drop=True)

    final_df.to_csv("data/final_dataset.csv", index=False)

    print("Размер датасета:", final_df.shape)
    print("\nРаспределение классов:")
    print(final_df["class"].value_counts().sort_index())

    print("\nПоследние строки:")
    print(
        final_df[
            [
                "ticker",
                "date",
                "close",
                "return_7d",
                "return_14d",
                "return_30d",
                "return_90d",
                "volatility_30d",
                "price_to_ma30",
                "price_to_ma90",
                "max_drawdown_90d",
                "sharpe_like_30d",
                "class",
            ]
        ].tail()
    )    # объединяем все данные
    if not all_data:
        print("Нет данных для объединения")
        return

    final_df = pd.concat(all_data)

    final_df = final_df.dropna().reset_index(drop=True)

    final_df.to_csv("data/final_dataset.csv", index=False)

    print("Размер датасета:", final_df.shape)
    print("\nРаспределение классов:")
    print(final_df["class"].value_counts().sort_index())

    print("\nПоследние строки:")
    print(
        final_df[
            [
                "ticker",
                "date",
                "close",
                "return_7d",
                "return_14d",
                "return_30d",
                "return_90d",
                "volatility_30d",
                "price_to_ma30",
                "price_to_ma90",
                "max_drawdown_90d",
                "sharpe_like_30d",
                "class",
            ]
        ].tail()
    )

if __name__ == "__main__":
    main()