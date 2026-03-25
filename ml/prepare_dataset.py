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
    if row["return_30d"] > 0.05 and row["volatility_30d"] < 0.03:
        return 2  # привлекательная
    elif row["return_30d"] < -0.05 or row["volatility_30d"] > 0.05:
        return 0  # рискованная
    else:
        return 1  # нейтральная


def main():
    all_data = []

    for ticker in TICKERS:
        file_path = f"data/{ticker}.csv"

        if not os.path.exists(file_path):
            print(f"{ticker}: файл не найден, пропускаем")
            continue

        df = pd.read_csv(file_path)

        if df.empty:
            print(f"{ticker}: пустой файл, пропускаем")
            continue

        df["ticker"] = ticker
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)

        # Базовые признаки
        df["return_7d"] = df["close"].pct_change(periods=7)
        df["return_14d"] = df["close"].pct_change(periods=14)
        df["return_30d"] = df["close"].pct_change(periods=30)

        df["daily_return"] = df["close"].pct_change()
        df["volatility_30d"] = df["daily_return"].rolling(window=30).std()

        # Дополнительные признаки
        df["ma_7"] = df["close"].rolling(window=7).mean()
        df["ma_30"] = df["close"].rolling(window=30).mean()
        df["avg_volume_30d"] = df["volume"].rolling(window=30).mean()
        df["price_to_ma30"] = df["close"] / df["ma_30"]

        # Целевая переменная
        df["class"] = df.apply(classify, axis=1)

        all_data.append(df)

    if not all_data:
        raise ValueError("Нет данных для объединения")

    final_df = pd.concat(all_data, ignore_index=True)

    # Удаляем строки, где не хватает данных для признаков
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
                "volatility_30d",
                "price_to_ma30",
                "class",
            ]
        ].tail()
    )


if __name__ == "__main__":
    main()