from random import Random
from time import perf_counter
import asyncio


def delays(count):
    rng = Random(21)
    return [rng.uniform(1, 4) for _ in range(count)]


async def experiment(parallel):
    waits = delays(10)
    starts, ends = [], []

    async def process_order(order_id):
        starts.append(order_id)
        print('Начата обработка заказа', order_id)
        await asyncio.sleep(waits[order_id - 1])
        ends.append(order_id)
        return order_id, 'обработан'

    ids = list(range(1, 11))
    if parallel:
        rows = await asyncio.gather(*(process_order(i) for i in ids))
    else:
        rows = [await process_order(i) for i in ids]
    assert rows == [(i, 'обработан') for i in ids] and sorted(ends) == ids
    print('Результаты:', rows, '\nПорядок запуска:', starts, '\nПорядок завершения:', ends)


if __name__ == '__main__':
    for parallel in (False, True):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            asyncio.run(experiment(parallel))
            total += perf_counter() - start
        print("gather" if parallel else "Последовательно", "среднее время:", round(total / 2, 4), "с")
    print('При совместном запуске первыми обычно заканчиваются заказы с меньшим ожиданием.')
