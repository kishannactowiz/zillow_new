import os
import json
import hashlib
from parsel import Selector
from request_v2 import page_request

from db import *

create_table()


PAGE_SAVE_DIR = "page_save"


def make_page_url(base_url, page):
    base_url = base_url.rstrip("/")

    if page == 1:
        return base_url + "/"

    return f"{base_url}/{page}_p/"


def get_hash(url):
    return hashlib.md5(url.encode()).hexdigest()


def save_page(html, url):
    os.makedirs(PAGE_SAVE_DIR, exist_ok=True)

    file_name = get_hash(url) + ".html"
    file_path = os.path.join(PAGE_SAVE_DIR, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    return file_path


def read_page(url):
    file_name = get_hash(url) + ".html"
    file_path = os.path.join(PAGE_SAVE_DIR, file_name)

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    return None


def get_page_html(url):
    html = read_page(url)

    if html:
        print("Read from page save")
        return html

    html = page_request(url)

    if html:
        save_page(html, url)
        print("Page saved")

    return html


def extract_urls_from_ld_json(html):
    sel = Selector(text=html)
    scripts = sel.xpath('//script[@type="application/ld+json"]/text()').getall()

    urls = []

    for script in scripts:
        try:
            data = json.loads(script)
        except:
            continue

        if data.get("@type") == "ItemList":
            items = data.get("itemListElement", [])

            for item in items:
                property_url = item.get("item", {}).get("url")
                if property_url:
                    urls.append(property_url)

    return list(set(urls))


def extract_next_data(html):
    sel = Selector(text=html)

    script_text = sel.xpath('//script[@id="__NEXT_DATA__"]/text()').get()

    if not script_text:
        print("__NEXT_DATA__ not found")
        return None

    return json.loads(script_text)


def find_list_results(obj):
    if isinstance(obj, dict):
        if "listResults" in obj:
            return obj["listResults"]

        for value in obj.values():
            result = find_list_results(value)
            if result is not None:
                return result

    elif isinstance(obj, list):
        for value in obj:
            result = find_list_results(value)
            if result is not None:
                return result

    return None


def parser():
    base_url = "https://www.zillow.com/houston-tx-77001"

    all_urls = []

    for page in range(1, 3):
        url = make_page_url(base_url, page)
        print("Listing Page:", url)

        html = get_page_html(url)

        if not html:
            break

        property_urls = extract_urls_from_ld_json(html)

        print("Page:", page, "Property URLs:", len(property_urls))

        if not property_urls:
            break

        for property_url in property_urls:
            if property_url not in all_urls:
                insert_property_url(
                    listing_url=url,
                    property_url=property_url
                )

        if len(all_urls) >= 100:
            break

    # all_urls = all_urls[:100]

    # with open("zillow_property_urls.json", "w", encoding="utf-8") as f:
    #     json.dump(all_urls, f, indent=4, ensure_ascii=False)

    print("Total Property URLs Saved:", len(all_urls))


if __name__ == "__main__":
    parser()