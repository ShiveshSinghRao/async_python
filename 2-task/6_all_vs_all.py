import asyncio


async def slow_api(name, delay):
    print(f"  [{name}] started ({delay}s)")
    await asyncio.sleep(delay)
    print(f"  [{name}] done")
    return f"{name}-result"


# --- 1. create_task: schedule a coroutine, get a Task handle ---
async def demo_create_task():
    print("\n=== create_task ===")

    # Scheduled on the event loop, but doesn't run until we yield control
    task = asyncio.create_task(slow_api("bg", 2), name="bg")
    print(f"  Task created, type: {type(task)}, status: {task.done()}")

    # This await yields control → "bg" starts running alongside our sleep
    await asyncio.sleep(1)
    print(f"  After 1s — bg done? {task.done()}")

    result = await task  # wait for it to finish
    print(f"  Final: {result}, cancelled? {task.cancelled()}")


# --- 2. gather: run all, wait for ALL, results in input order ---
async def demo_gather():
    print("\n=== gather ===")
    results = await asyncio.gather(
        slow_api("A", 2),
        slow_api("B", 1),
        slow_api("C", 3),
    )
    print(f"  Results (input order): {results}")


# --- 3. wait_for: single task + hard timeout, cancels on timeout ---
async def demo_wait_for():
    print("\n=== wait_for ===")

    try:
        result = await asyncio.wait_for(slow_api("fast", 1), timeout=2)
        print(f"  Got: {result}")
    except asyncio.TimeoutError:
        print("  Timed out!")

    try:
        result = await asyncio.wait_for(slow_api("slow", 3), timeout=2)
        print(f"  Got: {result}")
    except asyncio.TimeoutError:
        print("  Timed out! (coroutine was cancelled, 'done' never printed)")


# --- 4. wait: fine-grained control, react as tasks complete ---
async def demo_wait():
    print("\n=== wait (FIRST_COMPLETED) ===")
    tasks = {
        asyncio.create_task(slow_api("X", 3), name="X"),
        asyncio.create_task(slow_api("Y", 1), name="Y"),
        asyncio.create_task(slow_api("Z", 2), name="Z"),
    }

    pending = tasks
    while pending:
        done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
        for t in done:
            print(f"  Finished: {t.get_name()} → {t.result()}")


async def main():
    await demo_create_task()
    await demo_gather()
    await demo_wait_for()
    await demo_wait()


asyncio.run(main())


"""
=====================================================================
  create_task vs gather vs wait_for vs wait — comparison
=====================================================================

┌──────────────┬────────────────────────────────────────────────────┐
│ create_task  │ Schedule ONE coroutine on the event loop.         │
│              │ Returns a Task (Future subclass) immediately.     │
│              │ The coroutine starts when current code yields     │
│              │ control (hits an await).                          │
├──────────────┼────────────────────────────────────────────────────┤
│ gather       │ Run MULTIPLE awaitables concurrently.             │
│              │ Returns a list of results in INPUT order.         │
│              │ Blocks until ALL complete (or one raises).        │
├──────────────┼────────────────────────────────────────────────────┤
│ wait_for     │ Run a SINGLE awaitable with a hard TIMEOUT.       │
│              │ On timeout: CANCELS the coroutine, raises         │
│              │ TimeoutError. The cancelled coro stops completely. │
├──────────────┼────────────────────────────────────────────────────┤
│ wait         │ Monitor a SET of tasks with fine-grained control. │
│              │ Returns (done, pending) sets.                     │
│              │ Configurable: FIRST_COMPLETED / FIRST_EXCEPTION   │
│              │ / ALL_COMPLETED. Does NOT cancel anything.        │
└──────────────┴────────────────────────────────────────────────────┘

When to use what:
─────────────────
• create_task  → You want to run something in the background while doing
                 other work. "Fire this off, I'll check on it later."
                 e.g., start a cache refresh while handling a request.

• gather       → You have N independent jobs and need ALL results back
                 as a clean list. "Do all of these, give me everything."
                 e.g., fetch user profile + orders + recommendations in parallel.

• wait_for     → You're calling one slow/unreliable thing and need a
                 deadline. "Try this, but give up after N seconds."
                 e.g., external API call with a 5s SLA.

• wait         → You need to react as tasks finish, process partial
                 results, or build custom completion logic.
                 "Process whichever finishes first, then the next, etc."
                 e.g., hit 10 mirrors, use first response, cancel the rest.

Limitations:
────────────
• create_task
    - Only works inside a running event loop (can't call from sync code).
    - If you forget to await the task, exceptions are silently lost
      (you'll see "Task exception was never retrieved" warning).
    - No built-in timeout or error aggregation.

• gather
    - All-or-nothing: by default, first exception cancels remaining tasks.
      Use return_exceptions=True to collect errors instead, but then you
      must manually check which results are exceptions.
    - No way to process results as they arrive — you wait for the slowest.
    - No built-in timeout (wrap with wait_for if needed).
    - Cancelling the gather cancels all child tasks — no partial results.

• wait_for
    - Only works on a SINGLE awaitable. For multiple tasks with timeouts,
      combine with gather or wait.
    - Cancellation is aggressive — no way to "timeout but let it finish
      in background." The coroutine is killed.
    - If the coroutine catches CancelledError internally, the timeout
      may not work as expected.

• wait
    - Requires Task/Future objects — won't accept bare coroutines
      (you must wrap with create_task first).
    - Returns sets, so no guaranteed ordering.
    - Does NOT cancel pending tasks on timeout — you must do it yourself:
        for t in pending: t.cancel()
    - More verbose than gather for simple use cases.
"""
