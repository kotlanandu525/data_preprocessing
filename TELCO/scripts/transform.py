import os
import pandas as pd
def transform_data(raw_path):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # go up one level
    staged_dir = os.path.join(base_dir, "data", "staged")
    os.makedirs(staged_dir, exist_ok=True)
 
    df = pd.read_csv(raw_path)
 
    # --- 1️⃣ Handle missing values ---
    df['TotalCharges']=pd.to_numeric(df['TotalCharges'],errors='coerce')
    numcols=["tenure","MonthlyCharges","TotalCharges"]
    for col in numcols:
        df[col]=df[col].fillna(df[col].median())
    categorical_cols=df.select_dtypes(include=["object"]).columns
    for col in categorical_cols:
        df[col]=df[col].fillna("unknown")

    # --- 2️⃣ Feature engineering ---
    df["tenure_group"] = pd.cut(
    df["tenure"],
    bins=[0, 12, 36, 60, 999],
    labels=["New", "Regular", "Loyal", "Champion"],
    include_lowest=True
)
 
    df["monthly_charge_segment"] = pd.cut(
    df["MonthlyCharges"],
    bins=[0, 30, 70, df["MonthlyCharges"].max()],
    labels=["Low", "Medium", "High"],
    include_lowest=True
)
    df['is_multiline_user']=df["MultipleLines"].apply(
    lambda x: 1 if x == "Yes" else 0
)
    # --- 3️⃣ Drop unnecessary columns ---
    df=df.drop(columns=['customerID',"gender"])
 
    # --- 4️⃣ Save transformed data ---
    staged_path = os.path.join(staged_dir, "churn_transformed.csv")
    df.to_csv(staged_path, index=False)
    print(f"✅ Data transformed and saved at: {staged_path}")
    return staged_path
 
 
if __name__ == "__main__":
    from extract import extract_data
    raw_path = extract_data()
    transform_data(raw_path)
 