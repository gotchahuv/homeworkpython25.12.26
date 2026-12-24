from multiprocessing import Process, Queue
from time import perf_counter


def calculate(number):
    return sum(i * i for i in range(1, number + 1))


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


if __name__ == '__main__':
    numbers = [400_000, 500_000, 600_000, 700_000]
    times = {}
    expected = []
    for mode in ('Последовательно', 'Процессы'):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            if mode == 'Последовательно':
                results = [calculate(value) for value in numbers]
            elif mode == 'Процессы':
                results = processes(numbers)
            total += perf_counter() - start
            if not expected:
                expected = results
            assert results == expected
        times[mode] = total / 2
        print(mode, "среднее время:", round(times[mode], 5), "с")
    print("Суммы квадратов:", results)
    print("Для коротких задач запуск процессов и передача данных могут занять больше времени, чем расчёт.")
