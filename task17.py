from time import perf_counter
from random import Random
import asyncio


def delays(count):
    rng = Random(21)
    return [rng.uniform(1, 4) for _ in range(count)]


async def experiment(limit):
    waits = delays(15)
    semaphore = asyncio.Semaphore(limit)
    active = peak = 0

    async def process_order(order_id):
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            print(f'Заказ {order_id}: одновременно {active}')
            try:
                await asyncio.sleep(waits[order_id - 1])
                return order_id
            finally:
                active -= 1

    ids = list(range(1, 16))
    completed = await asyncio.gather(*(process_order(i) for i in ids))
    assert completed == ids and active == 0 and peak == limit
    print('Обработано:', len(completed), '| максимум одновременно:', peak)


if __name__ == '__main__':
    for limit in (1, 3, 5, 15):
        total = 0
        for repeat in range(2):
            start = perf_counter()
            asyncio.run(experiment(limit))
            total += perf_counter() - start
        print(f"Лимит {limit}", "среднее время:", round(total / 2, 4), "с")
    print('Семафор допускает внутрь блока заданное число заказов. '
              'При большем лимите перекрывается больше ожиданий.')
