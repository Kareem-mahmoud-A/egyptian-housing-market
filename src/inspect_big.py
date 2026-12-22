import pandas as pd

p = "/workspace/eg-housing/kaggle/waddahali/propertyfinder.csv"
df = pd.read_csv(p, nrows=2000, low_memory=False)
print("cols", len(df.columns))
for c in df.columns:
    print(" -", c, "|", df[c].dtype, "|", str(df[c].dropna().iloc[0])[:60] if df[c].notna().any() else "")
