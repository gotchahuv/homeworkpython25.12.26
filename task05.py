from threading import Lock, Thread
from time import sleep


class BankAccount:
    def __init__(self, balance, protected=True):
        self.balance = balance
        self.lock = Lock() if protected else None
        self.log = []

    def withdraw(self, amount):
        if self.lock is None:
            return self.take_money(amount)
        with self.lock:
            return self.take_money(amount)

    def take_money(self, amount):
        before = self.balance
        success = amount <= before
        if success:
            sleep(0.001)
            self.balance = before - amount
        self.log.append(success)
        print(f'Снятие {amount} руб.:', 'выполнено' if success else 'отклонено',
              '| баланс:', self.balance)
        return success


def experiment(protected):
    account = BankAccount(10_000, protected)
    workers = []
    for amount in [1000] * 20:
        thread = Thread(target=account.withdraw, args=(amount,))
        workers.append(thread)
        thread.start()
    for thread in workers:
        thread.join()
    success = sum(account.log)
    correct = account.balance == 10_000 - success * 1000 and account.balance >= 0
    print('Lock:', protected, '| начальный баланс: 10000 | успешно:', success,
          '| отказов:', 20 - success, '| итог:', account.balance, '| баланс сходится:', correct)
    if protected:
        assert correct and success == 10


if __name__ == '__main__':
    for protected in (False, True):
        experiment(protected)
