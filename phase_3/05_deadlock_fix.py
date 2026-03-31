import threading
import time


lock_a = threading.Lock()
lock_b = threading.Lock()


def transfer_a_to_b_FIXED(amount):
    """Always acquire lock_a first, then lock_b."""
    print(f"  [A→B] Acquiring lock_a...")
    with lock_a:
        print(f"  [A→B] Got lock_a. Acquiring lock_b...")
        time.sleep(0.1)
        with lock_b:
            print(f"  [A→B] Got both! Transferring ${amount}")


def transfer_b_to_a_FIXED(amount):
    """
    Also acquires lock_a first, then lock_b.
    SAME order as above! This is the fix.
    Even though we're transferring B→A, we still lock A first.
    """
    print(f"  [B→A] Acquiring lock_a...")
    with lock_a:
        print(f"  [B→A] Got lock_a. Acquiring lock_b...")
        time.sleep(0.1)
        with lock_b:
            print(f"  [B→A] Got both! Transferring ${amount}")


print("=" * 60)
print("FIX 1: CONSISTENT LOCK ORDERING")
print("=" * 60)
print()
print("Both threads acquire locks in the SAME order: lock_a → lock_b")
print("No circular wait → no deadlock.\n")

t1 = threading.Thread(target=transfer_a_to_b_FIXED, args=(100,))
t2 = threading.Thread(target=transfer_b_to_a_FIXED, args=(50,))
t1.start()
t2.start()
t1.join()
t2.join()
print("\nBoth transfers completed! No deadlock.\n")


print("=" * 60)
print("FIX 2: TIMEOUT-BASED LOCKING")
print("=" * 60)
print()

lock_x = threading.Lock()
lock_y = threading.Lock()


def transfer_with_timeout(name, first_lock, second_lock, amount):
    """
    Try to acquire both locks. If we can't get the second lock
    within 1 second, GIVE UP and release the first lock.
    Then retry. This breaks the "hold and wait" condition.
    """
    for attempt in range(3):
        print(f"  [{name}] Attempt {attempt + 1}: acquiring first lock...")
        first_lock.acquire()
        print(f"  [{name}] Got first lock. Trying second lock (1s timeout)...")

        got_it = second_lock.acquire(timeout=1)

        if got_it:
            print(f"  [{name}] Got both locks! Transferring ${amount}")
            second_lock.release()
            first_lock.release()
            return True
        else:
            print(f"  [{name}] Timeout! Releasing first lock and retrying...")
            first_lock.release()
            time.sleep(0.1)

    print(f"  [{name}] Failed after 3 attempts.")
    return False


t1 = threading.Thread(target=transfer_with_timeout, args=("A→B", lock_x, lock_y, 100))
t2 = threading.Thread(target=transfer_with_timeout, args=("B→A", lock_y, lock_x, 50))

print("Opposite lock order BUT with timeout (won't deadlock):\n")
t1.start()
t2.start()
t1.join()
t2.join()
print("\nBoth threads finished (no hang).\n")

"""
SUMMARY OF DEADLOCK PREVENTION:

FIX 1: CONSISTENT ORDERING (best, simplest)
  Always acquire locks in the same global order.
  If you have lock_a, lock_b, lock_c → always acquire alphabetically.
  Even if it feels "unnatural" for the operation you're doing.

FIX 2: TIMEOUT (fallback)
  Use lock.acquire(timeout=N). If you can't get the lock, 
  release everything and retry. Breaks "hold and wait" condition.
  Downside: adds complexity, possible starvation (one thread always loses).

FIX 3: USE HIGHER-LEVEL PRIMITIVES (production recommendation)
  Instead of raw locks, use:
  - queue.Queue() — thread-safe, no locks needed
  - threading.Event() — signaling between threads
  - concurrent.futures — handles all the locking internally
  
  Rule: If you're writing `lock.acquire()` in application code,
  you're probably doing it wrong. Use a Queue instead.

IN THE REAL WORLD:
  - Databases solve this with row-level locking + deadlock detection
  - Go solves this with channels (like queues) instead of shared memory
  - Rust solves this at compile time (borrow checker prevents data races)
  - Python production code uses Queue or concurrent.futures, not raw locks
"""
