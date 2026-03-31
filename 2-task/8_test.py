import asyncio
import time


async def fetch_data(name, seconds):
    print(f"[{name}] fetching...")
    if name == "A":
        print("A is fetching...\n")
    elif name == "B":
        print("B is fetching...\n")
    elif name == "C":
        print("C is fetching...\n")
    await asyncio.sleep(seconds)
    print(f"[{name}] got data!")
    return f"{name}_data"


async def main_concurrent():
    """create_task = CONCURRENT"""
    start = time.time()

    t1 = asyncio.create_task(fetch_data("A", 0))
    t2 = asyncio.create_task(fetch_data("B", 2))
    t3 = asyncio.create_task(fetch_data("C", 2))

    r2 = await t2

    await asyncio.sleep(2)
    print("r2 is done\n")
    r1 = await t1
    await asyncio.sleep(2)
    print("r1 is done\n")
    r3 = await t3

    print(f"Concurrent: {time.time() - start:.1f}s | results: {r1}, {r2}, {r3}")


print("\n=== CONCURRENT ===")
asyncio.run(main_concurrent())


"""

=== CONCURRENT ===
[A] fetching...
A is fetching...

[B] fetching...
B is fetching...

[C] fetching...
C is fetching...

[A] got data!
[B] got data!
[C] got data!

r2 is done

r1 is done

Concurrent: 6.0s | results: A_data, B_data, C_data
"""


"""
Question : dont get it t1 got scheduled later then t2 right then how come t1 got printed first?
Answer : create_task() schedules the coroutine immediately. 
         await just waits for the result — it does NOT control when the task runs.

"""
