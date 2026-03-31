import asyncio
import random


async def process_job(job_id):
    delay = random.uniform(0.5, 3.0)
    print(f"[job-{job_id}] processing... ({delay:.1f}s)")
    await asyncio.sleep(delay)
    random_check = random.random()
    if random_check < 0.3:
        raise ValueError(f"job-{job_id} failed!")
    return f"job-{job_id} result"


async def main():
    tasks = {asyncio.create_task(process_job(i), name=f"job-{i}") for i in range(6)}

    # --- FIRST_COMPLETED: react as each task finishes ---
    print("=== Processing results as they arrive ===\n")
    pending = tasks
    finished_order = []

    while pending:
        done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)

        for task in done:
            try:
                result = task.result()
                print(f"  DONE: {result}")
                finished_order.append(task.get_name())
            except Exception as e:
                print(f"  FAIL: {e}")
                finished_order.append(f"{task.get_name()} (failed)")

    print(f"\nFinish order: {finished_order}")


asyncio.run(main())


"""
=== Processing results as they arrive ===

[job-0] processing... (2.3s)
[job-1] processing... (1.4s)
[job-2] processing... (1.2s)
[job-3] processing... (1.5s)
[job-4] processing... (1.8s)
[job-5] processing... (2.5s)
  DONE: job-2 result
  DONE: job-1 result
  FAIL: job-3 failed!
  DONE: job-4 result
  DONE: job-0 result
  DONE: job-5 result
"""


"""
=== Processing results as they arrive ===

[job-0] processing... (2.8s)
[job-1] processing... (1.8s)
[job-2] processing... (1.5s)
[job-3] processing... (2.7s)
[job-4] processing... (0.5s)
[job-5] processing... (0.5s)
  FAIL: job-4 failed!
  FAIL: job-5 failed!
  DONE: job-2 result
  DONE: job-1 result
  DONE: job-3 result
  DONE: job-0 result

"""
"""
What to observe:
- All 6 jobs print "processing..." immediately because create_task schedules them
  all on the event loop at once. They start running concurrently when main() yields
  control at the first `await asyncio.wait(...)`.

- asyncio.wait with FIRST_COMPLETED returns as soon as ANY task finishes.
  The while loop keeps calling wait on the remaining `pending` set, so we
  process results in completion order (shortest delay finishes first).

- Results print in order of completion, NOT creation order:
    Run 1: job-2 (1.2s) -> job-1 (1.4s) -> job-3 (1.5s) -> ...
    Run 2: job-4 (0.5s) -> job-5 (0.5s) -> job-2 (1.5s) -> ...

- ~30% of jobs randomly fail (random.random() < 0.3). task.result() re-raises
  the exception, which we catch to print FAIL instead of crashing the loop.

- asyncio.wait returns (done, pending) as SETS, so when multiple tasks finish
  between two wait() calls, they may appear in any order within the same batch.
"""

"""
gather vs wait:

┌─────────────────────┬──────────────────────────────┬──────────────────────────────┐
│                     │ asyncio.gather               │ asyncio.wait                 │
├─────────────────────┼──────────────────────────────┼──────────────────────────────┤
│ Input               │ *coroutines or futures        │ set of Task/Future objects   │
│ Returns             │ list of results (ordered)     │ (done, pending) sets         │
│ Result order        │ same order as input           │ completion order             │
│ When it returns     │ when ALL are done             │ configurable via return_when │
│                     │                               │   FIRST_COMPLETED            │
│                     │                               │   FIRST_EXCEPTION            │
│                     │                               │   ALL_COMPLETED              │
│ Error handling      │ first exception cancels all   │ exceptions stored in tasks,  │
│                     │ (unless return_exceptions=True)│ inspect via task.result()   │
│ Cancellation        │ cancelling gather cancels all │ you manage each task yourself │
│ Use case            │ "run all, give me results"    │ "react as things complete"   │
│                     │ simple fan-out/fan-in         │ streaming, timeouts, races   │
└─────────────────────┴──────────────────────────────┴──────────────────────────────┘

Rule of thumb:
- Use gather when you want all results back in a neat list and don't care about
  intermediate progress. Think: parallel API calls where you need every response.
- Use wait when you need to react to tasks as they finish, handle partial results,
  or implement patterns like "process first 3 that complete, cancel the rest."
"""


"""
asyncio.gather vs asyncio.wait_for vs asyncio.wait:

gather(*coros)
  - Runs multiple awaitables concurrently, returns results in INPUT order.
  - Waits for ALL to finish. One exception → cancels the rest (unless return_exceptions=True).
  - Use for: "run these together, give me all results as a list."

wait_for(coro, timeout=N)
  - Wraps a SINGLE awaitable with a hard timeout.
  - On timeout: CANCELS the coroutine, raises TimeoutError.
  - Use for: "run this one thing, but give up after N seconds."

wait(tasks, return_when=...)
  - Takes a SET of tasks, returns (done, pending) sets.
  - return_when: FIRST_COMPLETED | FIRST_EXCEPTION | ALL_COMPLETED
  - On timeout: does NOT cancel anything — pending tasks keep running.
  - Use for: "react as tasks finish, handle partial results, build custom logic."

TL;DR:
  gather     → simple fan-out, all results, ordered list
  wait_for   → single task + hard deadline, auto-cancel
  wait       → fine-grained control, streaming results, manual cancellation
"""
