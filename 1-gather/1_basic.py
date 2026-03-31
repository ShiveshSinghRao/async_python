import asyncio


async def task1():
    print("T1 start")
    await asyncio.sleep(2)
    print("T1 end")


async def task2():
    print("T2 start")
    await asyncio.sleep(3)
    print("T2 end")


async def main():
    await asyncio.gather(task1(), task2())


asyncio.run(main())


"""
Here task1() and task2() are raw coroutine objects. 
gather internally wraps each one in a Task for you, then runs them concurrently. 
You don't get individual Task handles — you can't cancel one independently.
gather with pre-created tasks:
t1 = asyncio.create_task(fetch_data("A", 2))
t2 = asyncio.create_task(fetch_data("B", 2))
await asyncio.gather(t1, t2) # this is the same as await asyncio.gather(task1(), task2())
"""

"""
async def foo():        ← coroutine function (the recipe)
    ...

coro = foo()            ← coroutine object (recipe card, not cooking yet)

task = create_task(coro) ← Task (put in the oven, cooking NOW)

gather(foo(), foo())    ← wraps coroutines in Tasks internally, waits for all

async with TaskGroup()  ← safer gather: auto-cancels on error, structured
"""
