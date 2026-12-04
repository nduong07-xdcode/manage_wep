from tempfile import NamedTemporaryFile
from pathlib import Path
from datetime import datetime, timezone

import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .schema import MODEL_PATH


def train():
    data = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(
        data.data, data.target_names[data.target], test_size=0.2,
        stratify=data.target, random_state=42,
    )
    model = make_pipeline(StandardScaler(), SVC())
    model.fit(x_train, y_train)
    version = datetime.now(timezone.utc).strftime("iris-svm-%Y%m%dT%H%M%S%fZ")
    with NamedTemporaryFile(dir=MODEL_PATH.parent, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        joblib.dump({"model": model, "version": version}, path)
        path.replace(MODEL_PATH)
    finally:
        path.unlink(missing_ok=True)
    print(f"{version}: {model.score(x_test, y_test):.1%} on {len(y_test)} held-out samples")


if __name__ == "__main__":
    train()
