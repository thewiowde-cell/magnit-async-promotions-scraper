import re
import random
import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from datetime import datetime
from aiocsv import AsyncWriter


async def get_moscow_parameters(session):
    url = "https://magnit.ru/webgate/v1/stores-facade/search"

    headers = {
        'accept': 'application/json',
        'accept-language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'baggage': 'sentry-environment=production,sentry-public_key=7992e659d14bf5d8da08d2e6a0706d0a,sentry-trace_id=db07ccac9f8e459bba0e58aa3ecc12dc,sentry-sampled=false,sentry-sample_rand=0.296047020626068,sentry-sample_rate=0.05',
        'cache-control': 'no-cache',
        'content-type': 'application/json',
        'origin': 'https://magnit.ru',
        'pragma': 'no-cache',
        'priority': 'u=1, i',
        'referer': 'https://magnit.ru/',
        'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sentry-trace': 'db07ccac9f8e459bba0e58aa3ecc12dc-ac21bf8d2b4bf73c-0',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        'x-app-version': '2026.6.4-16.54',
        'x-client-name': 'magnit',
        'x-device-id': '6578f98e-68b4-4a29-9081-06e1fbd67020',
        'x-device-platform': 'Web',
        'x-device-tag': 'disabled',
        'x-new-magnit': 'true',
        'x-platform-version': 'Windows Chrome 148',
    }

    json_data = {
        'filters': {
            'query': 'Москва',
            'deliveryTypeList': [
                'DELIVERY_TYPE_PICKUP',
            ],
            'storeTypeListV2': [
                'MM', 'GM', 'DARKSTORE', 'MO', 'ME', 'MT', 'MC', 'ZARYAD',
            ],
        },
    }

    city = json_data['filters']['query']

    return await get_city_ID(session=session, url=url, headers=headers, json_data=json_data, city=city)


async def get_spb_parameters(session):
    url = "https://magnit.ru/webgate/v1/stores-facade/search"

    headers = {
        'accept': 'application/json',
        'accept-language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'baggage': 'sentry-environment=production,sentry-public_key=7992e659d14bf5d8da08d2e6a0706d0a,sentry-trace_id=c7fc1794600242e8bd05c8d58164e6d2,sentry-sampled=false,sentry-sample_rand=0.6350535820572281,sentry-sample_rate=0.05',
        'cache-control': 'no-cache',
        'content-type': 'application/json',
        'origin': 'https://magnit.ru',
        'pragma': 'no-cache',
        'priority': 'u=1, i',
        'referer': 'https://magnit.ru/',
        'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sentry-trace': 'c7fc1794600242e8bd05c8d58164e6d2-aa3ce7a1a124e28b-0',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        'x-app-version': '2026.6.4-16.54',
        'x-client-name': 'magnit',
        'x-device-id': '6578f98e-68b4-4a29-9081-06e1fbd67020',
        'x-device-platform': 'Web',
        'x-device-tag': 'disabled',
        'x-new-magnit': 'true',
        'x-platform-version': 'Windows Chrome 148',
    }

    json_data = {
        'filters': {
            'query': 'Санкт-Петербург,',
            'storeTypeListV2': [
                'MM',
                'GM',
                'MO',
                'ME',
                'MC',
                'MM_MINI',
                'ZARYAD',
            ],
        },
    }

    city = json_data['filters']['query'].rstrip(',')

    return await get_city_ID(session=session, url=url, headers=headers,
                             json_data=json_data, city=city)


async def get_city_ID(session, url, headers, json_data, city):
    async with session.post(url=url, headers=headers, json=json_data) as response:
        if response.status != 200:
            print(f"Ошибка запроса! Статус-код: {response.status}")
            return None

        data = await response.json()

    try:
        raw_items = data.get('items', {}).get('items', [])
        store_codes = [item['externalId']['storeCode']
                       for item in raw_items if 'externalId' in item]
    except (TypeError, KeyError):
        store_codes = []

    return await get_city_data(session, headers, store_codes, city)


async def get_city_data(session, headers, store_codes, city):
    api_url = "https://magnit.ru/webgate/v1/promotions"

    current_date = datetime.now().strftime("%d_%m_%Y_%H_%M")

    folder = Path(__file__).resolve().parent.parent

    (folder / 'data').mkdir(parents=True, exist_ok=True)

    csv_path = folder / 'data' / f'{city}_{current_date}.csv'

    async with aiofiles.open(csv_path, 'w', encoding='utf-8-sig', newline='') as file:
        writer = AsyncWriter(file, delimiter=';')

        await writer.writerow(
            (
                "product",
                "old price",
                "discount price",
                "discount percentage",
                "discount date",
            )
        )

    for store_code in store_codes[:2]:
        limit = 33
        offset = 0

        while True:
            params = {
                'categoryId': '',
                'offset': offset,
                'limit': limit,
                'storeCode': store_code,
                'adult': 'true',
            }

            await asyncio.sleep(random.uniform(2, 5))
            async with session.get(
                    url=api_url, headers=headers, params=params) as response:

                if response.status != 200:
                    print(
                        f"Ошибка запроса! Статус-код: {response.status}")
                    break

                data = await response.json()

            products = data.get('data', [])

            if not products:
                break

            async with aiofiles.open(csv_path, 'a', encoding='utf-8-sig', newline='') as file:
                writer = AsyncWriter(file, delimiter=';')

                for product in products:
                    product_discount = product.get('discountPercentage')

                    if product_discount is None:
                        continue

                    discount_price_block = product.get('price')

                    if discount_price_block is None:
                        continue

                    discount_price = f"{int(discount_price_block) / 100:.2f}"

                    old_price_block = product.get('oldPrice')

                    if old_price_block is None:
                        old_price = "no old price"
                    else:
                        old_price = f"{int(old_price_block) / 100:.2f}"

                    product_name = product.get('name', 'no name')
                    description_block = product.get(
                        'description')

                    if description_block is None:
                        discount_date = 'no date'
                    else:
                        date_pattern = re.compile(
                            r'\b[сc]\s+\d{1,2}(?:\s+[а-яё]+)?\s+по\s+\d{1,2}(?:\s+[а-яё]+)?\b',
                            re.IGNORECASE
                        )

                        match = date_pattern.search(description_block)

                        if match:
                            discount_date = match.group(0)
                        else:
                            discount_date = 'no date'

                    await writer.writerow(
                        (
                            product_name,
                            old_price,
                            discount_price,
                            product_discount,
                            discount_date,
                        )
                    )

            print(
                f"Data batch successfully written (Store: {store_code}, offset: {offset})", flush=True)

            if len(products) < limit:
                break

            offset += limit
            await asyncio.sleep(random.uniform(0.8, 2.0))

    print(f"The file {csv_path} was written successfully!", flush=True)
    return csv_path


async def main():
    async with aiohttp.ClientSession() as session:
        await get_moscow_parameters(session=session)
        await get_spb_parameters(session=session)


if __name__ == '__main__':
    asyncio.run(main())
