from queue import Queue
from threading import Thread
from time import sleep


def main():
    orders = Queue()
    completed = Queue()

    def produce(group):
        for i in range(1, 6):
            orders.put((f'{group}-{i}', ['чай', 'кофе'][group - 1], i))

    def consume():
        while True:
            order = orders.get()
            try:
                if order is None:
                    return
                sleep(0.02)
                print('Обработан заказ %s: %s, %d шт.' % order)
                completed.put(order[0])
            finally:
                orders.task_done()

    consumers = [Thread(target=consume) for _ in range(3)]
    producers = [Thread(target=produce, args=(i,)) for i in (1, 2)]
    for thread in consumers + producers:
        thread.start()
    for thread in producers:
        thread.join()
    for _ in consumers:
        orders.put(None)
    orders.join()
    for thread in consumers:
        thread.join()
    assert completed.qsize() == 10
    assert {completed.get() for _ in range(10)} == {f'{g}-{i}' for g in (1, 2) for i in range(1, 6)}
    print('Все 10 заказов обработаны. Queue синхронизирует put/get, а join ждёт всех task_done.')


if __name__ == '__main__':
    main()
