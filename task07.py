from threading import Event, Lock, RLock, Thread


class BankAccount:
    def __init__(self, lock):
        self.lock = lock
        self.balance = 1000
        self.inside_report = Event()

    def get_balance(self):
        with self.lock:
            return self.balance

    def withdraw(self, amount):
        with self.lock:
            if self.balance < amount:
                return False
            self.balance -= amount
            return True

    def withdraw_with_report(self, amount):
        with self.lock:
            self.inside_report.set()
            success = self.withdraw(amount)
            return amount, success, self.get_balance()


if __name__ == '__main__':
    account = BankAccount(RLock())
    report = account.withdraw_with_report(300)
    print('Сумма, успех, остаток:', report)
    assert report == (300, True, 700)
    account = BankAccount(Lock())
    worker = Thread(target=account.withdraw_with_report, args=(300,), daemon=True)
    worker.start()
    account.inside_report.wait()
    worker.join(timeout=0.3)
    assert worker.is_alive()
    print('С Lock поток заблокирован внутри withdraw. Внешний метод уже удерживает Lock. '
          'RLock разрешает тому же потоку вложенный захват.')
