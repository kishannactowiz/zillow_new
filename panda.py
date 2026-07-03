import pandas as pd
import json

df = pd.read_excel("zillow_22062026_v1.xlsx")
import pandas as pd
import json
import ast


import pandas as pd

df = pd.read_excel("output1.xlsx")

df["timestamp"] = pd.to_datetime(
    df["timestemp"],
    format="%d-%m-%Y %H:%M:%S",
    errors="coerce"
).dt.strftime("%Y-%d-%mT%H:%M:%SZ")

df.to_excel("output2.xlsx", index=False)









# SOURCE_COL = "facts_and_features"   # change this to your real column name




# def process_facts(value):
#     try:
#         if pd.isna(value):
#             return pd.Series([None, value])

#         data = json.loads(str(value).replace("N/A", '"N/A"'))

#         # Extract
#         financial = data.get("Financial & listing details")

#         # Remove from original JSON
#         data.pop("Financial & listing details", None)

#         return pd.Series([
#             json.dumps(financial, ensure_ascii=False),
#             json.dumps(data, ensure_ascii=False)
#         ])

#     except Exception:
#         return pd.Series([None, value])

# df[["financial_listing_details", SOURCE_COL]] = df[SOURCE_COL].apply(process_facts)

# df.to_excel("output1.xlsx", index=False)