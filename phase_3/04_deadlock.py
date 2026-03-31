import threading
import time
import os


lock_a = threading.Lock()  # this is object of Lock class
lock_b = threading.Lock()  # this is another object of Lock class


def transfer_a_to_b(amount):
    """
    Simulates: Transfer money from Account A to Account B.
    Needs BOTH locks (must lock both accounts to transfer safely).
    Acquires lock_a FIRST, then lock_b.
    """
    print(f"  [A→B] Acquiring lock on Account A...")
    with lock_a:
        print(f"  [A→B] Got Account A. Now acquiring Account B...")
        time.sleep(0.1)
        with lock_b:
            print(f"  [A→B] Got both! Transferring ${amount}")


def transfer_b_to_a(amount):
    """
    Simulates: Transfer money from Account B to Account A.
    Acquires lock_b FIRST, then lock_a.  ← OPPOSITE ORDER! This is the bug.
    """
    print(f"  [B→A] Acquiring lock on Account B...")
    with lock_b:
        print(f"  [B→A] Got Account B. Now acquiring Account A...")
        time.sleep(0.1)
        with lock_a:
            print(f"  [B→A] Got both! Transferring ${amount}")


print("=" * 60)
print("DEADLOCK DEMO")
print("=" * 60)
print()
print("Two threads doing bank transfers in opposite directions.")
print("Each needs BOTH account locks, but they grab them in")
print("DIFFERENT order → deadlock.\n")

t1 = threading.Thread(target=transfer_a_to_b, args=(100,))
t2 = threading.Thread(target=transfer_b_to_a, args=(50,))

t1.start()
t2.start()

t1.join(timeout=5)
t2.join(timeout=5)

if t1.is_alive() or t2.is_alive():
    print()
    print("  *** DEADLOCK! Both threads are frozen. ***")
    print()
    print("  What happened:")
    print("    t1: holds lock_a, waiting for lock_b")
    print("    t2: holds lock_b, waiting for lock_a")
    print("    Neither can proceed. Neither will EVER proceed.")
    print()
    print("  In production:")
    print("    - No error is raised")
    print("    - No log is written")
    print("    - Health checks pass (process is alive)")
    print("    - But the service handles ZERO requests")
    print("    - You get paged at 3 AM for 'high latency'")
    print("    - You restart the service and it 'fixes itself'")
    print("    - You can never reproduce it in testing")
    print()
    os._exit(0)

"""
WHAT HAPPENED STEP BY STEP:

  Time 0.00s:
    t1 starts → acquires lock_a ✓
    t2 starts → acquires lock_b ✓

  Time 0.10s: (after the sleep)
    t1 tries to acquire lock_b → BLOCKED (t2 holds it)
    t2 tries to acquire lock_a → BLOCKED (t1 holds it)

  Time ∞:
    Both threads wait forever. Program is frozen.


DEADLOCK REQUIRES ALL 4 CONDITIONS (Coffman conditions):
  1. Mutual exclusion — locks can only be held by one thread
  2. Hold and wait — thread holds one lock while waiting for another  
  3. No preemption — locks can't be forcibly taken from a thread
  4. Circular wait — t1 waits for t2, t2 waits for t1 (cycle)

  Break ANY ONE of these → no deadlock possible.
"""
