import pandas as pd
import joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# загружаем данные
df = pd.read_csv("data/final_dataset.csv")

# признаки
X = df[
    [
        "return_7d",
        "return_14d",
        "volatility_30d",
        "price_to_ma30",
        "avg_volume_30d",
    ]
]

# целевая переменная
y = df["class"]

# делим данные с сохранением распределения классов
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# модель с учётом дисбаланса
model = RandomForestClassifier(
    random_state=42,
    n_estimators=200,
    class_weight="balanced"
)

# обучение
model.fit(X_train, y_train)

# предсказания
y_pred = model.predict(X_test)

# оценка
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification report:\n")
print(classification_report(y_test, y_pred))

# сохраняем модель
joblib.dump(model, "ml/model.pkl")

feature_importance = pd.Series(model.feature_importances_, index=X.columns)

print("\nВажность признаков:")
print(feature_importance.sort_values(ascending=False))
sorted_importance = feature_importance.sort_values(ascending=True)

plt.figure(figsize=(10, 6))
bars = plt.barh(sorted_importance.index, sorted_importance.values)

plt.title("Feature Importance", fontsize=14)
plt.xlabel("Важность", fontsize=12)
plt.ylabel("Признаки", fontsize=12)

# подписи значений
for i, v in enumerate(sorted_importance.values):
    plt.text(v + 0.005, i, f"{v:.3f}", va="center")

# сетка по оси X
plt.grid(axis="x", linestyle="--", alpha=0.7)

plt.tight_layout()
plt.savefig("ml/feature_importance.png", dpi=300)
plt.show()