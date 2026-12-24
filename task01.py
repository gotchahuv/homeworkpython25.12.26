from time import perf_counter, sleep
from threading import Thread


def timeline(rows):
    print('Задача         Начало     Конец    Диаграмма (1 знак ≈ 0.5 с)')
    for name, start, end in rows:
        offset = round(2 * start)
        width = max(1, round(2 * end) - offset)
        print(f'{str(name):12} {start:8.3f} {end:9.3f}    '
              + ' ' * offset + '=' * width)


def work(name, seconds):
    start = perf_counter() - origin
    print(name, 'начало', round(start, 3))
    sleep(seconds)
    end = perf_counter() - origin
    print(name, 'конец', round(end, 3))
    rows.append((name, start, end))


def task_a():
    return work('task_a', 3)


def task_b():
    return work('task_b', 5)


def experiment(parallel):
    global origin, rows
    origin = perf_counter()
    rows = []
    if parallel:
        a = Thread(target=task_a)
        b = Thread(target=task_b)
        a.start()
        b.start()
        a.join()
        b.join()
    else:
        task_a()
        task_b()
    rows.sort()
    assert len(rows) == 2
    assert all(end - start >= delay for (_, start, end), delay in zip(rows, [3, 5]))
    timeline(rows)


if __name__ == '__main__':
    for parallel in (False, True):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            experiment(parallel)
            total += perf_counter() - start
        print("Два потока" if parallel else "Последовательно", "среднее время:", round(total / 2, 4), "с")
    print('При последовательном запуске ожидания складываются: 3 + 5 ≈ 8 с. '
              'В двух потоках они перекрываются: около 5 с.')
