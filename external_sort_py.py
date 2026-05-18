# external_sort_py.py
import os
import heapq
import time
import functools

CHUNK_ROWS = 220_000                # укладываемся в 10% от 1.13 ГБ
BUFFER_SIZE = 8 * 1024 * 1024       # буфер 8 МБ


def extract_fields(line):
    """Быстрое извлечение полей без split по всей строке."""
    parts = line.strip().split(',', 4)
    return parts[0], parts[1], parts[2], int(parts[3]), float(parts[4])


def make_key(line, specs):
    """Создаёт кортеж значений для сортировки. Вызывается один раз для каждой строки."""
    _, title, genre, year, rating = extract_fields(line)
    keys = []
    for key, order, _ in specs:
        if key == 'title':
            keys.append(title.lower())
        elif key == 'genre':
            keys.append(genre.lower())
        elif key == 'year':
            keys.append(year)
        elif key == 'rating':
            keys.append(rating)
    return tuple(keys)


class RowWrapper:
    """Обёртка строки с уже вычисленным ключом и спецификацией."""
    __slots__ = ('line', 'key', 'specs')

    def __init__(self, line, specs):
        self.line = line
        self.key = make_key(line, specs)
        self.specs = specs

    def __lt__(self, other):
        """Сравнение двух обёрток с учётом asc/desc каждого ключа."""
        for i, (_, order, _) in enumerate(self.specs):
            a_val = self.key[i]
            b_val = other.key[i]
            if a_val < b_val:
                cmp = -1
            elif a_val > b_val:
                cmp = 1
            else:
                continue
            if order == 'desc':
                cmp = -cmp
            return cmp < 0
        return False


def split_and_sort(input_file, specs):
    print(f"Разбиение по ключам: {specs}")
    temp_files = []

    with open(input_file, 'r', buffering=BUFFER_SIZE, encoding='utf-8') as f:
        header = f.readline()
        chunk = []

        for line in f:
            if not line.strip():
                continue

            # Фильтр по жанру
            skip = False
            for _, _, genre_filter in specs:
                if genre_filter:
                    # быстрое извлечение жанра без полного split
                    start = line.find(',', line.find(',') + 1) + 1
                    end = line.find(',', start)
                    if line[start:end] != genre_filter:
                        skip = True
                        break
            if skip:
                continue

            chunk.append(RowWrapper(line, specs))
            if len(chunk) >= CHUNK_ROWS:
                chunk.sort()
                temp_name = f'chunk_{len(temp_files)}.csv'
                with open(temp_name, 'w', buffering=BUFFER_SIZE, encoding='utf-8') as out:
                    out.write(header)
                    out.writelines(w.line for w in chunk)
                temp_files.append(temp_name)
                print(f"  Блок {len(temp_files)}")
                chunk = []

        if chunk:
            chunk.sort()
            temp_name = f'chunk_{len(temp_files)}.csv'
            with open(temp_name, 'w', buffering=BUFFER_SIZE, encoding='utf-8') as out:
                out.write(header)
                out.writelines(w.line for w in chunk)
            temp_files.append(temp_name)

    print(f"Разбиение завершено: {len(temp_files)} файлов")
    return temp_files


def merge_files(temp_files, output_file, specs):
    print(f"Слияние {len(temp_files)} файлов...")

    files = [open(f, 'r', buffering=BUFFER_SIZE, encoding='utf-8') for f in temp_files]
    for f in files:
        f.readline()  # заголовок

    with open(output_file, 'w', buffering=BUFFER_SIZE, encoding='utf-8') as out:
        out.write('id,title,genre,year,rating\n')

        heap = []
        for idx, f in enumerate(files):
            line = f.readline()
            if line:
                heapq.heappush(heap, (RowWrapper(line, specs), idx))

        total = 0
        while heap:
            wrapper, idx = heapq.heappop(heap)
            out.write(wrapper.line)
            total += 1
            if total % 10_000_000 == 0:
                print(f"  Слито {total // 1_000_000} млн строк...")

            next_line = files[idx].readline()
            if next_line:
                heapq.heappush(heap, (RowWrapper(next_line, specs), idx))

    for f in files:
        f.close()
    print(f"Слияние завершено: {total} строк")


def external_sort(input_file='data.csv', output_file='sorted.txt', specs=None):
    """
    specs – список кортежей (key, order, genre_filter)
    Пример: [('year', 'desc', None), ('rating', 'asc', None)]
    """
    if not specs:
        specs = [('title', 'asc', None)]

    print(f"=== Внешняя сортировка (Python) ===")
    print(f"Файл: {input_file}, ключи: {specs}")

    start = time.time()
    t0 = time.time()
    temp_files = split_and_sort(input_file, specs)
    t1 = time.time()
    merge_files(temp_files, output_file, specs)
    t2 = time.time()

    for f in temp_files:
        os.remove(f)

    print(f'\nРезультаты:')
    print(f'  Разбиение: {t1 - t0:.1f} сек')
    print(f'  Слияние:   {t2 - t1:.1f} сек')
    print(f'  Всего:     {t2 - start:.1f} сек')


if __name__ == '__main__':
    external_sort('data.csv', 'sorted.txt', [('rating', 'desc', None), ('title', 'asc', None)])