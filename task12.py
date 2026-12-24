from concurrent.futures import ProcessPoolExecutor
from time import perf_counter


def simulate(city):
    population, infected = city
    # Учебная модель: прирост пропорционален текущему числу заражённых
    # и доле ещё незаражённых жителей. Округление только в конце.
    for _ in range(1000):
        infected += 0.006 * infected * (1 - infected / population)
    return round(infected)


def parallel(cities):
    with ProcessPoolExecutor(4) as pool:
        return list(pool.map(simulate, cities))


if __name__ == '__main__':
    summary = []
    for count in (4, 16, 64):
        cities = [(10_000 + i * 100, i + 5) for i in range(count)]
        times = {}
        expected = []
        for mode in ('Последовательно', 'Процессы'):
            total = 0
            for repeat in range(2):
                start = perf_counter()
                if mode == 'Последовательно':
                    results = [simulate(value) for value in cities]
                elif mode == 'Процессы':
                    results = parallel(cities)
                total += perf_counter() - start
                if not expected:
                    expected = results
                assert results == expected
            times[mode] = total / 2
            print(mode, "среднее время:", round(times[mode], 5), "с")
        print("Количество пунктов:", count, "заражённых в каждом:", results)
        summary.append((count, times["Последовательно"], times["Процессы"]))
    print("Пункты | последовательно, с | пул, с")
    for row in summary:
        print(*row)
