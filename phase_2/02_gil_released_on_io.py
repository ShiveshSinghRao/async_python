import threading
import time
import urllib.request

"""
PROOF: The GIL is released during I/O.
When a thread does I/O (network call, file read, sleep), it RELEASES the GIL,
allowing other threads to run Python code.
"""


def fake_io_work(name, seconds):
    """Simulate I/O — sleep releases the GIL."""
    print(f"  [{name}] starting I/O (sleeping {seconds}s)...")
    time.sleep(seconds)  # GIL is RELEASED here
    print(f"  [{name}] done!")


NUM_TASKS = 5
SLEEP_TIME = 2

# --- SEQUENTIAL ---
print("SEQUENTIAL I/O:")
start = time.perf_counter()
for i in range(NUM_TASKS):
    fake_io_work(f"task-{i}", SLEEP_TIME)
elapsed_seq = time.perf_counter() - start
print(f"  Total: {elapsed_seq:.1f}s (expected ~{NUM_TASKS * SLEEP_TIME}s)\n")

# --- THREADED ---
print("THREADED I/O:")
start = time.perf_counter()
threads = []
for i in range(NUM_TASKS):
    t = threading.Thread(target=fake_io_work, args=(f"task-{i}", SLEEP_TIME))
    threads.append(t)
    t.start()
for t in threads:
    t.join()
elapsed_threaded = time.perf_counter() - start
print(f"  Total: {elapsed_threaded:.1f}s (expected ~{SLEEP_TIME}s)\n")

print(f"Speedup: {elapsed_seq / elapsed_threaded:.1f}x")
print(f"  ^^^ PROOF: Threading DOES speed up I/O-bound work!")
print(f"  Each thread releases the GIL during sleep/IO,")
print(f"  letting other threads run.")


"""
RULE OF THUMB:
- CPU-bound → use multiprocessing (or C extensions that release GIL)
- I/O-bound → use threading OR asyncio
- I/O-bound + high concurrency (1000s of connections) → use asyncio
"""


# output
"""
SEQUENTIAL I/O:
  [task-0] starting I/O (sleeping 2s)...
  [task-0] done!
  [task-1] starting I/O (sleeping 2s)...
  [task-1] done!
  [task-2] starting I/O (sleeping 2s)...
  [task-2] done!
  [task-3] starting I/O (sleeping 2s)...
  [task-3] done!
  [task-4] starting I/O (sleeping 2s)...
  [task-4] done!
  Total: 10.0s (expected ~10s)

THREADED I/O:
  [task-0] starting I/O (sleeping 2s)...
  [task-1] starting I/O (sleeping 2s)...
  [task-2] starting I/O (sleeping 2s)...
  [task-3] starting I/O (sleeping 2s)...
  [task-4] starting I/O (sleeping 2s)...
  [task-0] done!
  [task-1] done!
  [task-3] done!
  [task-4] done!
  [task-2] done!
  Total: 2.0s (expected ~2s)

Speedup: 5.0x
  ^^^ PROOF: Threading DOES speed up I/O-bound work!
  Each thread releases the GIL during sleep/IO,
  letting other threads run.

"""
