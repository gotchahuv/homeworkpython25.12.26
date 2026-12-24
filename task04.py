from time import perf_counter, sleep
from threading import Lock, Thread


counter = 0


def add_one(i, delay):
    global counter
    old = counter
    if delay and i % 1000 == 0:
        sleep(0.0001)
    counter = old + 1


def increment(lock):
    for i in range(100_000):
        if lock is None:
            add_one(i, True)
        else:
            with lock:
                add_one(i, True)


def experiment(protected):
    global counter
    counter = 0
    lock = Lock() if protected else None
    workers = []
    for i in range(5):
        thread = Thread(target=increment, args=(lock,))
        workers.append(thread)
        thread.start()
    for thread in workers:
        thread.join()
    print('Получено:', counter, 'ожидалось: 500000, потеряно:', 500_000 - counter)
    if protected:
        assert counter == 500_000


if __name__ == '__main__':
    for protected in (False, True):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            experiment(protected)
            total += perf_counter() - start
        print("С Lock" if protected else "Без Lock", "среднее время:", round(total / 2, 4), "с")
    print('Один Lock защищает чтение, сложение и запись во всех пяти потоках. '
              'Конструкция with освобождает его и при исключении.')
