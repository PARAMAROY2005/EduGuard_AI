import pandas as pd
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "data" / "data.csv"
df = pd.read_csv(path, sep=";")
print("Shape:", df.shape)
print("Missing values:", df.isna().sum().sum())
print(df["Target"].value_counts())
