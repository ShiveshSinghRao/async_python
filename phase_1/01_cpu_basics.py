import os
import threading
import time


def show_system_info():
    """See what your machine actually has."""
    print(f"Process ID (PID):       {os.getpid()}")
    print(f"Parent Process ID:      {os.getppid()}")
    print(f"CPU cores available:    {os.cpu_count()}")
    print(f"Current thread:         {threading.current_thread().name}")
    print(f"Active thread count:    {threading.active_count()}")
    print()

    """
    KEY INSIGHT:
    - os.getpid() → Your program IS a process. The OS gave it a PID.
    - os.cpu_count() → This is how many instruction streams can run TRULY in parallel.
    - threading.current_thread() → Even a "single-threaded" program has 1 thread: MainThread.
    
    TRAP: os.cpu_count() on Apple Silicon returns ALL cores (performance + efficiency).
          On a cloud server, this might be vCPUs (hyperthreads), not physical cores.
          NEVER assume cpu_count() = true parallel capacity.
    """


show_system_info()

# Prove that a process has memory isolation
print("--- Memory Address Space ---")
x = 42
print(f"Variable x lives at memory address: {id(x):#x}")
print(f"This address is in YOUR process's virtual memory space.")
print(f"Another process CANNOT access this address.")
print()

# Prove context switching overhead
print("--- Context Switch Cost ---")


def measure_thread_creation():
    """Creating threads isn't free."""
    times = []
    for _ in range(1000):
        start = time.perf_counter_ns()
        t = threading.Thread(target=lambda: None)
        t.start()
        t.join()
        times.append(time.perf_counter_ns() - start)

    avg_us = sum(times) / len(times) / 1000  # nanoseconds → microseconds
    print(f"Average thread create+start+join: {avg_us:.1f} µs")
    print(f"That's {avg_us / 1000:.3f} ms per thread lifecycle")
    print()
    """
    TRAP: If you're creating 10,000 threads for tiny tasks,
    the overhead of thread creation ALONE might be more expensive 
    than the work itself. This is WHY thread pools exist.
    """


measure_thread_creation()
