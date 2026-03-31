import threading

counter = 0


def increment_unsafe(n):
    global counter
    for _ in range(n):
        temp = counter  # STEP 1: READ
        temp = temp + 1  # STEP 2: MODIFY  ← GIL can switch HERE
        counter = temp  # STEP 3: WRITE


N = 1_000_000_000
counter = 0

print("UNSAFE (split into 3 steps):")
t1 = threading.Thread(target=increment_unsafe, args=(N,))
t2 = threading.Thread(target=increment_unsafe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Lost:     {2 * N - counter} increments!")


counter = 0
lock = threading.Lock()


def increment_safe(n):
    global counter
    for _ in range(n):
        with lock:
            temp = counter
            temp = temp + 1
            counter = temp


print("\nSAFE (with Lock):")
t1 = threading.Thread(target=increment_safe, args=(N,))
t2 = threading.Thread(target=increment_safe, args=(N,))
t1.start()
t2.start()
t1.join()
t2.join()
print(f"  Expected: {2 * N}")
print(f"  Got:      {counter}")
print(f"  Correct:  {counter == 2 * N}")

"""
WHY did `counter += 1` not show the race but `temp = counter; temp += 1; counter = temp` does?

The GIL switches threads every ~5ms. `counter += 1` compiles to a tight bytecode 
sequence (LOAD_GLOBAL, LOAD_CONST, INPLACE_ADD, STORE_GLOBAL) that often completes
before the 5ms window expires. But when you split it into 3 separate statements,
there are MORE bytecode instructions between READ and WRITE, giving the GIL more 
chances to switch threads in the middle.

CRITICAL LESSON: 
The GIL does NOT make your code thread-safe. It just makes some operations
ACCIDENTALLY safe some of the time. NEVER rely on this. Always use locks for 
shared mutable state.

In production, the race condition WILL happen eventually because:
- Higher CPU load = more thread switching
- Different Python versions change GIL timing
- Different OS schedulers behave differently
- Adding ANY code between read and write widens the window
"""
