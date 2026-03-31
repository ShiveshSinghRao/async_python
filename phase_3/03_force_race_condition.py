import threading
import time

counter = 0


def increment_unsafe(n):
    global counter
    thread_start = time.time()
    for _ in range(n):
        temp = counter  # STEP 1: READ
        time.sleep(0)
        temp = temp + 1  # STEP 2: MODIFY  ← GIL can switch HERE
        counter = temp  # STEP 3: WRITE
    thread_end = time.time()
    print(
        f"  Thread {threading.current_thread().name} took: {thread_end - thread_start:.4f}s"
    )


N = 1_000_000
counter = 0

overall_start = time.time()

print("UNSAFE (split into 3 steps):")
section_start = time.time()
t1 = threading.Thread(target=increment_unsafe, args=(N,))
t2 = threading.Thread(target=increment_unsafe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
section_end = time.time()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Lost:     {2 * N - counter} increments!")
print(f"  Section time: {section_end - section_start:.4f}s")


counter = 0
lock = threading.Lock()


def increment_safe(n):
    global counter
    thread_start = time.time()
    for _ in range(n):
        with lock:
            temp = counter
            temp = temp + 1
            counter = temp
    thread_end = time.time()
    print(
        f"  Thread {threading.current_thread().name} took: {thread_end - thread_start:.4f}s"
    )


print("\nSAFE (with Lock):")
section_start = time.time()
t1 = threading.Thread(target=increment_safe, args=(N,))
t2 = threading.Thread(target=increment_safe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
section_end = time.time()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Correct:  {counter == 2 * N}")
print(f"  Section time: {section_end - section_start:.4f}s")

overall_end = time.time()
print(f"\nOverall time: {overall_end - overall_start:.4f}s")


"""
UNSAFE (split into 3 steps):
  Thread Thread-1 (increment_unsafe) took: 0.9486s
  Thread Thread-2 (increment_unsafe) took: 0.9523s
  Expected: 2000000
  Got:      1000048
  Lost:     999952 increments!
  Section time: 0.9525s

SAFE (with Lock):
  Thread Thread-3 (increment_safe) took: 0.1758s
  Thread Thread-4 (increment_safe) took: 0.1816s
  Expected: 2000000
  Got:      2000000
  Correct:  True
  Section time: 0.1937s

Overall time: 1.1463s
"""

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


"""
time.sleep(0):
- Costs 0 seconds of actual sleep
- But it IS a system call (I/O)
- System calls RELEASE the GIL
- Other threads immediately get a chance to run
- This is exactly what happens when you call requests.get(), 
  cursor.execute(), or file.read() in a threaded program
"""
