from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time
import random


def fetch_user_data(user_id):
    """
    Simulates calling an external API to get user data.
    This is I/O-bound — perfect for threads.
    """
    delay = random.uniform(0.3, 1.5)
    time.sleep(delay)

    if random.random() < 0.15:
        raise ConnectionError(f"API timeout for user {user_id}")

    return {
        "user_id": user_id,
        "name": f"User_{user_id}",
        "fetch_time": f"{delay:.2f}s",
        "thread": threading.current_thread().name,
    }


user_ids = list(range(1, 21))


print("=" * 60)
print("PART 1: executor.submit() + as_completed()")
print("  Submit all tasks, process results as they finish.")
print("=" * 60)
print()

start = time.perf_counter()

with ThreadPoolExecutor(max_workers=5) as executor:
    future_to_id = {}
    for uid in user_ids:
        future = executor.submit(fetch_user_data, uid)
        future_to_id[future] = uid

    ok = 0
    errors = 0

    for future in as_completed(future_to_id):
        uid = future_to_id[future]
        try:
            result = future.result()
            print(
                f"  OK:   user {result['user_id']:>2} | {result['fetch_time']} | {result['thread']}"
            )
            ok += 1
        except ConnectionError as e:
            print(f"  FAIL: user {uid:>2} | {e}")
            errors += 1

elapsed = time.perf_counter() - start
print(f"\n  Done: {elapsed:.2f}s | OK: {ok} | Errors: {errors}")
print(f"  Sequential would take: ~{len(user_ids) * 0.9:.0f}s")
print(f"  Notice: only 5 thread names repeat (pool reuses them)")


print()
print("=" * 60)
print("PART 2: executor.map() — simpler but less control")
print("  Results come back in SUBMISSION order (not completion order).")
print("=" * 60)
print()


def fetch_user_data_safe(user_id):
    """Same as above but no random failures (for cleaner demo)."""
    delay = random.uniform(0.3, 1.0)
    time.sleep(delay)
    return {"user_id": user_id, "fetch_time": f"{delay:.2f}s"}


start = time.perf_counter()

with ThreadPoolExecutor(max_workers=5) as executor:
    results = executor.map(fetch_user_data_safe, user_ids)

    for result in results:
        print(f"  user {result['user_id']:>2} | {result['fetch_time']}")

elapsed = time.perf_counter() - start
print(f"\n  Done: {elapsed:.2f}s")
print(f"  Results came in order 1,2,3...20 (submission order)")
print(f"  Even though some finished earlier!")


print()
print("=" * 60)
print("PART 3: What happens WITHOUT with statement?")
print("=" * 60)
print()

executor = ThreadPoolExecutor(max_workers=3)
futures = [executor.submit(time.sleep, 0.5) for _ in range(5)]

print(f"  Submitted 5 tasks. Forgetting to call shutdown()...")
print(f"  Threads are still alive: {threading.active_count()} active threads")
print(f"  These threads LEAK. They stay alive until the process exits.")
print(f"  In a long-running server, this means unbounded thread growth.")

executor.shutdown(wait=True)
print(f"  After shutdown(): {threading.active_count()} active threads")
print(f"  Always use `with` statement — it calls shutdown() for you.")


"""
WITHOUT A POOL (what you've been doing):
  
  for each task:
      t = threading.Thread(target=work)    ← create a brand new thread
      t.start()                             ← OS allocates stack (~8MB)
      ...
      t.join()                              ← thread is destroyed
  
  Problems:
  1. Creating a thread costs ~100µs (you measured this in Phase 1)
  2. Each thread uses ~8MB of stack memory
  3. 1000 tasks = 1000 threads = 8GB RAM = your machine dies
  4. No easy way to get RETURN VALUES from thread functions
  5. If a thread raises an exception, you never see it
  6. No limit on concurrency — you might DDOS your own database


WITH A POOL:
  
  pool = ThreadPoolExecutor(max_workers=5)   ← create 5 threads ONCE
  
  for each task:
      future = pool.submit(work)              ← reuse an existing thread
      result = future.result()                ← get the return value!
  
  Benefits:
  1. 5 threads handle 1000 tasks (reuse!)
  2. Only 5 × 8MB = 40MB (not 8GB)
  3. Built-in return values via Future objects
  4. Built-in exception handling
  5. Automatic concurrency limit (max_workers)
"""


"""
submit() vs map():

  ┌──────────────────────────────────────────────────────────────┐
  │  submit()                    │  map()                        │
  ├──────────────────────────────┼───────────────────────────────┤
  │  Returns Future objects      │  Returns iterator of results  │
  │  Process in completion order │  Results in submission order   │
  │  Individual error handling   │  First exception stops all    │
  │  Can mix different functions │  Same function, different args│
  │  More control                │  Simpler API                  │
  │  Use for: production code    │  Use for: batch processing    │
  └──────────────────────────────┴───────────────────────────────┘

max_workers — how to choose:
  - I/O-bound: 10-50+ (threads sleep most of the time)
  - Network calls: start with 10, increase if server handles it
  - Database queries: match your connection pool size
  - File I/O: 4-8 (limited by disk, not CPU)
  - Default in Python: min(32, os.cpu_count() + 4)

  TRAP: Setting max_workers=1000 for database calls will open 1000
        database connections → your database crashes. Match your pool
        size to what the DOWNSTREAM system can handle.

Future object:
  future = executor.submit(func, arg1, arg2)
  
  future.result()          → blocks until done, returns value or raises exception
  future.result(timeout=5) → raises TimeoutError if not done in 5s
  future.done()            → True if finished (doesn't block)
  future.cancelled()       → True if cancelled before running
  future.exception()       → returns exception if any (doesn't raise)
  future.cancel()          → tries to cancel (only works if not yet started)

WHY THIS MATTERS:
  This is the SAME API as ProcessPoolExecutor. 
  To switch from threads to processes, you literally change ONE word:
    ThreadPoolExecutor → ProcessPoolExecutor
  That's the power of concurrent.futures — same interface, different backend.
"""
