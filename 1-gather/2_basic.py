import asyncio


async def task1():
    print("T1 start")
    await asyncio.sleep(2)
    print("T1 end")


async def task2():
    print("T2 start")
    await asyncio.sleep(1)
    print("T2 end")


async def main():
    await asyncio.gather(task1(), task2())


asyncio.run(main())
