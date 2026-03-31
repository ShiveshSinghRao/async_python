import asyncio


async def do_work(name, seconds):
    print(f"[{name}] starting, will take {seconds}s\n")
    await asyncio.sleep(seconds)
    print(f"[{name}] done!\n")
    return f"{name} result"


async def main():
    # This does NOT start the coroutine yet - it's just a coroutine object
    coro = do_work("lazy", 1)  # this is a coroutine object - Not running yet
    print(f"Type of coro: {type(coro)}\n")

    # THIS actually schedules it on the event loop
    task = asyncio.create_task(do_work("eager", 1))
    print(f"Type of task: {type(task)}\n")

    # Now we await both
    result1 = await coro  # "lazy" just started, wait for it to finish
    result2 = await task  # "eager" already finished, just grab result

    print(f"Results: {result1}, {result2}\n")


asyncio.run(main())
