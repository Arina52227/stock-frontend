import pandas as pd

# загружаем данные
df = pd.read_csv("data/aapl.csv", index_col=0, parse_dates=True)

# доходность за 30 дней
df["return_30d"] = df["close"].pct_change(periods=30)

# доходность за 7 дней
df["return_7d"] = df["close"].pct_change(periods=7)

# дневная доходность
df["daily_return"] = df["close"].pct_change()

# волатильность за 30 дней
df["volatility_30d"] = df["daily_return"].rolling(window=30).std()

# сохраняем результат
df.to_csv("data/aapl_features.csv")

print(df[["close", "return_30d", "return_7d", "volatility_30d"]].tail())
def classify(row):
    if row["return_30d"] > 0.05 and row["volatility_30d"] < 0.03:
        return 2  # привлекательная
    elif row["return_30d"] < -0.05 or row["volatility_30d"] > 0.05:
        return 0  # рискованная
    else:
        return 1  # нейтральная


df["class"] = df.apply(classify, axis=1)

df.to_csv("data/aapl_features.csv")

print(df[["return_30d", "volatility_30d", "class"]].tail())