from concurrent.futures import ThreadPoolExecutor
from threading import Lock, Thread
from time import perf_counter, sleep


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


def experiment(mode):
    active = peak = 0
    lock = Lock()

    def download(number):
        nonlocal active, peak
        name = f'file_{number}.txt'
        with lock:
            active += 1
            peak = max(peak, active)
        start = perf_counter()
        print(name, 'начало загрузки')
        sleep(0.1 + number * 0.02)
        elapsed = perf_counter() - start
        with lock:
            active -= 1
        print(name, 'загружен')
        return name, elapsed

    numbers = range(1, 11)
    if mode == 'Последовательно':
        rows = list(map(download, numbers))
    elif mode == 'Потоки':
        rows = run_threads(download, numbers)
    else:
        with ThreadPoolExecutor(3) as pool:
            rows = list(pool.map(download, numbers))
    assert [name for name, _ in rows] == [f'file_{i}.txt' for i in numbers]
    assert active == 0 and peak <= {'Последовательно': 1, 'Потоки': 10, 'Пул': 3}[mode]
    for name, duration in rows:
        print(f'{name}: {duration:.3f} с')
    print('Максимум одновременных загрузок:', peak)


if __name__ == '__main__':
    for mode in ("Последовательно", "Потоки", "Пул"):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            experiment(mode)
            total += perf_counter() - start
        print(mode, "среднее время:", round(total / 2, 4), "с")
    print('Три рабочих потока обслуживают очередь файлов, ограничивая число активных загрузок.')
