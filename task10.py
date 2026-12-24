from random import Random
from time import perf_counter
from multiprocessing import Process, Queue


def worker(index, value, queue):
    result = process_chunk(value)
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


def process_chunk(data):
    return min(data), max(data), sum(data)


def combine(rows):
    return min(r[0] for r in rows), max(r[1] for r in rows), sum(r[2] for r in rows)


if __name__ == '__main__':
    rng = Random(21)
    data = rng.choices(range(256), k=10_000_000)
    step = len(data) // 4
    chunks = [data[i:i + step] for i in range(0, len(data), step)]
    times = {}
    expected = []
    for mode in ('Последовательно', 'Процессы'):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            if mode == 'Последовательно':
                results = [process_chunk(value) for value in chunks]
            elif mode == 'Процессы':
                results = processes(chunks)
            total += perf_counter() - start
            if not expected:
                expected = results
            assert results == expected
        times[mode] = total / 2
        print(mode, "среднее время:", round(times[mode], 5), "с")
    result = combine(results)
    assert result == process_chunk(data)
    print("Минимум, максимум, сумма:", result)
    print("Ускорение:", round(times["Последовательно"] / times["Процессы"], 2))
