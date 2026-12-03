"""EDA y evaluación reproducible de modelos de viabilidad."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import sklearn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ml.viabilidad import FEATURES, LABELS, MODEL_PATH  # noqa: E402

DATA_PATH = ROOT / "data" / "dataset_clasificacion_sintetico.csv"
OUTPUT = ROOT / "outputs"
SEED = 42


def binary_metrics(model, X: pd.DataFrame, y: pd.Series) -> dict:
    pred = model.predict(X)
    probability = model.predict_proba(X)[:, 1]
    return {
        "accuracy": accuracy_score(y, pred),
        "precision_macro": precision_score(y, pred, average="macro", zero_division=0),
        "recall_macro": recall_score(y, pred, average="macro", zero_division=0),
        "f1_macro": f1_score(y, pred, average="macro", zero_division=0),
        "roc_auc": roc_auc_score(y, probability),
    }


def save_eda(data: pd.DataFrame) -> None:
    OUTPUT.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(7, 4))
    order = ["Viable", "Requiere ajuste"]
    sns.countplot(data=data, x="viabilidad", order=order, hue="viabilidad", legend=False,
                  palette={"Viable": "#FF0082", "Requiere ajuste": "#191819"})
    plt.title("Escenarios sintéticos por clase")
    plt.xlabel("Clasificación según las reglas del motor")
    plt.ylabel("Número de escenarios")
    plt.tight_layout()
    plt.savefig(OUTPUT / "distribucion_clases.png", dpi=160)
    plt.close()

    plt.figure(figsize=(9, 6))
    corr = data[FEATURES].corr(numeric_only=True)
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="vlag", center=0, square=True)
    plt.title("Correlación entre variables de entrada")
    plt.tight_layout()
    plt.savefig(OUTPUT / "correlacion_variables.png", dpi=160)
    plt.close()

    fig, axes = plt.subplots(2, 4, figsize=(14, 7))
    for ax, feature in zip(axes.flat, FEATURES):
        sns.histplot(data=data, x=feature, hue="viabilidad", element="step", stat="density",
                     common_norm=False, ax=ax, palette={"Viable": "#FF0082", "Requiere ajuste": "#191819"})
        ax.set_title(feature.replace("_", " ").capitalize())
        ax.set_ylabel("Densidad")
    plt.tight_layout()
    plt.savefig(OUTPUT / "distribucion_variables.png", dpi=160)
    plt.close()


def main() -> None:
    data = pd.read_csv(DATA_PATH)
    X = data[FEATURES].copy()
    y = data["viabilidad"].map(LABELS).astype(int)
    save_eda(data)

    # 70 % entrenamiento, 15 % validación y 15 % prueba final, estratificados.
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=SEED, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=SEED, stratify=y_temp
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    logistic = make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1500, class_weight="balanced", random_state=SEED)
    )
    tree = DecisionTreeClassifier(class_weight="balanced", random_state=SEED)
    forest_search = GridSearchCV(
        RandomForestClassifier(class_weight="balanced", random_state=SEED, n_jobs=-1),
        param_grid={
            "n_estimators": [100, 200],
            "max_depth": [5, 7],
            "min_samples_leaf": [5, 10],
        },
        scoring="f1_macro",
        cv=cv,
        n_jobs=-1,
        refit=True,
    )
    candidates = [("Regresión logística", logistic), ("Árbol de decisión", tree)]
    trained: dict[str, object] = {}
    rows: list[dict] = []

    for name, model in candidates:
        model.fit(X_train, y_train)
        trained[name] = model
        train_score = accuracy_score(y_train, model.predict(X_train))
        val_score = accuracy_score(y_val, model.predict(X_val))
        cv_scores = []
        # La CV se limita al conjunto de entrenamiento; validación y prueba quedan fuera.
        from sklearn.model_selection import cross_val_score
        cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1_macro", n_jobs=-1)
        rows.append({
            "modelo": name,
            "accuracy_entrenamiento": train_score,
            "accuracy_validacion": val_score,
            "diferencia_abs_pp": abs(train_score - val_score) * 100,
            "f1_macro_cv_media": cv_scores.mean(),
            "f1_macro_cv_desv": cv_scores.std(),
            "mejor_configuracion": "parámetros base",
        })

    forest_search.fit(X_train, y_train)
    forest = forest_search.best_estimator_
    trained["Random Forest ajustado"] = forest
    train_score = accuracy_score(y_train, forest.predict(X_train))
    val_score = accuracy_score(y_val, forest.predict(X_val))
    rows.append({
        "modelo": "Random Forest ajustado",
        "accuracy_entrenamiento": train_score,
        "accuracy_validacion": val_score,
        "diferencia_abs_pp": abs(train_score - val_score) * 100,
        "f1_macro_cv_media": forest_search.best_score_,
        "f1_macro_cv_desv": float("nan"),
        "mejor_configuracion": json.dumps(forest_search.best_params_, ensure_ascii=False),
    })

    comparison = pd.DataFrame(rows).sort_values("f1_macro_cv_media", ascending=False)
    comparison.to_csv(OUTPUT / "comparacion_modelos.csv", index=False, float_format="%.5f")

    # Selección por F1 macro medio en CV; la prueba final no interviene en la selección.
    selected_name = str(comparison.iloc[0]["modelo"])
    selected = trained[selected_name]
    test_metrics = binary_metrics(selected, X_test, y_test)
    test_pred = selected.predict(X_test)
    test_prob = selected.predict_proba(X_test)[:, 1]
    report = classification_report(
        y_test, test_pred, labels=[0, 1], target_names=["Requiere ajuste", "Viable"],
        output_dict=True, zero_division=0,
    )
    pd.DataFrame(report).transpose().to_csv(OUTPUT / "informe_clasificacion.csv", float_format="%.5f")
    pd.DataFrame(
        confusion_matrix(y_test, test_pred, labels=[0, 1]),
        index=["Real: requiere ajuste", "Real: viable"],
        columns=["Pred.: requiere ajuste", "Pred.: viable"],
    ).to_csv(OUTPUT / "matriz_confusion.csv")

    if hasattr(selected, "feature_importances_"):
        importance = selected.feature_importances_
    elif hasattr(selected, "named_steps") and hasattr(selected.named_steps.get("logisticregression"), "coef_"):
        importance = np.abs(selected.named_steps["logisticregression"].coef_[0])
    else:
        importance = np.zeros(len(FEATURES))
    importance_df = pd.DataFrame({"variable": FEATURES, "importancia": importance}).sort_values("importancia", ascending=False)
    importance_df.to_csv(OUTPUT / "importancia_variables.csv", index=False, float_format="%.6f")

    cm = confusion_matrix(y_test, test_pred, labels=[0, 1])
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="rocket_r", xticklabels=["Ajustar", "Viable"], yticklabels=["Ajustar", "Viable"])
    plt.title(f"Matriz de confusión · {selected_name}")
    plt.xlabel("Predicción del modelo")
    plt.ylabel("Etiqueta de referencia")
    plt.tight_layout()
    plt.savefig(OUTPUT / "matriz_confusion.png", dpi=160)
    plt.close()

    fpr, tpr, _ = roc_curve(y_test, test_prob)
    plt.figure(figsize=(6, 5))
    plt.plot(fpr, tpr, color="#FF0082", lw=2, label=f"ROC AUC = {test_metrics['roc_auc']:.3f}")
    plt.plot([0, 1], [0, 1], color="#777", linestyle="--", label="Azar")
    plt.xlabel("Tasa de falsos positivos")
    plt.ylabel("Tasa de verdaderos positivos")
    plt.title("Curva ROC · prueba final")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(OUTPUT / "curva_roc.png", dpi=160)
    plt.close()

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(selected, MODEL_PATH)
    gap = abs(accuracy_score(y_train, selected.predict(X_train)) - accuracy_score(y_val, selected.predict(X_val)))
    summary = {
        "problema": "Clasificación binaria de viabilidad de la planificación",
        "clase_positiva": "Viable",
        "unidad_analisis": "configuración sintética de sesión",
        "n_escenarios": len(data),
        "version_scikit_learn": sklearn.__version__,
        "semilla": SEED,
        "split_porcentaje": {"entrenamiento": 70, "validacion": 15, "prueba": 15},
        "cv": "StratifiedKFold de 5 particiones sobre entrenamiento",
        "modelo_seleccionado": selected_name,
        "mejor_configuracion_random_forest": forest_search.best_params_,
        "f1_macro_cv_random_forest": float(forest_search.best_score_),
        "accuracy_entrenamiento": float(accuracy_score(y_train, selected.predict(X_train))),
        "accuracy_validacion": float(accuracy_score(y_val, selected.predict(X_val))),
        "diferencia_entrenamiento_validacion_pp": float(gap * 100),
        "criterio_overfitting_menor_5pp": bool(gap < 0.05),
        "metricas_prueba": {k: float(v) for k, v in test_metrics.items()},
        "distribucion_clases": {str(k): int(v) for k, v in data["viabilidad"].value_counts().items()},
        "variables": FEATURES,
        "etiquetas": {str(k): v for k, v in LABELS.items()},
        "nota": "Evaluación de escenarios sintéticos etiquetados con las reglas del simulador; no mide conducta ni demanda real.",
    }
    (OUTPUT / "resumen_modelo.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUTPUT / "mejores_parametros.json").write_text(json.dumps(forest_search.best_params_, indent=2), encoding="utf-8")

    print("Modelos comparados (selección por F1 macro en CV):")
    print(comparison.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print(f"\nModelo seleccionado: {selected_name}")
    print(f"Brecha train/validación: {gap * 100:.2f} puntos porcentuales")
    print(f"¿Cumple <5 pp?: {'Sí' if gap < .05 else 'No'}")
    print("\nMétricas finales en prueba:")
    print(json.dumps({k: round(float(v), 4) for k, v in test_metrics.items()}, indent=2))
    print(f"\nArtefacto: {MODEL_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
