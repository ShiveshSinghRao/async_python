import asyncio
import random


async def producer(queue, num_items):
    """Puts work onto the conveyor belt."""
    for i in range(num_items):
        await asyncio.sleep(random.uniform(0.1, 0.5))
        item = f"item-{i}"
        await queue.put(item)
        print(f"[producer] put {item} (queue size: {queue.qsize()})\n")

    print("[producer] all items produced, done.\n")


async def consumer(name, queue):
    """Picks work off the conveyor belt and processes it."""
    while True:
        item = await queue.get()
        process_time = random.uniform(0.3, 1.0)
        print(f"[{name}] got {item}, processing ({process_time:.1f}s)...\n")
        await asyncio.sleep(process_time)
        print(f"[{name}] finished {item}")
        queue.task_done()


async def main():
    queue = asyncio.Queue(maxsize=3)

    producer_task = asyncio.create_task(producer(queue=queue, num_items=8))

    consumer_tasks = [
        asyncio.create_task(consumer(name=f"worker-{i}", queue=queue)) for i in range(2)
    ]

    # Wait for the producer to finish putting all items
    await producer_task

    # Wait for ALL items in the queue to be processed
    await queue.join()

    # Now cancel the workers (they're in while True loops)
    for t in consumer_tasks:
        t.cancel()

    print("\nAll work done!")


asyncio.run(main())


"""
What to observe:

- `queue.put(item)`  
  Adds an item to the queue. If the queue is full (`maxsize=3`),
 this call blocks (awaits) until a consumer takes something out.
 This mechanism provides backpressure: the producer can't overwhelm the consumers.

- `queue.get()`  
  Retrieves an item from the queue.
  If the queue is empty, this call blocks until a producer adds something.
  This is why consumers can sit in a `while True` loop—they simply wait when
  there's no work.

- `queue.task_done()`  
  Informs the queue that "I finished processing this item."
  This call pairs with `queue.join()` to signal task completion.

- `queue.join()`  
  Blocks until every item that was put into the queue has had a matching `task_done()`
call. This ensures ALL work is truly finished, not just produced.

Other things to notice:

- **Queue size dynamics:**  
  With `maxsize=3` and 2 slow consumers, the producer will sometimes have to wait.
  You'll see the queue size fluctuate between 0 and 3.

- **Cancelling workers:**  
  The workers are cancelled at the end—they're stuck in `while True`, waiting on
`queue.get()`. The only way to stop them is by calling `cancel()`.
This is exactly what you learned in `3_stop.py`.
"""


"""
queue.join() in depth
The queue internally maintains a counter called _unfinished_tasks:
Every queue.put() increments the counter by 1.
Every queue.task_done() decrements it by 1.
queue.join() awaits until that counter reaches exactly 0.
So join() doesn't care about the queue being empty —
 it cares about items being fully processed. An item could be taken from the queue (get()),
making the queue empty, but if task_done() hasn't been called yet, join() keeps waiting.

 put()       → counter: 0 → 1
 put()       → counter: 1 → 2 
 get()       → counter still 2  (item taken, not yet processed)
 task_done() → counter: 2 → 1
 get()       → counter still 1
 task_done() → counter: 1 → 0  ← join() unblocks here
 
"""
