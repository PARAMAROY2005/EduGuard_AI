from pathlib import Path
import json
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_curve, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

root = Path(__file__).resolve().parents[1]
data = pd.read_csv(root / "data/data.csv", sep=";").drop_duplicates().dropna()
data.columns = data.columns.str.strip()
known = data[data.Target.isin(["Graduate", "Dropout"])]
features = ["Admission grade", "Age at enrollment", "Tuition fees up to date",
            "Scholarship holder", "Debtor", "Curricular units 1st sem (enrolled)",
            "Curricular units 1st sem (approved)", "Curricular units 1st sem (grade)"]
target = (known.Target == "Dropout").astype(int)
X, T, y, u = train_test_split(known[features], target, test_size=.2,
                              random_state=42, stratify=target)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X, y)
p = model.predict_proba(T)[:, 1]
fp, tp, _ = roc_curve(u, p)
importance = permutation_importance(model, T, u, random_state=42, n_repeats=30,
                                    scoring="roc_auc").importances_mean
g = known[features[-1]]
bins = [g < 10, (g >= 10) & (g < 12), (g >= 12) & (g < 14), g >= 14]
report = dict(outcomes=data.Target.value_counts().to_dict(),
              grades=[[int(target[b].sum()), int(b.sum())] for b in bins],
              risk=[int((p < .3).sum()), int(((p >= .3) & (p < .7)).sum()), int((p >= .7).sum())],
              accuracy=[1-u.mean(), model.score(X,y), model.score(T,u)],
              matrix=confusion_matrix(u,model.predict(T)).tolist(),
              roc=list(zip(fp.round(6),tp.round(6))), auc=roc_auc_score(u,p),
              importance=importance.round(5).tolist(), train=len(X), test=len(T))
(root / "predictor/evaluation.json").write_text(json.dumps(report), encoding="utf8")
