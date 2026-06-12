import aiohttp
import asyncio
import mysql.connector
from bs4 import BeautifulSoup

BASE_URL = "https://www.target.com/store-locator/store-directory/{}"

states = [
    "alabama",
    "alaska",
    "arizona",
    "arkansas",
    "california",
    "new-york",
]

def get_db_connection():
    return mysql.connector.connect(
        host="sql12.freesqldatabase.com",
        user="sql12830195",
        password="y9lCbmzAP1",   
        database="sql12830195"
    )

def insert_city(conn, state, city_name):
    cur = conn.cursor()

    cur.execute(
        """
        INSERT IGNORE INTO target_cities (state, city_name)
        VALUES (%s, %s)
        """,
        (state, city_name)
    )

    conn.commit()

async def fetch_state(session, state):
    url = BASE_URL.format(state)

    async with session.get(url) as response:
        html = await response.text()
        status = response.status

    soup = BeautifulSoup(html, "html.parser")
    cities = soup.select("a.view_cityNameLink__O_Xez")

    city_names = [city.get_text(strip=True) for city in cities]

    return {
        "state": state,
        "status": status,
        "count": len(city_names),
        "cities": city_names,
    }

async def main():
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    async with aiohttp.ClientSession(headers=headers) as session:
        tasks = [fetch_state(session, state) for state in states]
        results = await asyncio.gather(*tasks)

    conn = get_db_connection()

    total_inserted = 0

    for result in results:
        print("\nState:", result["state"])
        print("Status:", result["status"])
        print("Cities found:", result["count"])

        for city in result["cities"]:
            insert_city(conn, result["state"], city)
            total_inserted += 1
            print("Saved:", city)

    conn.close()

    print("\nDone.")
    print("Total processed:", total_inserted)

asyncio.run(main())