import time
import threading
from concurrent.futures import ThreadPoolExecutor


# A simulated I/O bound task (like fetching from a database or API)
def fetch_data(task_id):
    print(f"[Task {task_id}] Started by {threading.current_thread().name}")

    # Simulate network delay. The GIL is released here!
    time.sleep(2)

    print(f"[Task {task_id}] Finished by {threading.current_thread().name}")
    return f"Data for {task_id}"


def main():
    start_time = time.time()

    # TRAP AVOIDED: We don't spawn 10 threads for 10 tasks.
    # We create a pool of exactly 3 "worker threads".
    # These 3 threads will stay alive and chew through our queue of tasks.
    print("--- Starting ThreadPoolExecutor ---")

    # 'max_workers=3' means only 3 tasks can run concurrently.
    with ThreadPoolExecutor(max_workers=3) as executor:
        # We have 10 tasks to do, but only 3 workers.
        # The executor handles queuing them up automatically.
        task_ids = range(1, 11)

        # .map() automatically assigns the tasks to the available workers
        # and returns the results in the order they were submitted.
        results = executor.map(fetch_data, task_ids)

        for result in results:
            print(f"Result received: {result}")

    end_time = time.time()
    print(f"\n--- All done in {end_time - start_time:.2f} seconds ---")


if __name__ == "__main__":
    main()


"""
PRODUCTION CONCEPT: The Thread Pool and Futures

1. THE TRAP (threading.Thread):
   In production, if you have 10,000 tasks (e.g., 10k users requesting data),
   creating 10,000 manual threads will crash your server (Out of Memory/OOM kill).
   Creating and destroying threads takes significant OS overhead.

2. THE FIX (ThreadPoolExecutor):
   Instead of "hiring and firing" a thread for every task, we create a "Pool"
   of full-time worker threads (e.g., max_workers=3).
   - The Executor puts all 10,000 tasks into an invisible queue.
   - The 3 workers constantly pull tasks from the queue.
   - When a worker finishes a task, it doesn't die; it grabs the next one.
   - This caps your memory usage and prevents server crashes!

3. WHAT IS A "FUTURE"? (concurrent.futures):
   A Future is an "IOU" (I Owe You) for a result that isn't ready yet.
   Think of it like a McDonald's order receipt:
   - You order a burger (submit a slow network task to the pool).
   - The pool gives you a receipt (a Future object) instantly so your main thread doesn't freeze.
   - Later, when the network request finishes, the pool updates your Future with the actual data.
   
Note on `.map()`:
The `executor.map()` method is a convenience wrapper. It handles handing out
the tasks and hides the raw Future objects from you, automatically waiting 
for all the "IOUs" to resolve before giving you back the final results in order.
"""


"""
PRODUCTION CONCEPT: ThreadPoolExecutor vs. Semaphore

Are they the same thing? 
No, but they both "throttle" concurrency. The difference is HOW they do it:

1. THE SEMAPHORE (The Bouncer) - "Access Control"
   - You manually spawn 10,000 threads. The OS allocates memory for all of them.
   - The Semaphore acts as a bouncer at the door of your sensitive code.
   - 3 threads go in, 9,997 threads sit asleep on the sidewalk taking up RAM.
   - DANGER: Spawning 10,000 threads will likely crash your server (OOM), 
     even if the Semaphore prevents them from doing work at the same time.

2. THE THREAD POOL (The Nightclub Staff) - "Resource Management"
   - You NEVER spawn 10,000 threads.
   - You put 10,000 lightweight "Tasks" into an invisible Python queue.
   - The Thread Pool creates exactly 3 worker threads.
   - Those 3 workers constantly pull tasks from the queue and execute them.
   - SAFETY: The OS only ever has to manage 3 threads. Your server memory stays flat.

RULE OF THUMB:
- Use a ThreadPoolExecutor when you control the creation of the work (e.g., scraping 10k URLs).
- Use a Semaphore when a framework (like a web server) is already creating the threads for you, 
  and you just need to protect a fragile external resource (like a legacy database) 
  from too many simultaneous connections.
"""
