from multiprocessing import Pipe, Process, Queue
from random import randint


def statistics(numbers):
    total = sum(numbers)
    return total, total / len(numbers), min(numbers), max(numbers)


def send_pipe(channel):
    numbers = [randint(1, 1000) for i in range(100)]
    channel.send(numbers)
    result = channel.recv()
    channel.close()
    assert result == statistics(numbers)
    print("Pipe — сумма, среднее, минимум, максимум:", result)


def receive_pipe(channel):
    numbers = channel.recv()
    channel.send(statistics(numbers))
    channel.close()


def send_queue(requests, answers):
    numbers = [randint(1, 1000) for i in range(100)]
    requests.put(numbers)
    result = answers.get()
    assert result == statistics(numbers)
    print("Queue — сумма, среднее, минимум, максимум:", result)


def receive_queue(requests, answers):
    numbers = requests.get()
    answers.put(statistics(numbers))


def run(first, second):
    first.start()
    second.start()
    first.join()
    second.join()
    assert first.exitcode == second.exitcode == 0


if __name__ == "__main__":
    left, right = Pipe()
    run(Process(target=send_pipe, args=(left,)),
        Process(target=receive_pipe, args=(right,)))
    left.close()
    right.close()

    requests = Queue()
    answers = Queue()
    run(Process(target=send_queue, args=(requests, answers)),
        Process(target=receive_queue, args=(requests, answers)))
    requests.close()
    answers.close()
    print("У Pipe два конца одного канала. С Queue удобно выделить одну очередь для чисел и вторую для ответов.")
