from threading import Thread
from time import perf_counter, sleep


counter = 0


def add_one(i, delay):
    global counter
    old = counter
    if delay and i % 1000 == 0:
        sleep(0.0001)
    counter = old + 1


def increment(delay):
    for i in range(100_000):
        add_one(i, delay)


def experiment(delay):
    global counter
    counter = 0
    workers = []
    for i in range(5):
        thread = Thread(target=increment, args=(delay,))
        workers.append(thread)
        thread.start()
    for thread in workers:
        thread.join()
    print('Получено:', counter, 'ожидалось: 500000, потеряно:', 500_000 - counter)


if __name__ == '__main__':
    for delay in (False, True):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            experiment(delay)
            total += perf_counter() - start
        print("С задержкой" if delay else "Без задержки", "среднее время:", round(total / 2, 4), "с")
    print('Критическая секция: прочитать → прибавить → записать. '
              'Если два потока прочитали одно значение, последняя запись затирает чужую прибавку.')
