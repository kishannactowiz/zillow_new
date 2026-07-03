import json

input_file = "input.json"
output_file = "decoded_zillow.json"

with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

# get encoded gdpClientCache
cache_str = data["props"]["pageProps"]["componentProps"]["gdpClientCache"]

# decode first level string JSON
cache_json = json.loads(cache_str)

# decode any nested JSON strings also
def decode_nested(obj):
    if isinstance(obj, dict):
        return {k: decode_nested(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [decode_nested(i) for i in obj]
    elif isinstance(obj, str):
        try:
            return decode_nested(json.loads(obj))
        except Exception:
            return obj
    return obj

decoded_cache = decode_nested(cache_json)

# save only decoded gdpClientCache
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(decoded_cache, f, indent=4, ensure_ascii=False)

print("Saved:", output_file)