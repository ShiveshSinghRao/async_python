import asyncio


async def stubborn_work(name):
    try:
        print(f"[{name}] started working...")
        await asyncio.sleep(10)
        print(f"[{name}] finished!")  # will this ever print?
        return f"{name} done"
    except asyncio.CancelledError:
        print(f"[{name}] I was cancelled! Cleaning up...")
        raise  # IMPORTANT: always re-raise CancelledError


async def main():
    task = asyncio.create_task(stubborn_work("worker-1"))

    # Let it run for 1 second
    await asyncio.sleep(1)

    # Now cancel it
    print("Boss says: stop working!")
    task.cancel()

    # What happens when we await a cancelled task?
    try:
        result = await task
        print(f"Got result: {result}")
    except asyncio.CancelledError:
        print("Task was indeed cancelled, no result available")

    print(f"Task state - cancelled: {task.cancelled()}, done: {task.done()}")


asyncio.run(main())

"""
A worker is a task running a while True loop.
To stop it, you cancel() it. The CancelledError breaks out of the loop.
The try/except CancelledError gives you a chance to clean up.
If you don't re-raise, the worker keeps running -- a silent, nasty bug.
"""
