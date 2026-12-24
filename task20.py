from time import perf_counter, sleep
import asyncio


async def work(name, blocking, events):
    events.append((name, 'начало'))
    print(*events[-1])
    if blocking:
        sleep(3)
    else:
        await asyncio.sleep(3)
    events.append((name, 'конец'))
    print(*events[-1])
    return name


async def worker_a(blocking, events):
    return await work('A', blocking, events)


async def worker_b(blocking, events):
    return await work('B', blocking, events)


async def experiment(blocking):
    events = []
    rows = await asyncio.gather(worker_a(blocking, events), worker_b(blocking, events))
    assert rows == ['A', 'B']
    if blocking:
        assert events[1] == ('A', 'конец')
    else:
        assert events[1] == ('B', 'начало')


if __name__ == '__main__':
    for blocking in (True, False):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            asyncio.run(experiment(blocking))
            total += perf_counter() - start
        print("time.sleep" if blocking else "asyncio.sleep", "среднее время:", round(total / 2, 4), "с")
    print('time.sleep удерживает поток событийного цикла: B начинает после A (около 6 с). '
              'await asyncio.sleep передаёт управление циклу: оба ожидания занимают около 3 с.')
