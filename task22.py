from threading import Thread
from time import perf_counter
from multiprocessing import Process, Queue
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


def worker(index, value, queue):
    result = calculate(value)
    queue.put((index, result))


def processes(values):
    queue = Queue()
    workers = []
    for index, value in enumerate(values):
        process = Process(target=worker, args=(index, value, queue))
        workers.append(process)
        process.start()
    results = [None] * len(values)
    for process in workers:
        index, result = queue.get()
        results[index] = result
    for process in workers:
        process.join()
    return results


def calculate(number):
    total = 0
    for _ in range(3):
        for i in range(1, number + 1):
            total += i * i + i * i * i
    return total


async def async_run(numbers):
    async def run_one(number):
        return calculate(number)
    return await asyncio.gather(*(run_one(n) for n in numbers))


if __name__ == '__main__':
    numbers = [400_000, 450_000, 500_000, 550_000]
    times = {}
    expected = []
    for mode in ('Последовательно', 'Процессы', 'Потоки', 'asyncio'):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            if mode == 'Последовательно':
                results = [calculate(value) for value in numbers]
            elif mode == 'Процессы':
                results = processes(numbers)
            elif mode == 'Потоки':
                results = run_threads(calculate, numbers)
            elif mode == 'asyncio':
                results = asyncio.run(async_run(numbers))
            total += perf_counter() - start
            if not expected:
                expected = results
            assert results == expected
        times[mode] = total / 2
        print(mode, "среднее время:", round(times[mode], 5), "с")
    print("Результаты:", results)
    print("Процессы могут распределить вычисления между ядрами. В CPython с GIL потоки лучше подходят для ожидания ввода-вывода. Корутины здесь выполняют расчёты по очереди.")
