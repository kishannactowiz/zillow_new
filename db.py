import pymysql
import json


def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="zillow_new",
        charset="utf8mb4"
    )


# def create_table():
#     query = """
#     CREATE TABLE IF NOT EXISTS property_urls (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         listing_url TEXT,
#         property_url VARCHAR(500) NOT NULL UNIQUE,
#         status ENUM('pending','done','failed') DEFAULT 'pending',
#         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#         updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
#     )
#     """

#     cursor.execute(query)
#     connection.commit()
#     print("Table Created Successfully")

# def insert_property_url(listing_url, property_url):
#     query = """
#         INSERT IGNORE INTO property_urls
#         (
#             listing_url,
#             property_url
#         )
#         VALUES
#         (
#             %s,
#             %s
#         )
#         """

#     cursor.execute(
#         query,
#         (
#             listing_url,
#             property_url
#         )
#     )

#     connection.commit()

def update_status(property_url, status):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            UPDATE property_urls
            SET status = %s
            WHERE property_url = %s
            """
            cursor.execute(query, (status, property_url))

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("update_status error:", e)

    finally:
        connection.close()


def get_pending_urls(limit=60):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT *
            FROM property_urls
            WHERE status = 'pending'
            LIMIT %s
            """
            cursor.execute(query, (limit,))
            return cursor.fetchall()

    finally:
        connection.close()


def create_property_details_table():
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            CREATE TABLE IF NOT EXISTS property_details3 (
                id INT AUTO_INCREMENT PRIMARY KEY,

                listing_url TEXT,
                property_url VARCHAR(500),
                zpid BIGINT UNIQUE,

                currency VARCHAR(20),
                price DECIMAL(15,2),
                home_status VARCHAR(100),
                days_on_zillow INT,

                zillow_last_checked TEXT,
                listing_updated TEXT,
                date_posted TEXT,
                last_sold_price DECIMAL(15,2),

                address TEXT,
                city VARCHAR(100),
                state VARCHAR(100),
                zipcode VARCHAR(50),
                county VARCHAR(100),
                neighborhood TEXT,

                description LONGTEXT,

                zestimate DECIMAL(15,2),
                rent_zestimate DECIMAL(15,2),
                zestimate_low DECIMAL(15,2),
                zestimate_high DECIMAL(15,2),

                estimated_sales_range JSON,

                mls_id VARCHAR(255),
                mls_name VARCHAR(255),

                agent_name VARCHAR(255),
                agent_phone VARCHAR(255),

                broker_name VARCHAR(255),
                broker_phone VARCHAR(255),

                listing_offices JSON,
                listing_agents JSON,

                last_updated TEXT,
                last_checked TEXT,

                price_history JSON,
                tax_history JSON,
                climate JSON,
                image_urls JSON,
                facts_and_features JSON,
                payment_calculator JSON,

                api_page_save VARCHAR(100),
                calculator_page_save VARCHAR(100),
                html_page_save VARCHAR(100),

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """
            cursor.execute(query)

        connection.commit()
        print("property_details3 table created")

    finally:
        connection.close()


def to_json(value):
    if value in [None, "", [], {}]:
        return None
    return json.dumps(value, ensure_ascii=False)


def insert_property_details(item):
    connection = get_connection()

    query = """
    INSERT INTO property_details3 (
        listing_url,
        property_url,
        zpid,
        currency,
        price,
        home_status,
        days_on_zillow,
        zillow_last_checked,
        listing_updated,
        date_posted,
        last_sold_price,
        address,
        city,
        state,
        zipcode,
        county,
        neighborhood,
        description,
        zestimate,
        rent_zestimate,
        zestimate_low,
        zestimate_high,
        estimated_sales_range,
        mls_id,
        mls_name,
        agent_name,
        agent_phone,
        broker_name,
        broker_phone,
        listing_offices,
        listing_agents,
        last_updated,
        last_checked,
        price_history,
        tax_history,
        climate,
        image_urls,
        facts_and_features,
        payment_calculator,
        api_page_save,
        calculator_page_save,
        html_page_save
    )
    VALUES (
        %s,%s,%s,%s,%s,%s,
        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
        %s,%s,%s,%s,%s,%s
    )
    ON DUPLICATE KEY UPDATE
        listing_url = VALUES(listing_url),
        property_url = VALUES(property_url),
        currency = VALUES(currency),
        price = VALUES(price),
        home_status = VALUES(home_status),
        days_on_zillow = VALUES(days_on_zillow),
        zillow_last_checked = VALUES(zillow_last_checked),
        listing_updated = VALUES(listing_updated),
        date_posted = VALUES(date_posted),
        last_sold_price = VALUES(last_sold_price),
        address = VALUES(address),
        city = VALUES(city),
        state = VALUES(state),
        zipcode = VALUES(zipcode),
        county = VALUES(county),
        neighborhood = VALUES(neighborhood),
        description = VALUES(description),
        zestimate = VALUES(zestimate),
        rent_zestimate = VALUES(rent_zestimate),
        zestimate_low = VALUES(zestimate_low),
        zestimate_high = VALUES(zestimate_high),
        estimated_sales_range = VALUES(estimated_sales_range),
        mls_id = VALUES(mls_id),
        mls_name = VALUES(mls_name),
        agent_name = VALUES(agent_name),
        agent_phone = VALUES(agent_phone),
        broker_name = VALUES(broker_name),
        broker_phone = VALUES(broker_phone),
        listing_offices = VALUES(listing_offices),
        listing_agents = VALUES(listing_agents),
        last_updated = VALUES(last_updated),
        last_checked = VALUES(last_checked),
        price_history = VALUES(price_history),
        tax_history = VALUES(tax_history),
        climate = VALUES(climate),
        image_urls = VALUES(image_urls),
        facts_and_features = VALUES(facts_and_features),
        payment_calculator = VALUES(payment_calculator),
        api_page_save = VALUES(api_page_save),
        calculator_page_save = VALUES(calculator_page_save),
        html_page_save = VALUES(html_page_save)
    """

    values = (
        item.get("Property_listing_url"),
        item.get("property_url"),
        item.get("zpid"),
        item.get("currency"),
        item.get("price"),
        item.get("home_status"),
        item.get("days_on_zillow"),
        item.get("zillow_last_checked"),
        item.get("listing_updated"),
        item.get("date_posted"),
        item.get("last_sold_price"),
        item.get("address"),
        item.get("city"),
        item.get("state"),
        item.get("zipcode"),
        item.get("county"),
        item.get("neighborhood"),
        item.get("description"),
        item.get("zestimate"),
        item.get("rent_zestimate"),
        item.get("zestimate_low"),
        item.get("zestimate_high"),
        to_json(item.get("estimated_sales_range")),
        item.get("mls_id"),
        item.get("mls_name"),
        item.get("agent_name"),
        item.get("agent_phone"),
        item.get("broker_name"),
        item.get("broker_phone"),
        to_json(item.get("listing_offices")),
        to_json(item.get("listing_agents")),
        item.get("last_updated"),
        item.get("last_checked"),
        to_json(item.get("price_history")),
        to_json(item.get("tax_history")),
        to_json(item.get("climate")),
        to_json(item.get("image_urls")),
        to_json(item.get("facts_and_features")),
        to_json(item.get("payment_calculator")),
        item.get("api_page_save"),
        item.get("calculator_page_save"),
        item.get("html_page_save")
    )

    try:
        with connection.cursor() as cursor:
            print("placeholder count:", query.count("%s"))
            print("values count:", len(values))

            cursor.execute(query, values)

        connection.commit()
        print("Inserted/Updated:", item.get("zpid"))

    except Exception as e:
        connection.rollback()
        print("insert_property_details error:", e)
        raise

    finally:
        connection.close()