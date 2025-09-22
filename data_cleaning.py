# data_cleaning.py
# Beginner-friendly script to clean Titanic data.
import os
import pandas as pd
import numpy as np

INPUT = "titanic.csv"
OUTPUT = "titanic_cleaned.csv"

if not os.path.exists(INPUT):
    print("Error: 'titanic.csv' not found in this folder.")
    print("Download it and place it here, then re-run this script.")
    raise SystemExit

df = pd.read_csv(INPUT)
print("Loaded titanic.csv — shape:", df.shape)

print("\nMissing values before:")
print(df.isnull().sum())

# 1) Simple imputation
if "Age" in df.columns:
    df['Age'].fillna(df['Age'].median(), inplace=True)
if "Embarked" in df.columns:
    df['Embarked'].fillna(df['Embarked'].mode()[0], inplace=True)

# Drop 'Cabin' because too many missing values
if 'Cabin' in df.columns:
    df.drop('Cabin', axis=1, inplace=True)

print("\nMissing values after:")
print(df.isnull().sum())

# 2) Encode categorical features (Sex, Embarked) using one-hot
categoricals = [c for c in ['Sex', 'Embarked'] if c in df.columns]
if categoricals:
    df = pd.get_dummies(df, columns=categoricals, drop_first=True)

# 3) Outlier removal on 'Fare' using IQR (if Fare exists)
if 'Fare' in df.columns:
    Q1 = df['Fare'].quantile(0.25)
    Q3 = df['Fare'].quantile(0.75)
    IQR = Q3 - Q1
    low = Q1 - 1.5 * IQR
    high = Q3 + 1.5 * IQR
    before = df.shape[0]
    df = df[(df['Fare'] >= low) & (df['Fare'] <= high)].copy()
    after = df.shape[0]
    print(f"\nRemoved Fare outliers: rows {before} -> {after}")
else:
    print("\n'Fare' column not found; skipped outlier removal.")

# 4) Standardize Age and Fare (mean=0, std=1) if they exist
for col in ['Age', 'Fare']:
    if col in df.columns:
        mean = df[col].mean()
        std = df[col].std()
        if std and not np.isnan(std):
            df[col] = (df[col] - mean) / std
            print(f"Standardized {col}")
        else:
            print(f"Skipped scaling {col} (std is zero or NaN)")

# Save cleaned data
df.to_csv(OUTPUT, index=False)
print(f"\n✅ Cleaning complete. Saved cleaned data as '{OUTPUT}' (shape: {df.shape}).")
