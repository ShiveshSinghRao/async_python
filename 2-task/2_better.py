import asyncio
import time


async def fetch_data(name, seconds):
    print(f"[{name}] fetching...")
    await asyncio.sleep(seconds)
    print(f"[{name}] got data!")
    return f"{name}_data"


async def main_sequential():
    """Awaiting coroutines directly = SEQUENTIAL"""
    start = time.time()

    r1 = await fetch_data("A", 2)
    r2 = await fetch_data("B", 2)
    r3 = await fetch_data("C", 2)

    print(f"Sequential: {time.time() - start:.1f}s | results: {r1}, {r2}, {r3}")


async def main_concurrent():
    """create_task = CONCURRENT"""
    start = time.time()

    t1 = asyncio.create_task(fetch_data("A", 2))
    t2 = asyncio.create_task(fetch_data("B", 2))
    t3 = asyncio.create_task(fetch_data("C", 2))

    r1 = await t1
    r2 = await t2
    r3 = await t3

    print(f"Concurrent: {time.time() - start:.1f}s | results: {r1}, {r2}, {r3}")


print("=== SEQUENTIAL ===")
asyncio.run(main_sequential())

print("\n=== CONCURRENT ===")
asyncio.run(main_concurrent())
