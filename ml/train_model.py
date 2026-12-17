import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

# 1. Load dataset
df = pd.read_csv("data/data.csv", sep=";")
df.columns = df.columns.str.strip()

# 2. Data cleaning
df = df.drop_duplicates().dropna()

# 3. Select students with known final outcomes
df = df[df["Target"].isin(["Dropout", "Graduate"])]

# 4. Feature selection
features = [
    "Admission grade",
    "Age at enrollment",
    "Tuition fees up to date",
    "Scholarship holder",
    "Debtor",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
]

X = df[features]

# 5. Target encoding
y = (df["Target"] == "Dropout").astype(int)

# 6. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 7. Create ML pipeline
model = Pipeline(
    [("scaler", StandardScaler()), ("classifier", LogisticRegression(max_iter=1000))]
)

# 8. Model training
model.fit(X_train, y_train)

# 9. Model prediction
y_pred = model.predict(X_test)

# 10. Model evaluation
print("Training Data:", X_train.shape)
print("Testing Data:", X_test.shape)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 11. Save model
joblib.dump(model, "models/dropout_model.pkl")

print("\nModel Saved Successfully!")
