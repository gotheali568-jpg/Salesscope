# Testing Report - Week 4 Day 2

## Test 1: Large File Test
- 1,00,000 rows wali test file banayi cleaned.csv se
- Read time: 0.13 second
- Result: PASS, crash nahi hua
- Dashboard pehle se 5,13,135 orders handle kar raha hai

## Test 2: Empty State Test
- From Date: 01-12-2011, To Date: 01-01-2011 (ulta date)
- Result: Saare cards me 0 dikha, page crash nahi hua
- Refresh karne par saara data wapas aa gaya

## Test 3: Error Handling Test
- Galat API path: 404 Not Found, clean error message
- Galat date (from_date=galat): pehle 500 Internal Server Error crash mila
- Fix: main.py me pd.to_datetime(..., errors="coerce") lagaya
- Fix ke baad: 200 OK, 0 result, koi crash nahi

## Final Result
Teeno test PASS (Test 3 fix ke baad)
## Day 3: Acceptance Criteria Checklist

- Point 3 (Charts + Filters): PASS
    - Region filter: United Kingdom par Total Revenue 10169714 se 8709577 ho gaya
    - Category filter: Low par Total Revenue 8709577 se 990131 ho gaya
    - Date filter: Day 2 ke Test 2 me 0 result aaya tha, matlab date filter kaam kar raha hai
    - Saare charts dikh rahe hain

- Point 4 (Forecast): PASS
    - Next Month Forecast: 215655.58
    - MAPE: 39.05%
    - Best Model: Linear Regression
- Point 5 (EDA Notebook): PASS
    - Total rows (Quantity count): 525461
    - Duplicate: 6065
    - Negative Quantity: 12326
    - Zero ya Negative Price: 3690
    - Shape, columns, missing values aur describe() notebook me hai

    - Point 1 (Messy File Cleaning): PASS
    - Test file ml/test_cleaning.py chalaya
    - 7 messy rows me se duplicate, negative quantity, zero price, blank CustomerID aur bad-date hataya
    - Sirf 2 rows bachi: APPLE aur PEAR
    - Output: All tests passed

    - Point 2 (KPI Hand Match): PASS
    - Code me revenue = quantity * price hai
    - total_revenue = revenue ka sum hai
    - Hand test: APPLE 2 x 10 = 20, PEAR 1 x 30 = 30, total = 50
    - Yehi formula dashboard ke KPI me use hota hai

    - Secrets Check: PASS
    - Koi .env file Git me nahi mili
    - .gitignore me *.db, __pycache__/, *.pyc aur .env jode
    - sales.db ab Git me nahi jayegi