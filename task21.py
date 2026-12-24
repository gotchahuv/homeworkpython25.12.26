from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, sleep
from threading import Thread
import asyncio


def run_threads(function, items):
    results = [None] * len(items)

    def work(index, item):
        results[index] = function(item)

    workers = []
    for index, item in enumerate(items):
        thread = Thread(target=work, args=(index, item))
        workers.append(thread)
        thread.start()
    for thread in workers:
        thread.join()
    return results


def timeline(rows):
    print('Задача         Начало     Конец    Диаграмма (1 знак ≈ 0.5 с)')
    for name, start, end in rows:
        offset = round(2 * start)
        width = max(1, round(2 * end) - offset)
        print(f'{str(name):12} {start:8.3f} {end:9.3f}    '
              + ' ' * offset + '=' * width)


def experiment(mode):
    origin = perf_counter()

    def request(number):
        start = perf_counter() - origin
        sleep(2)
        return number, start, perf_counter() - origin

    async def async_request(number):
        start = perf_counter() - origin
        await asyncio.sleep(2)
        return number, start, perf_counter() - origin

    async def gather_all():
        return await asyncio.gather(*(async_request(i) for i in ids))

    ids = list(range(1, 11))
    if mode == 'Последовательно':
        rows = list(map(request, ids))
    elif mode == 'threading':
        rows = run_threads(request, ids)
    elif mode == 'ThreadPoolExecutor':
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(request, ids))
    else:
        rows = asyncio.run(gather_all())
    assert [i for i, _, _ in rows] == ids and all(end - start >= 2 for _, start, end in rows)
    timeline(rows)


if __name__ == '__main__':
    times = {}
    for mode in ("Последовательно", "threading", "ThreadPoolExecutor", "asyncio"):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            experiment(mode)
            total += perf_counter() - start
        times[mode] = total / 2
    print("Способ | среднее время, с")
    for mode, seconds in times.items():
        print(mode, round(seconds, 3))
    print('Последовательный режим удобен для зависимых операций. Потоки перекрывают блокирующий ввод-вывод. '
              'Пул ограничивает число потоков. asyncio обслуживает много ожидающих запросов в одном потоке '
              'при наличии асинхронного интерфейса.')
