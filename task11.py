from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from multiprocessing import Process, Queue


def worker(index, value, queue):
    try:
        queue.put((index, calculate_factorial(value), None))
    except Exception as error:
        queue.put((index, None, repr(error)))


def processes(values):
    queue = Queue()
    workers = [Process(target=worker, args=(i, value, queue))
               for i, value in enumerate(values)]
    for process in workers:
        process.start()
    results = [queue.get() for _ in workers]
    for process in workers:
        process.join()
    queue.close()
    ordered = []
    for index, value, error in sorted(results):
        if error is not None:
            raise RuntimeError(f'Вычисление {index + 1}: {error}')
        ordered.append(value)
    return ordered


def calculate_factorial(number):
    if number < 0:
        raise ValueError('Факториал определён для неотрицательных целых чисел')
    result = 1
    for i in range(2, number + 1):
        result *= i
    return result


def pooled(numbers):
    with ProcessPoolExecutor(4) as pool:
        return list(pool.map(calculate_factorial, numbers))


if __name__ == '__main__':
    numbers = list(range(100, 2100, 100))
    try:
        times = {}
        expected = []
        for mode in ('Последовательно', 'Процессы', 'Пул'):
            total = 0
            for repeat in range(2):
                start = perf_counter()
                if mode == 'Последовательно':
                    results = [calculate_factorial(value) for value in numbers]
                elif mode == 'Процессы':
                    results = processes(numbers)
                elif mode == 'Пул':
                    results = pooled(numbers)
                total += perf_counter() - start
                if not expected:
                    expected = results
                assert results == expected
            times[mode] = total / 2
            print(mode, "среднее время:", round(times[mode], 5), "с")
        print("Факториалы всех 20 чисел совпали.")
        print("Пул повторно использует четыре процесса для всех задач.")
    except (ValueError, RuntimeError) as error:
        print("Ошибка вычисления:", error)
