import asyncio
import time


async def fetch_url(url, sem):
    async with sem:  # this is the semaphore lock
        print(f"  [{url}] downloading... (active: {sem._value} slots left)")
        await asyncio.sleep(1)
        print(f"  [{url}] done")
        return f"{url}: OK"


async def main_no_limit():
    """All 10 requests fire at once."""
    print("=== NO LIMIT (all 10 at once) ===")
    start = time.time()

    tasks = [
        asyncio.create_task(fetch_url(f"url-{i}", asyncio.Semaphore(100)))
        for i in range(10)
    ]
    results = await asyncio.gather(*tasks)

    print(f"Time: {time.time() - start:.1f}s  |  {len(results)} results\n")


async def main_limited():
    """Only 3 requests at a time."""
    print("=== LIMITED TO 3 CONCURRENT ===")
    start = time.time()

    sem = asyncio.Semaphore(3)
    tasks = [asyncio.create_task(fetch_url(f"url-{i}", sem)) for i in range(10)]
    results = await asyncio.gather(*tasks)

    print(f"Time: {time.time() - start:.1f}s  |  {len(results)} results\n")


asyncio.run(main_no_limit())
asyncio.run(main_limited())
