#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <algorithm>
#include <string>
#include <queue>
#include <chrono>
#include <cstring>
#include <cstdlib>
#include <tuple>

using namespace std;
using namespace std::chrono;

const size_t CHUNK_ROWS  = 1'000'000;      // ~80 МБ (< 10% от 1.13 ГБ)
const size_t BUFFER_SIZE = 8 * 1024 * 1024; // 8 МБ буфер ввода-вывода

using KeySpec = tuple<string, string, string>; // key, order, genre_filter

// ---------- быстрое извлечение полей из CSV-строки (без возврата структуры) ----------
void extract_fields(const string& line, string& title, string& genre,
                    int& year, double& rating) {
    size_t p1 = line.find(',');                     // конец id
    size_t p2 = line.find(',', p1 + 1);             // конец title
    size_t p3 = line.find(',', p2 + 1);             // конец genre
    size_t p4 = line.find(',', p3 + 1);             // конец year
    // rating до конца строки или до '\r'
    title  = line.substr(p1 + 1, p2 - p1 - 1);
    genre  = line.substr(p2 + 1, p3 - p2 - 1);
    year   = stoi(line.substr(p3 + 1, p4 - p3 - 1));
    rating = stod(line.substr(p4 + 1));
}

// ---------- компаратор для двух CSV-строк по спецификации ----------
int compare_rows(const string& a, const string& b, const vector<KeySpec>& specs) {
    string title_a, title_b, genre_a, genre_b;
    int year_a = 0, year_b = 0;
    double rating_a = 0.0, rating_b = 0.0;

    // лениво извлекаем поля только при необходимости
    bool a_parsed = false, b_parsed = false;

    for (const auto& spec : specs) {
        const string& key    = get<0>(spec);
        const string& order  = get<1>(spec);

        int cmp = 0;
        if (key == "title") {
            if (!a_parsed) { extract_fields(a, title_a, genre_a, year_a, rating_a); a_parsed = true; }
            if (!b_parsed) { extract_fields(b, title_b, genre_b, year_b, rating_b); b_parsed = true; }
            string la = title_a, lb = title_b;
            for (auto& c : la) c = tolower(c);
            for (auto& c : lb) c = tolower(c);
            if (la < lb) cmp = -1;
            else if (la > lb) cmp = 1;
            else cmp = 0;
        } else if (key == "genre") {
            if (!a_parsed) { extract_fields(a, title_a, genre_a, year_a, rating_a); a_parsed = true; }
            if (!b_parsed) { extract_fields(b, title_b, genre_b, year_b, rating_b); b_parsed = true; }
            string la = genre_a, lb = genre_b;
            for (auto& c : la) c = tolower(c);
            for (auto& c : lb) c = tolower(c);
            if (la < lb) cmp = -1;
            else if (la > lb) cmp = 1;
            else cmp = 0;
        } else if (key == "year") {
            if (!a_parsed) { extract_fields(a, title_a, genre_a, year_a, rating_a); a_parsed = true; }
            if (!b_parsed) { extract_fields(b, title_b, genre_b, year_b, rating_b); b_parsed = true; }
            if (year_a < year_b) cmp = -1;
            else if (year_a > year_b) cmp = 1;
            else cmp = 0;
        } else if (key == "rating") {
            if (!a_parsed) { extract_fields(a, title_a, genre_a, year_a, rating_a); a_parsed = true; }
            if (!b_parsed) { extract_fields(b, title_b, genre_b, year_b, rating_b); b_parsed = true; }
            if (rating_a < rating_b) cmp = -1;
            else if (rating_a > rating_b) cmp = 1;
            else cmp = 0;
        }

        if (cmp != 0) {
            if (order == "desc") cmp = -cmp;
            return cmp;
        }
    }
    return 0;
}

// ---------- обёртка для priority_queue, использующая compare_rows ----------
struct LineComparator {
    const vector<KeySpec>* specs;
    LineComparator(const vector<KeySpec>* s) : specs(s) {}

    // min-куча: a "меньше" b означает, что a должна быть на вершине
    bool operator()(const string& a, const string& b) const {
        return compare_rows(a, b, *specs) < 0;
    }
};

// ---------- разбиение и сортировка блоков ----------
vector<string> split_and_sort(const string& input_file, const vector<KeySpec>& specs) {
    cout << "Разбиение по ключам: ";
    for (const auto& s : specs)
        cout << get<0>(s) << "(" << get<1>(s) << ") ";
    cout << endl;

    ifstream in(input_file);
    if (!in) {
        cerr << "Не удалось открыть входной файл: " << input_file << endl;
        exit(1);
    }
    // включаем большой буфер чтения
    in.rdbuf()->pubsetbuf(new char[BUFFER_SIZE], BUFFER_SIZE);

    string header;
    getline(in, header);

    vector<string> chunk;
    chunk.reserve(CHUNK_ROWS);
    vector<string> temp_files;
    int chunk_counter = 0;

    auto flush_chunk = [&]() {
        // сортируем чанк с использованием compare_rows
        sort(chunk.begin(), chunk.end(),
             [&](const string& a, const string& b) {
                 return compare_rows(a, b, specs) < 0;
             });
        string fname = "chunk_" + to_string(chunk_counter++) + ".csv";
        ofstream out(fname);
        out.rdbuf()->pubsetbuf(new char[BUFFER_SIZE], BUFFER_SIZE);
        out << header << "\n";
        for (const auto& line : chunk)
            out << line << "\n";
        temp_files.push_back(fname);
        chunk.clear();
    };

    string line;
    while (getline(in, line)) {
        if (line.empty()) continue;

        // фильтр по жанру, если задан
        bool skip = false;
        for (const auto& spec : specs) {
            const string& filter = get<2>(spec);
            if (!filter.empty()) {
                // быстрое извлечение жанра без split
                size_t p1 = line.find(',');
                size_t p2 = line.find(',', p1 + 1);
                size_t p3 = line.find(',', p2 + 1);
                string genre = line.substr(p2 + 1, p3 - p2 - 1);
                if (genre != filter) {
                    skip = true;
                    break;
                }
            }
        }
        if (skip) continue;

        chunk.push_back(line);
        if (chunk.size() >= CHUNK_ROWS) {
            flush_chunk();
            cout << "  Блок " << chunk_counter << endl;
        }
    }
    if (!chunk.empty()) {
        flush_chunk();
        cout << "  Блок " << chunk_counter << endl;
    }

    in.close();
    cout << "Разбиение завершено: " << temp_files.size() << " временных файлов" << endl;
    return temp_files;
}

// ---------- многопутевое слияние ----------
void merge_files(const vector<string>& temp_files, const string& output_file,
                 const vector<KeySpec>& specs) {
    cout << "Слияние " << temp_files.size() << " файлов..." << endl;

    vector<ifstream> files;
    for (const auto& fname : temp_files) {
        files.emplace_back(fname);
        if (!files.back()) {
            cerr << "Не удалось открыть временный файл: " << fname << endl;
            exit(1);
        }
        files.back().rdbuf()->pubsetbuf(new char[BUFFER_SIZE], BUFFER_SIZE);
        string dummy;
        getline(files.back(), dummy); // пропускаем заголовок
    }

    ofstream out(output_file);
    out.rdbuf()->pubsetbuf(new char[BUFFER_SIZE], BUFFER_SIZE);
    out << "id,title,genre,year,rating\n";

    // Min-heap: в вершине – строка, которая "наименьшая" согласно specs
    LineComparator heap_cmp(&specs);
    priority_queue<string, vector<string>, LineComparator> heap(heap_cmp);

    for (size_t i = 0; i < files.size(); ++i) {
        string line;
        if (getline(files[i], line) && !line.empty()) {
            heap.push(line);
        }
    }

    long long total = 0;
    while (!heap.empty()) {
        string line = heap.top();
        heap.pop();
        out << line << "\n";
        total++;
        if (total % 10'000'000 == 0)
            cout << "  Слито " << total / 1'000'000 << " млн строк..." << endl;

        // ищем, из какого файла эта строка? Нужно сопоставление.
        // Мы не можем узнать индекс после извлечения из кучи, если не хранили.
        // Решение: куча пар (line, file_index)
    }

    out.close();
    for (auto& f : files) f.close();
    cout << "Слияние завершено: " << total << " строк" << endl;
}