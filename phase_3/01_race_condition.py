import threading
import time

"""
THE #1 BUG IN CONCURRENT PROGRAMMING: Race Conditions

A race condition happens when two threads read-modify-write shared data
and the OS interleaves their operations.
"""

# --- THE BUG ---
counter = 0


def increment_unsafe(n):
    global counter
    for _ in range(n):
        # This looks atomic but it's NOT. It's actually:
        #   1. READ counter from memory
        #   2. ADD 1 to the value
        #   3. WRITE the new value back to memory
        # Another thread can READ between step 1 and 3!
        counter += 1


N = 1_000_000
counter = 0

print("UNSAFE (no lock):")
t1 = threading.Thread(target=increment_unsafe, args=(N,))
t2 = threading.Thread(target=increment_unsafe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Lost:     {2 * N - counter} increments!")
print()

"""
WHAT HAPPENED:
Thread A reads counter = 100
Thread B reads counter = 100  (before A writes!)
Thread A writes counter = 101
Thread B writes counter = 101  (OVERWRITES A's work!)
Both threads did work, but one increment was LOST.
"""

# --- THE FIX: Lock (Mutex) ---
counter = 0
lock = threading.Lock()


def increment_safe(n):
    global counter
    for _ in range(n):
        with lock:  # Only ONE thread can be inside this block at a time
            counter += 1


print("SAFE (with Lock):")
t1 = threading.Thread(target=increment_safe, args=(N,))
t2 = threading.Thread(target=increment_safe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Correct:  {counter == 2 * N}")
print()

"""
TRAPS WITH LOCKS:

TRAP #1: DEADLOCK — Two threads each hold a lock the other needs.
    Thread A: acquires lock_1, waits for lock_2
    Thread B: acquires lock_2, waits for lock_1
    → Both wait forever. Program hangs silently.

TRAP #2: PERFORMANCE — Lock contention. If every operation needs a lock,
    threads spend more time WAITING for locks than doing work.
    You've essentially made it single-threaded again, but with overhead.

TRAP #3: FORGETTING to release — Always use `with lock:` (context manager),
    never manual acquire()/release(). If an exception happens between
    acquire and release, the lock is held FOREVER → deadlock.
"""
