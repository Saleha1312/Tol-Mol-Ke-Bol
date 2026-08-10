import asyncio
import httpx
import main

async def t():
    async with httpx.AsyncClient() as c:
        p = await main.fetch_store_price(c, 'https://www.flipkart.com/search?q=iphone%2015')
        print('Price:', p)

asyncio.run(t())
