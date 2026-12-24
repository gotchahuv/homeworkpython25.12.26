from multiprocessing import Lock, Process, Queue, Value
from time import sleep


def withdraw(balance):
    old = balance.value
    if old < 100:
        return False
    sleep(0.0001)
    balance.value = old - 100
    return True


def withdraw_many(balance, lock, queue):
    success = 0
    for i in range(100):
        if lock is None:
            success += withdraw(balance)
        else:
            with lock:
                success += withdraw(balance)
    queue.put(success)


def experiment(protected):
    balance = Value('i', 100_000, lock=False)
    lock = Lock() if protected else None
    queue = Queue()
    jobs = [Process(target=withdraw_many, args=(balance, lock, queue)) for _ in range(10)]
    for job in jobs:
        job.start()
    success = sum(queue.get() for _ in jobs)
    for job in jobs:
        job.join()
        assert job.exitcode == 0
    queue.close()
    expected = 100_000 - success * 100
    print('Lock:', protected, '| успешно:', success, '| отклонено:', 1000 - success,
          '| баланс:', balance.value, '| по операциям:', expected)
    if protected:
        assert balance.value == expected == 0 and success == 1000


if __name__ == '__main__':
    experiment(False)
    experiment(True)
    print('Без Lock два процесса могут прочитать одинаковый остаток и записать одно уменьшение вместо двух.')
