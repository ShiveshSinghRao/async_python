import threading
import time
import sys

"""
THE GIL (Global Interpreter Lock):
- Python (CPython) has a MUTEX that allows only ONE thread to execute 
  Python bytecode at any given time.
- Even if you have 8 cores and 8 threads, only 1 thread runs Python code at a time.
- The OS still schedules threads across cores, but the GIL forces them to take turns.

WHY does the GIL exist?
- CPython's memory management (reference counting) is NOT thread-safe.
- Without GIL, two threads incrementing a refcount simultaneously = memory corruption.
- The GIL is the simplest solution. Controversial but effective.
"""


def cpu_bound_work(n):
    """Pure CPU work — counting."""
    total = 0
    for i in range(n):
        total += i * i
    return total


COUNT = 10_000_000

# --- SEQUENTIAL ---
print("=" * 60)
print("SEQUENTIAL (one after another)")
start = time.perf_counter()
cpu_bound_work(COUNT)
cpu_bound_work(COUNT)
elapsed_seq = time.perf_counter() - start
print(f"  Time: {elapsed_seq:.3f}s")
print()

# --- THREADED ---
print("THREADED (2 threads, expecting 2x speedup?)")
start = time.perf_counter()
t1 = threading.Thread(target=cpu_bound_work, args=(COUNT,))
t2 = threading.Thread(target=cpu_bound_work, args=(COUNT,))
t1.start()
t2.start()
t1.join()
t2.join()
elapsed_threaded = time.perf_counter() - start
print(f"  Time: {elapsed_threaded:.3f}s")
print()

print("=" * 60)
ratio = elapsed_threaded / elapsed_seq
print(f"Threaded / Sequential = {ratio:.2f}x")
if ratio > 0.9:
    print("  ^^^ PROOF: Threading gave NO speedup for CPU-bound work!")
    print("  The GIL forced both threads to take turns on the same core.")
    print("  You might even see it SLOWER due to thread switching overhead.")
print()


"""
TRAP #1: "I'll use threads to speed up my computation" → WRONG in Python.
         Threads DO NOT give parallelism for CPU-bound work because of the GIL.

TRAP #2: "The GIL means threads are useless" → ALSO WRONG.
         The GIL is RELEASED during I/O operations (network, disk, sleep).
         So threads ARE useful for I/O-bound work.

TRAP #3: "I'll just remove the GIL" → Python 3.13+ has experimental free-threading,
         but it's not production-ready and most C extensions assume the GIL exists.
"""
