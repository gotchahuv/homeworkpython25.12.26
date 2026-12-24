from time import perf_counter
import asyncio


def timeline(rows):
    print('Задача         Начало     Конец    Диаграмма (1 знак ≈ 0.5 с)')
    for name, start, end in rows:
        offset = round(2 * start)
        width = max(1, round(2 * end) - offset)
        print(f'{str(name):12} {start:8.3f} {end:9.3f}    '
              + ' ' * offset + '=' * width)


async def work(name, seconds):
    start = perf_counter() - origin
    print(name, 'начало', round(start, 3))
    await asyncio.sleep(seconds)
    end = perf_counter() - origin
    print(name, 'конец', round(end, 3))
    return name, start, end


async def task_a():
    return await work('task_a', 3)


async def task_b():
    return await work('task_b', 5)


async def experiment(parallel):
    global origin
    origin = perf_counter()
    if parallel:
        rows = await asyncio.gather(task_a(), task_b())
    else:
        rows = [await task_a(), await task_b()]
    assert all(end - start >= delay for (_, start, end), delay in zip(rows, [3, 5]))
    timeline(rows)


if __name__ == '__main__':
    for parallel in (False, True):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            asyncio.run(experiment(parallel))
            total += perf_counter() - start
        print("gather" if parallel else "Последовательно", "среднее время:", round(total / 2, 4), "с")
    print('Как в задаче 1, ожидания дают около 8 и 5 с. Корутины уступают управление на await '
              'и продолжают работу по очереди в одном потоке событийного цикла.')
