import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from cleaning import clean_data

data = {
    "InvoiceNo": [1001, 1001, 1002, 1003, 1004, 1005, 1006],
    "Description": ["  APPLE ", "  APPLE ", "BANANA", "ORANGE", "MANGO", "GRAPES", "PEAR"],
    "Quantity": [2, 2, -1, 1, 3, 4, 1],
    "Price": [10, 10, 10, 0, 20, 15, 30],
    "InvoiceDate": ["2024-01-01", "2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "bad-date", "2024-01-05"],
    "CustomerID": [101, 101, 102, 103, None, 104, 105]
}

df = pd.DataFrame(data)
cleaned = clean_data(df)
print(cleaned)

assert len(cleaned) == 2
assert cleaned.iloc[0]["Description"] == "APPLE"
assert (cleaned["Quantity"] > 0).all()
assert cleaned["CustomerID"].isna().sum() == 0
assert cleaned["InvoiceDate"].isna().sum() == 0

print("All tests passed ✅")