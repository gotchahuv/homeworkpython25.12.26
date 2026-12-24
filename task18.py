from time import perf_counter
import asyncio
import random


async def fetch_data(source_id):
    print('Запрос к источнику', source_id)
    await asyncio.sleep(random.uniform(1, 5))
    if random.random() < 0.25:
        raise ConnectionError(f'Источник {source_id} недоступен')
    return source_id, f'Данные источника {source_id}'


async def main():
    semaphore = asyncio.Semaphore(4)

    async def limited(source_id):
        async with semaphore:
            return await fetch_data(source_id)

    ids = list(range(1, 11))
    start = perf_counter()
    results = await asyncio.gather(*(limited(i) for i in ids), return_exceptions=True)
    elapsed = perf_counter() - start
    failed, successful = [], []
    for i, result in zip(ids, results):
        if isinstance(result, Exception):
            print(result)
            failed.append(i)
        else:
            assert result[0] == i
            successful.append(result)
    print('Успешные запросы:', successful, '\nИсточники с ошибками:', failed)
    assert sorted([i for i, data in successful] + failed) == ids
    print(f'Общее время: {elapsed:.3f} с')


if __name__ == '__main__':
    asyncio.run(main())
