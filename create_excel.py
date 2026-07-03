
# from sqlalchemy import create_engine
# import pandas as pd

# engine = create_engine("mysql+mysqlconnector://root:actowiz@localhost/zillow_new")

# df = pd.read_sql("SELECT * FROM `property_details3`", engine)

# df.to_excel("zillow_22062026_v1.xlsx", index=False)

# print("Excel created successfully!")
import pandas as pd
import json
import ast
import re

INPUT_FILE = "zillow_23062026_v1.xlsx"
OUTPUT_FILE = "zillow_23062026_v1.json"

df = pd.read_excel(INPUT_FILE, dtype=object)

json_columns = [
    "facts_and_features",
    "payment_calculator",
    "tax_history",
    "financial_listing_details",
    "climate",
    "price_history",
    "image_urls",
    "listing_agents",
    "listing_offices",
    "estimated_sales_range"
]

def clean_json_text(value):
    value = str(value).strip()

    # replace unquoted N/A with null
    value = re.sub(r'\bN/A\b', 'null', value)

    return value

def parse_json_cell(value):
    if value is None or pd.isna(value):
        return None

    if isinstance(value, str):
        value = value.strip()

        if value in ["", "N/A", '"N/A"', "null", "None"]:
            return None

        value = clean_json_text(value)

        try:
            return json.loads(value)
        except:
            try:
                return ast.literal_eval(value)
            except:
                return value

    return value

def clean_normal_value(value):
    if value is None or pd.isna(value):
        return None

    if isinstance(value, str):
        value = value.strip()
        if value in ["", "N/A", '"N/A"', "null", "None"]:
            return None

    return value

# clean normal columns
for col in df.columns:
    df[col] = df[col].apply(clean_normal_value)

# convert JSON string columns to real JSON
for col in json_columns:
    if col in df.columns:
        df[col] = df[col].apply(parse_json_cell)

data = df.to_dict(orient="records")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False, default=str)

print("Clean JSON file created successfully:", OUTPUT_FILE)