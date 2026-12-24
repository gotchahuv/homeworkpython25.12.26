import asyncio


async def worker(number):
    print(number, 'выполняется')
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print(number, 'отменена')
        raise
    print(number, 'завершена')
    return number


async def main():
    tasks = []
    for i in range(1, 6):
        tasks.append(asyncio.create_task(worker(i)))
        print(i, 'создана')
    await asyncio.sleep(3)
    for task in tasks[:2]:
        task.cancel()
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for i, task in enumerate(tasks, 1):
        print(i, 'отменена' if task.cancelled() else 'завершена')
    assert all(isinstance(r, asyncio.CancelledError) for r in results[:2])
    assert results[2:] == [3, 4, 5]
    print('cancel() запрашивает отмену. В точке ожидания возникает CancelledError. '
          'После обработки worker передаёт исключение дальше, сохраняя статус отмены.')


if __name__ == '__main__':
    asyncio.run(main())
