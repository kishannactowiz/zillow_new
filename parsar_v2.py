import os
import re
import json
import hashlib
import requests
from parsel import Selector
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib3
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
# token = "f42a5b59aec3467e97a8794c611c436b91589634343"
# proxyModeUrl = f"http://{token}:customHeaders=true@proxy.scrape.do:8080"
# proxies = {"http": proxyModeUrl, "https": proxyModeUrl}

from request_v2 import *
from db import *

HTML_SAVE_DIR = "property_html_save1"
DEBUG_SAVE_DIR = "debug_pages"
API_SAVE_DIR = "property_api_save"


CALCULATOR_SAVE_DIR = "calculator_api_save"


def save_calculator_json(data, zpid):
    os.makedirs(CALCULATOR_SAVE_DIR, exist_ok=True)

    file_hash = get_hash(zpid)
    file_path = os.path.join(CALCULATOR_SAVE_DIR, file_hash + ".json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return file_hash


def read_calculator_json(zpid):
    file_hash = get_hash(zpid)
    file_path = os.path.join(CALCULATOR_SAVE_DIR, file_hash + ".json")

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f), file_hash

    return None, file_hash


def get_calculator_api_data(zpid, property_url):
    data, file_hash = read_calculator_json(zpid)

    if data:
        # print("Read calculator from page save")
        return data, file_hash

    data = calculator_api_request(zpid, property_url)

    if not data:
        # print("Calculator API no data")
        return None, file_hash

    file_hash = save_calculator_json(data, zpid)
    # print("Calculator API saved:", file_hash)


    return data, file_hash

def get_hash(text):
    return hashlib.md5(str(text).encode()).hexdigest()


def save_html_page(html, url):
    os.makedirs(HTML_SAVE_DIR, exist_ok=True)
    file_hash = get_hash(url)
    file_path = os.path.join(HTML_SAVE_DIR, file_hash + ".html")

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    return file_hash


def read_html_page(url):
    file_hash = get_hash(url)
    file_path = os.path.join(HTML_SAVE_DIR, file_hash + ".html")

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read(), file_hash

    return None, file_hash


def property_page_request(url):

    api_url = "http://15.235.85.189:9090/fetch"

    payload = {
        "url": url,
        "geoCode": "us",
        "render": False,
        "super": True
    }

    headers = {
        "scrapedo-key": "109fc01d03f11e04b9be8062e3b5f1ed-81b9635d-540f8fa4-01fe4b21-5d72ec4ad9c6b58884f1b4f3",
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = session.post(
            api_url,
            json=payload,
            headers=headers,
            # proxies=proxies,
            # verify=False,
            timeout=90
        )

        print("Status:", response.status_code)

        if response.status_code != 200:
            print(response.text)
            return None

        return response.text

    except Exception as e:
        print("Request Error:", e)
        return None





def get_property_html_data(property_url):
    html, file_hash = read_html_page(property_url)

    if html:
        print("Read HTML from page save")
        return html, file_hash

    html = property_page_request(property_url)

    if not html:
        print("HTML not found")
        return None, file_hash

    file_hash = save_html_page(html, property_url)
    print("HTML page saved:", file_hash)

    return html, file_hash


def extract_zpid(property_url):
    match = re.search(r"/(\d+)_zpid", property_url)
    return match.group(1) if match else None


def clean_text(text):
    if not text:
        return None
    return re.sub(r"\s+", " ", str(text)).strip()


def parse_html_data(html):
    result = {}

    if not html:
        return result

    sel = Selector(text=html)

    text = " ".join(
        x.strip()
        for x in sel.xpath("//body//text()").getall()
        if x.strip()
    )

    text = clean_text(text)

    if not text:
        return result

    m = re.search(
        r"(\d+)\s+days?\s+on Zillow\s*\|\s*(\d+)\s+views\s*\|\s*(\d+)\s+saves",
        text,
        re.I
    )

    if m:
        result["days_on_zillow_html"] = int(m.group(1))
        result["page_views_html"] = int(m.group(2))
        result["saves_html"] = int(m.group(3))

    m = re.search(r"Zillow last checked:\s*(.*?)\s*Listing updated:", text, re.I)
    if m:
        result["zillow_last_checked"] = clean_text(m.group(1))

    m = re.search(r"Listing updated:\s*(.*?)\s*Listed by:", text, re.I)
    if m:
        result["listing_updated"] = clean_text(m.group(1))

    m = re.search(r"Source:\s*([^,]+),\s*MLS#:\s*([A-Z0-9]+)", text, re.I)
    if m:
        result["source"] = clean_text(m.group(1))
        result["mls_id_html"] = clean_text(m.group(2))

    m = re.search(r"Estimated monthly payment\s*(\$[\d,]+)", text, re.I)
    if m:
        result["estimated_monthly_payment"] = m.group(1)

    return result


def save_debug_json(data, name):
    os.makedirs(DEBUG_SAVE_DIR, exist_ok=True)
    file_hash = get_hash(name)
    file_path = os.path.join(DEBUG_SAVE_DIR, file_hash + ".json")

    with open(file_path, "w", encoding="utf-8") as f:
        if isinstance(data, (dict, list)):
            json.dump(data, f, indent=4, ensure_ascii=False)
        else:
            f.write(str(data))

    return file_hash


def save_api_json(data, zpid):
    os.makedirs(API_SAVE_DIR, exist_ok=True)

    file_hash = get_hash(zpid)
    file_path = os.path.join(API_SAVE_DIR, file_hash + ".json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return file_hash


def read_api_json(zpid):
    file_hash = get_hash(zpid)
    file_path = os.path.join(API_SAVE_DIR, file_hash + ".json")

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f), file_hash

    return None, file_hash


def get_property_api_data(zpid):
    data, file_hash = read_api_json(zpid)

    if data:
        print("Read API from page save")
        return data, file_hash

    data = property_api_request(zpid)

    save_debug_json(data, f"property_api_raw_{zpid}")

    if data == "blocked" or not data or not isinstance(data, dict):
        print("Property API blocked or invalid")
        return None, None

    property_data = data.get("data", {}).get("property")
    if not property_data:
        print("Property data not found in API")
        return None, None

    print("PROPERTY KEYS:", property_data.keys())

    with open("property_data_debug.json", "w", encoding="utf-8") as f:
        json.dump(property_data, f, indent=4, ensure_ascii=False)

    if not property_data:
        print("Property data not found in API")
        return None, None

    file_hash = save_api_json(data, zpid)
    return data, file_hash


def yes_no(value):
    if value is True:
        return "Yes"
    if value is False:
        return "No"
    return None


def find_key(obj, target_key):
    if isinstance(obj, dict):
        if target_key in obj:
            return obj[target_key]

        for value in obj.values():
            result = find_key(value, target_key)
            if result is not None:
                return result

    elif isinstance(obj, list):
        for value in obj:
            result = find_key(value, target_key)
            if result is not None:
                return result

    return None


def parse_calculator_data(calculator_data):
    if not calculator_data or not isinstance(calculator_data, dict):
        return {}

    save_debug_json(calculator_data, "calculator_api_debug")

    prop = calculator_data.get("data", {}).get("property", {})

    estimate = prop.get("affordabilityEstimateV2") or {}
    monthly = estimate.get("monthly") or {}
    used_inputs = estimate.get("usedInputs") or {}

    loan = used_inputs.get("loan") or {}
    credit_score = used_inputs.get("creditScore") or {}

    mortgage_cta = (
        estimate
        .get("monthlyCostCalculatorData", {})
        .get("mortgageCTA", {})
    )

    buy_ability = prop.get("buyAbilityData") or {}
    hub = buy_ability.get("hub") or {}

    return {
        "monthly_payment": {
            "total_monthly_cost": estimate.get("totalMonthlyCost"),
            "principal_and_interest": monthly.get("principalAndInterest"),
            "mortgage_insurance": monthly.get("mortgageInsurance") or monthly.get("privateMortgageInsurance"),
            "property_tax": monthly.get("propertyTax"),
            "homeowners_insurance": monthly.get("homeownersInsurance"),
            "hoa_fees": monthly.get("hoaFees"),
        },
        "property_tax_details": monthly.get("propertyTaxDetails") or {},
        "used_inputs": {
            "down_payment_amount": used_inputs.get("downPaymentAmount"),
            "down_payment_percent": used_inputs.get("downPaymentPercent"),
            "credit_score": credit_score.get("rangeType"),
            "loan_rate": loan.get("rate"),
            "rate_source": loan.get("rateSource"),
            "loan_type": loan.get("loanDetailsString"),
            "loan_term_months": loan.get("loanTermInMonths"),
            "amortization_type": loan.get("amortizationType"),
        },
        "mortgage_cta": {
            "text": mortgage_cta.get("ctaCopyText"),
            "url": mortgage_cta.get("routingURL"),
        },
        "buy_ability": {
            "title": hub.get("title"),
            "header": hub.get("header"),
            "is_eligible_property": buy_ability.get("isEligibleProperty"),
            "cta_text": (hub.get("ctaButton") or {}).get("ctaCopyText"),
        }
    }


def build_facts_and_features(property_data, reso):
    living_area = property_data.get("livingArea")
    living_unit = property_data.get("livingAreaUnitsShort") or "sqft"

    return {
        "Bedrooms & bathrooms": [{
            "Bedrooms": property_data.get("bedrooms"),
            "Bathrooms": property_data.get("bathrooms"),
            "Full bathrooms": reso.get("bathroomsFull"),
        }],
        "Rooms": [{
            "Room types": reso.get("roomTypes",None),
        }],
        "Cooling": [{
            "Cooling": reso.get("cooling",None),
        }],
        "Appliances": [{
            "Included": reso.get("appliances",None),
            "Laundry": reso.get("laundryFeatures",None),
        }],
        "Features": [{
            "Flooring": reso.get("flooring",None),
            "Has fireplace": yes_no(reso.get("hasFireplace",None)),
            "Fireplace features": reso.get("fireplaceFeatures",None),
        }],
        "Interior area": [{
            "Total structure area": living_area,
            "Total interior livable area": f"{living_area} {living_unit}" if living_area else None,
        }],
        "Video & virtual tour": [{
            "Virtual tour": reso.get("virtualTour",None),
        }],
        "Property": [{
            "Patio & porch": reso.get("patioAndPorchFeatures",None),
            "Exterior features": reso.get("exteriorFeatures",None),
            "Parcel number": reso.get("parcelNumber",None),
            "Special conditions": reso.get("specialListingConditions",None),
        }],
        "Construction": [{
            "Home type": property_data.get("homeType",None),
            "Property subtype": reso.get("propertySubType",None),
            "Year built": property_data.get("yearBuilt",None),
        }],
        "Community & HOA": [{
            "Community features": reso.get("communityFeatures",None),
            "Security": reso.get("securityFeatures",None),
            "Subdivision": reso.get("subdivisionName",None),
            "Has HOA": yes_no(reso.get("hasAssociation",None)),
            "Amenities included": reso.get("associationAmenities",None),
            "Services included": reso.get("associationFeeIncludes",None),
            "HOA fee": reso.get("hoaFee",None),
        }],
        "Location": [{
            "Region": property_data.get("city"),
        }],
        "Financial & listing details": [{
            "Price per square foot": reso.get("pricePerSquareFoot"),
            "Tax assessed value": reso.get("taxAssessedValue"),
            "Annual tax amount": reso.get("taxAnnualAmount"),
            "Date on market": property_data.get("datePostedString"),
        }],
    }


def parse_property_api(data, property_url, listing_url, zpid, page_hash, html_extra, html_page_hash, calculator_section, calculator_page_hash):
    property_data = data.get("data", {}).get("property") or {}

    if not property_data:
        return None

    reso = property_data.get("resoFacts") or {}
    attribution = property_data.get("attributionInfo") or {}
    zg = data.get("data", {}).get("zgProperty") or {}
    climate = find_key(zg, "climate") or {}

    facts_and_features = build_facts_and_features(property_data, reso)

    original_photos = property_data.get("originalPhotos") or []
    photo_urls = []

    for p in original_photos:
        try:
            jpeg_list = p.get("mixedSources", {}).get("jpeg") or []
            if jpeg_list:
                photo_urls.append(jpeg_list[-1].get("url"))
        except Exception:
            pass

    zestimate = property_data.get("zestimate")
    low_percent = property_data.get("zestimateLowPercent")
    high_percent = property_data.get("zestimateHighPercent")

    estimated_sales_range = None

    if zestimate and low_percent and high_percent:
        try:
            low = zestimate - (zestimate * float(low_percent) / 100)
            high = zestimate + (zestimate * float(high_percent) / 100)

            estimated_sales_range = {
                "low": round(low),
                "high": round(high),
                "display": f"{low/1000000:.2f}M - {high/1000000:.2f}M"
            }
        except Exception:
            estimated_sales_range = None


    description = property_data.get("description") or None
    if description:
        description = re.sub(r"\s+", " ", description).strip()


    item = {
        "Property_listing_url": listing_url,
        "property_url": property_url,
        "zpid": zpid,
        "api_page_save": page_hash,
        # "html_page_save": html_page_hash,
        "currency":property_data.get("currency",None),

        "price": property_data.get("price",None),
        "home_status": property_data.get("homeStatus",None),

        "days_on_zillow": html_extra.get("days_on_zillow_html") or property_data.get("daysOnZillow") or None,
        # "page_views": html_extra.get("page_views_html") or property_data.get("pageViewCount"),
        # "saves": html_extra.get("saves_html") or property_data.get("favoriteCount"),

        "zillow_last_checked": html_extra.get("zillow_last_checked") or attribution.get("lastChecked") or None,
        "listing_updated": html_extra.get("listing_updated") or attribution.get("lastUpdated") or None,

        "date_posted": property_data.get("datePostedString",None),
        "last_sold_price": property_data.get("lastSoldPrice", None),
        "time_on_zillow": property_data.get("timeOnZillow",None),

        "address": property_data.get("streetAddress",None),
        "city": property_data.get("city",None),
        "state": property_data.get("state",None),
        "zipcode": property_data.get("zipcode",None),
        "country": property_data.get("country",None),
        "latitude": property_data.get("latitude") or None,
        "longitude": property_data.get("longitude") or None,
        "neighborhood": (property_data.get("parentRegion",None) or {}).get("name",None),

        "description": description,

        "building_name": reso.get("buildingName",None),

        "zestimate": property_data.get("zestimate",None),
        "rent_zestimate": property_data.get("rentZestimate",None),
        "zestimate_low": property_data.get("zestimateLowPercent",None),
        "zestimate_high": property_data.get("zestimateHighPercent",None),
        "estimated_monthly_payment": html_extra.get("estimated_monthly_payment",None),

        "pets_allowed": reso.get("hasPetsAllowed",None),
        "has_pool": reso.get("hasPrivatePool",None),
        "has_view": reso.get("hasView",None),
        "zoning": reso.get("zoning",None),

        "estimated_sales_range": estimated_sales_range or None, 

        "mls_id": html_extra.get("mls_id_html") or attribution.get("mlsId",None),
        "mls_name": html_extra.get("source") or attribution.get("mlsName",None),
        "agent_name": attribution.get("agentName",None),
        "agent_phone": attribution.get("agentPhoneNumber",None),
        "agent_email": attribution.get("agentEmail",None),
        "agent_license": attribution.get("agentLicenseNumber",None),
        "broker_name": attribution.get("brokerName",None),
        "broker_phone": attribution.get("brokerPhoneNumber") or None,
        "buyer_agent": attribution.get("buyerAgentName",None),
        "buyer_broker": attribution.get("buyerBrokerageName",None),
        "co_agent": attribution.get("coAgentName",None),

        "listing_offices": attribution.get("listingOffices", None),
        "listing_agents": attribution.get("listingAgents",None),

        "last_updated": attribution.get("lastUpdated",None),
        "last_checked": attribution.get("lastChecked",None),
        "true_status": attribution.get("trueStatus",None),

        "is_new_home": (property_data.get("listing_sub_type") or {}).get("is_newHome",None),
        "is_fsbo": (property_data.get("listing_sub_type") or {}).get("is_FSBO",None),
        "is_fsba": (property_data.get("listing_sub_type") or {}).get("is_FSBA",None),
        "is_foreclosure": (property_data.get("listing_sub_type") or {}).get("is_foreclosure",None),
        "is_bank_owned": (property_data.get("listing_sub_type") or {}).get("is_bankOwned",None),
        "is_coming_soon": (property_data.get("listing_sub_type") or {}).get("is_comingSoon",None),
        "is_showcase": property_data.get("isShowcaseListing",None),
        "is_zillow_owned": property_data.get("isZillowOwned",None),

        "assigned_schools": property_data.get("assignedSchools",None),
        "price_history": property_data.get("priceHistory",None),
        "tax_history": property_data.get("taxHistory",None),
        "open_houses": property_data.get("openHouseSchedule",None),
        "nearby_homes": property_data.get("nearbyHomes",None),
        "climate": climate or None,
        "image_urls": photo_urls or None,
        "facts_and_features": facts_and_features or None,

        # important fix
        "payment_calculator": calculator_section or None,
        "calculator_page_save":calculator_page_hash,
        "html_page_save": html_page_hash,
    }

    return item

def process_row(row):
    print("ROW:", row)
    print("TYPE:", type(row))

    if not isinstance(row, dict):
        print("LEN:", len(row))

    property_url = row["property_url"] if isinstance(row, dict) else row[2]
    listing_url = row["listing_url"] if isinstance(row, dict) else row[1]

    print("Property URL:", property_url)

    try:
        zpid = extract_zpid(property_url)

        if not zpid:
            print("ZPID not found")
            update_status(property_url, "failed")
            return

        html, html_page_hash = get_property_html_data(property_url)
        html_extra = parse_html_data(html)

        calculator_data, calculator_page_hash = get_calculator_api_data(zpid, property_url)
        calculator_section = parse_calculator_data(calculator_data)

        data, page_hash = get_property_api_data(zpid)

        if not data:
            update_status(property_url, "failed")
            return

        item = parse_property_api(
            data=data,
            listing_url=listing_url,
            property_url=property_url,
            zpid=zpid,
            page_hash=page_hash,
            html_extra=html_extra,
            html_page_hash=html_page_hash,
            calculator_section=calculator_section,
            calculator_page_hash=calculator_page_hash
        )
        print(item)

        if not item:
            update_status(property_url, "failed")
            return

        insert_property_details(item)
        update_status(property_url, "done")

        print("Done:", property_url)

    except Exception as e:
        print("Error:", property_url, e)
        update_status(property_url, "failed")


def parser():
    create_property_details_table()

    rows = get_pending_urls(60)
    print("Pending URLs:", len(rows))

    MAX_THREADS = 3

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = [executor.submit(process_row, row) for row in rows]

        for future in as_completed(futures):
            future.result()

if __name__ == "__main__":
    parser()









































# import os
# import json
# import hashlib
# from parsel import Selector
# import os
# import re
# import json
# import hashlib
# import requests
# from parsel import Selector
# from db import get_pending_urls, update_status,create_property_details_table,insert_property_details
# from request import page_request


# create_property_details_table()

# HTML_SAVE_DIR = "property_html_save"
# os.makedirs(HTML_SAVE_DIR, exist_ok=True)


# def clean(value):
#     if value in ["", None, [], {}]:
#         return None
#     return value


# def get_html_file_path(property_url):
#     file_name = hashlib.md5(property_url.encode()).hexdigest() + ".html"
#     return os.path.join(HTML_SAVE_DIR, file_name)


# def save_html(property_url, html):
#     file_path = get_html_file_path(property_url)

#     with open(file_path, "w", encoding="utf-8") as f:
#         f.write(html)

#     return file_path


# def read_or_request_html(property_url):
#     file_path = get_html_file_path(property_url)

#     if os.path.exists(file_path):
#         print("Read saved page:", file_path)

#         with open(file_path, "r", encoding="utf-8") as f:
#             return f.read()

#     print("Requesting page:", property_url)

#     html = page_request(property_url)

#     if html and "px-captcha" not in html and "Access to this page has been denied" not in html:
#         save_html(property_url, html)

#     return html


# def yes_no(value):
#     if value is True:
#         return "Yes"
#     if value is False:
#         return "No"
#     return None


# def extract_next_data(html):
#     sel = Selector(text=html)

#     script_text = sel.xpath('//script[@id="__NEXT_DATA__"]/text()').get()

#     if not script_text:
#         return None

#     return json.loads(script_text)


# def extract_property_from_next_data(next_data):
#     component_props = (
#         next_data
#         .get("props", {})
#         .get("pageProps", {})
#         .get("componentProps", {})
#     )

#     gdp_cache_raw = component_props.get("gdpClientCache")

#     if not gdp_cache_raw:
#         return None

#     gdp_cache = json.loads(gdp_cache_raw)

#     for key, value in gdp_cache.items():
#         if "ForSalePriorityQuery" in key:
#             return value.get("property")

#     return None

# def build_facts_and_features(property_data, reso):
#     living_area = property_data.get("livingArea")
#     living_unit = property_data.get("livingAreaUnitsShort") or "sqft"

#     return {
#         "Bedrooms & bathrooms": [{
#             "Bedrooms": property_data.get("bedrooms"),
#             "Bathrooms": property_data.get("bathrooms"),
#             "Full bathrooms": reso.get("bathroomsFull"),
#         }],
#         "Rooms": [{
#             "Room types": reso.get("roomTypes") or [],
#         }],
#         "Cooling": [{
#             "Cooling": reso.get("cooling") or [],
#         }],
#         "Appliances": [{
#             "Included": reso.get("appliances") or [],
#             "Laundry": reso.get("laundryFeatures") or [],
#         }],
#         "Features": [{
#             "Flooring": reso.get("flooring") or [],
#             "Has fireplace": yes_no(reso.get("hasFireplace")),
#             "Fireplace features": reso.get("fireplaceFeatures") or [],
#         }],
#         "Interior area": [{
#             "Total structure area": living_area,
#             "Total interior livable area": f"{living_area} {living_unit}" if living_area else None,
#         }],
#         "Video & virtual tour": [{
#             "Virtual tour": reso.get("virtualTour"),
#         }],
#         "Property": [{
#             "Patio & porch": reso.get("patioAndPorchFeatures") or [],
#             "Exterior features": reso.get("exteriorFeatures") or [],
#             "Parcel number": reso.get("parcelNumber"),
#             "Special conditions": reso.get("specialListingConditions"),
#         }],
#         "Construction": [{
#             "Home type": property_data.get("homeType"),
#             "Property subtype": reso.get("propertySubType") or [],
#             "Year built": property_data.get("yearBuilt"),
#         }],
#         "Community & HOA": [{
#             "Community features": reso.get("communityFeatures") or [],
#             "Security": reso.get("securityFeatures") or [],
#             "Subdivision": reso.get("subdivisionName"),
#             "Has HOA": yes_no(reso.get("hasAssociation")),
#             "Amenities included": reso.get("associationAmenities") or [],
#             "Services included": reso.get("associationFeeIncludes") or [],
#             "HOA fee": reso.get("hoaFee"),
#         }],
#         "Location": [{
#             "Region": property_data.get("city"),
#         }],
#         "Financial & listing details": [{
#             "Price per square foot": reso.get("pricePerSquareFoot"),
#             "Tax assessed value": reso.get("taxAssessedValue"),
#             "Annual tax amount": reso.get("taxAnnualAmount"),
#             "Date on market": property_data.get("datePostedString"),
#         }],
#     }


# def get_nested(data, *keys):
#     for key in keys:
#         if not isinstance(data, dict):
#             return None
#         data = data.get(key)
#     return data


# def extract_clean_property(property_data, property_url, listing_url):
#     reso = property_data.get("resoFacts") or {}

#     photos = property_data.get("responsivePhotos") or []

#     image_urls = []
#     for photo in photos:
#         url = photo.get("url")
#         if url:
#             image_urls.append(url)

#     clean_data = {
#         "listing_url": listing_url,
#         "property_url": property_url,

#         "zpid": clean(property_data.get("zpid")),
#         "currency": clean(property_data.get("currency")),
#         "price": clean(property_data.get("price")),
#         "home_status": clean(property_data.get("homeStatus")),

#         "days_on_zillow": clean(property_data.get("daysOnZillow")),
#         "zillow_last_checked": clean(property_data.get("zillowLastChecked")),
#         "listing_updated": clean(property_data.get("listingUpdated")),
#         "date_posted": clean(property_data.get("datePosted")),
#         "last_sold_price": clean(property_data.get("lastSoldPrice")) or None,

#         "address": clean(property_data.get("streetAddress")),
#         "city": clean(property_data.get("city")),
#         "state": clean(property_data.get("state")),
#         "zipcode": clean(property_data.get("zipcode")),
#         "neighborhood": clean(get_nested(property_data, "parentRegion", "name")),

#         "description": clean((property_data.get("description") or "").strip()),
#         "building_name": clean(reso.get("buildingName")),

#         "zestimate": clean(property_data.get("zestimate")),
#         "rent_zestimate": clean(property_data.get("rentZestimate")),
#         "zestimate_low": clean(property_data.get("zestimateLowPercent")),
#         "zestimate_high": clean(property_data.get("zestimateHighPercent")),

#         "pets_allowed": clean(reso.get("petsAllowed")),
#         "estimated_sales_range": clean(property_data.get("estimatedSalesRange")),

#         "mls_id": clean(property_data.get("mlsid")),
#         "mls_name": clean(property_data.get("mlsName")),

#         "agent_name": clean(get_nested(property_data, "attributionInfo", "agentName")),
#         "agent_phone": clean(get_nested(property_data, "attributionInfo", "agentPhoneNumber")),
#         "broker_name": clean(get_nested(property_data, "attributionInfo", "brokerName")),
#         "broker_phone": clean(get_nested(property_data, "attributionInfo", "brokerPhoneNumber")),

#         "co_agent": clean(get_nested(property_data, "attributionInfo", "coAgentName")),

#         "listing_offices": clean(property_data.get("listing_offices")),
#         "listing_agents": clean(property_data.get("listedBy")),

#         "last_updated": clean(property_data.get("lastUpdated")),
#         "last_checked": clean(property_data.get("lastChecked")),
#         "true_status": clean(property_data.get("homeStatus")),

#         "price_history": clean(property_data.get("priceHistory")),
#         "tax_history": clean(property_data.get("taxHistory")),
#         "open_houses": clean(property_data.get("openHouses")),
#         "climate": clean(property_data.get("climate")),
#         "image_urls": image_urls if image_urls else None,

#         "facts_and_features": clean(build_facts_and_features(property_data, reso)),
#         "payment_calculator": clean(property_data.get("affordabilityEstimate")),

#         "page_save": clean(hashlib.md5(property_url.encode()).hexdigest())
#     }

#     return clean_data


# def parser(limit=1):
#     rows = get_pending_urls(limit)

#     for row in rows:
#         listing_url = row[1]
#         property_url = row[2]

#         print("Property URL:", property_url)

#         try:
#             html = read_or_request_html(property_url)

#             if not html or "px-captcha" in html or "Access to this page has been denied" in html:
#                 print("Blocked page")
#                 update_status(property_url, "failed")
#                 continue

#             next_data = extract_next_data(html)

#             if not next_data:
#                 print("__NEXT_DATA__ not found")
#                 update_status(property_url, "failed")
#                 continue

#             property_data = extract_property_from_next_data(next_data)

#             if not property_data:
#                 print("Property data not found")
#                 update_status(property_url, "failed")
#                 continue

#             clean_data = extract_clean_property(property_data, property_url,listing_url)
#             with open("full_response.json", "w", encoding="utf-8") as f:
#                 json.dump(property_data, f, indent=4, ensure_ascii=False)

#             print("Saved full_response.json")

#             print(json.dumps(clean_data, indent=4, ensure_ascii=False))

#             insert_property_details(clean_data)     

#             print("Data Inserted Successfully")

#             update_status(property_url, "done")

#         except Exception as e:
#             print("Error:", e)
#             update_status(property_url, "failed")


# if __name__ == "__main__":
#     parser()