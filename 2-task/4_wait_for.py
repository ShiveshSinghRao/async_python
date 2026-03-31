import asyncio
import random


async def unreliable_api(name):
    delay = random.uniform(0.5, 4.0)
    print(f"[{name}] calling API... (will take {delay:.1f}s)")
    await asyncio.sleep(delay)
    print(f"[{name}] API responded!")
    return f"{name}: success"


async def fetch_with_timeout(name, timeout):
    try:
        result = await asyncio.wait_for(unreliable_api(name), timeout=timeout)
        return result
    except asyncio.TimeoutError:
        print(f"[{name}] TIMED OUT after {timeout}s!")
        return f"{name}: timeout"


async def main():
    print("--- Each call has a 2s timeout ---\n")

    tasks = [
        asyncio.create_task(fetch_with_timeout(f"api-{i}", timeout=2)) for i in range(5)
    ]

    results = await asyncio.gather(*tasks)

    print(f"\nAll results: {results}")

    succeeded = sum(1 for r in results if "success" in r)
    failed = sum(1 for r in results if "timeout" in r)
    print(f"Succeeded: {succeeded}, Timed out: {failed}")


asyncio.run(main())


# op 1
"""
 --- Each call has a 2s timeout ---

[api-0] calling API... (will take 2.9s)
[api-1] calling API... (will take 2.7s)
[api-2] calling API... (will take 3.2s)
[api-3] calling API... (will take 2.3s)
[api-4] calling API... (will take 3.3s)
[api-0] TIMED OUT after 2s!
[api-1] TIMED OUT after 2s!
[api-2] TIMED OUT after 2s!
[api-3] TIMED OUT after 2s!
[api-4] TIMED OUT after 2s!

"""
# op 2
"""
--- Each call has a 2s timeout ---

[api-0] calling API... (will take 1.4s)
[api-1] calling API... (will take 1.4s)
[api-2] calling API... (will take 1.0s)
[api-3] calling API... (will take 1.1s)
[api-4] calling API... (will take 1.5s)
[api-2] API responded!
[api-3] API responded!
[api-1] API responded!
[api-0] API responded!
[api-4] API responded!
"""


# op 3
"""
--- Each call has a 2s timeout ---

[api-0] calling API... (will take 1.2s)
[api-1] calling API... (will take 1.0s)
[api-2] calling API... (will take 1.5s)
[api-3] calling API... (will take 3.7s)
[api-4] calling API... (will take 3.2s)
[api-1] API responded!
[api-0] API responded!
[api-2] API responded!
[api-3] TIMED OUT after 2s!
[api-4] TIMED OUT after 2s!
"""
"""
What to observe:

- asyncio.wait_for wraps a coroutine with a timeout. If the coroutine doesn't
  complete within `timeout` seconds, it is CANCELLED and asyncio.TimeoutError
  is raised. This is different from asyncio.wait — wait_for enforces a hard
  deadline on a single awaitable.

- The delay is random (0.5–4.0s) but the timeout is fixed at 2s. So:
    Run 1: all delays > 2s → every call timed out (0 succeeded, 5 timed out)
    Run 2: all delays < 2s → every call succeeded (5 succeeded, 0 timed out)
    Run 3: mixed          → api-0,1,2 succeeded, api-3,4 timed out

- When wait_for times out, the underlying coroutine (unreliable_api) is
  cancelled — "[api-X] API responded!" never prints for timed-out calls.
  The coroutine doesn't keep running in the background; it's truly stopped.

- The pattern here combines wait_for with gather:
    wait_for  → enforces per-task timeout (individual deadline)
    gather    → collects all results once every task resolves or times out
  This is a common real-world pattern: "call 5 APIs concurrently, give each
  one 2 seconds max, then collect whatever we got."

- Contrast with wait (5_wait.py):
    wait_for  → timeout on a SINGLE awaitable, cancels it on timeout
    wait      → timeout on a SET of tasks, returns (done, pending) without
                cancelling anything — you decide what to do with pending tasks
"""
