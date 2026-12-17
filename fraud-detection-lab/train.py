from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

def main():
    X, y = make_classification(
        n_samples=6000, n_features=12, n_informative=7, n_redundant=2,
        weights=[0.97, 0.03], class_sep=1.1, random_state=42
    )
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )
    model = make_pipeline(StandardScaler(),
                          LogisticRegression(class_weight="balanced", max_iter=1000))
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    probability = model.predict_proba(X_test)[:, 1]
    print("Confusion matrix [ [TN, FP], [FN, TP] ]:")
    print(confusion_matrix(y_test, pred))
    print("\nClassification report:")
    print(classification_report(y_test, pred, digits=3, zero_division=0))
    print(f"ROC-AUC: {roc_auc_score(y_test, probability):.3f}")
    print("\nNote: synthetic benchmark only; threshold selection requires business and risk analysis.")

if __name__ == "__main__":
    main()
