import pandas as pd

def clean_data(df):
    df = df.copy()
    # duplicate hatana
    df = df.drop_duplicates()
    # date sahi karna
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    # naam saaf karna
    df["Description"] = df["Description"].astype(str).str.strip()
    # khali CustomerID hatana
    df = df.dropna(subset=["CustomerID"])
    # galat quantity aur price hatana
    df = df[df["Quantity"] > 0]
    df = df[df["Price"] > 0]
    df = df[df["InvoiceDate"].notna()]
    return df