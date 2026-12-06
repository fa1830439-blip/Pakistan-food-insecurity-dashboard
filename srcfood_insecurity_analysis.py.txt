import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

DATA_PATH = "data/food_insecurity_pakistan.csv"
OUTPUT_PATH = "output/district_food_insecurity_ranking.csv"
CHART_PATH = "output/top_risk_districts.png"

FEATURES = [
    "food_consumption_score",
    "household_hunger_scale",
    "reduced_coping_strategy_index",
    "stunting_pct",
    "wasting_pct",
    "poverty_pct",
    "food_inflation_pct",
    "rainfall_mm",
    "improved_water_access_pct",
    "road_access_pct",
    "rural_population_pct"
]


def clean_data(df):
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    df["district"] = df["district"].str.strip().str.title()
    df["province"] = df["province"].str.strip().str.title()
    df = df.drop_duplicates(subset=["district", "province"])

    numeric_cols = [
        col for col in df.columns
        if df[col].dtype != object and col != "urgent_action"
    ]

    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
    return df


def main():
    df = pd.read_csv(DATA_PATH)
    df = clean_data(df)

    if "urgent_action" not in df.columns:
        df["urgent_action"] = (
            df["fies_moderate_severe_pct"] >= 20
        ).astype(int)

    X = df[FEATURES]
    y = df["urgent_action"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            max_depth=6,
            class_weight="balanced",
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    print(classification_report(y_test, predictions))
    print("ROC-AUC:", round(roc_auc_score(y_test, probabilities), 3))

    cv_scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc")
    print("Cross-validation ROC-AUC:", round(cv_scores.mean(), 3))

    df["predicted_urgency_probability"] = model.predict_proba(X)[:, 1]

    def risk_tier(probability):
        if probability >= 0.75:
            return "Critical"
        elif probability >= 0.50:
            return "High"
        elif probability >= 0.25:
            return "Medium"
        return "Low"

    df["risk_tier"] = df["predicted_urgency_probability"].apply(risk_tier)

    ranking = df.sort_values(
        "predicted_urgency_probability",
        ascending=False
    )[[
        "district",
        "province",
        "population",
        "fies_moderate_severe_pct",
        "predicted_urgency_probability",
        "risk_tier"
    ]]

    ranking.to_csv(OUTPUT_PATH, index=False)

    top_districts = ranking.head(15)

    plt.figure(figsize=(10, 6))
    plt.barh(
        top_districts["district"],
        top_districts["predicted_urgency_probability"]
    )
    plt.xlabel("Predicted Urgency Probability")
    plt.title("Top 15 Districts Requiring Food-Security Attention")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(CHART_PATH)

    print("Saved ranking:", OUTPUT_PATH)
    print("Saved chart:", CHART_PATH)


if __name__ == "__main__":
    main()