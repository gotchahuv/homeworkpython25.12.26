from threading import Lock, Thread
from time import sleep


class BankAccount:
    def __init__(self, balance, protected=True):
        self.balance = balance
        self.lock = Lock() if protected else None
        self.log = []

    def change(self, delta):
        if self.lock is None:
            return self.update(delta)
        with self.lock:
            return self.update(delta)

    def update(self, delta):
        before = self.balance
        success = before + delta >= 0
        if success:
            sleep(0.001)
            self.balance = before + delta
        self.log.append((delta, success, self.balance))
        print(f'{delta:+} руб.:', 'выполнено' if success else 'отклонено',
              '| баланс:', self.balance)
        return success

    def withdraw(self, amount):
        return self.change(-amount)

    def deposit(self, amount):
        return self.change(amount)


def experiment(protected):
    initial = 10_000
    account = BankAccount(initial, protected)
    operations = [500, -700, -300, -700] * 5

    def perform(delta):
        if delta > 0:
            account.deposit(delta)
        else:
            account.withdraw(-delta)

    workers = []
    for amount in operations:
        thread = Thread(target=perform, args=(amount,))
        workers.append(thread)
        thread.start()
    for thread in workers:
        thread.join()
    expected = initial
    correct = True
    print('Журнал: изменение, успех, остаток')
    for delta, success, balance in account.log:
        print(delta, success, balance)
        if success:
            expected += delta
        correct = correct and balance == expected and balance >= 0
    assert len(account.log) == len(operations)
    print('Lock:', protected, '| по журналу:', expected, '| на счёте:', account.balance,
          '| все записи согласованы:', correct)
    if protected:
        assert correct and expected == account.balance == 4000


if __name__ == '__main__':
    experiment(False)
    experiment(True)
    print('Без общей блокировки две операции могут записать остатки, вычисленные по одному старому балансу.')
