import type { CatalogListResponse, CatalogQuery, CatalogSort, StampSummary } from '../api/catalogApi';

/**
 * Мок каталога. Повторяет контракт GET /api/v1/stamps и валидацию
 * stamp_service.list_stamps. url: null у части записей — проверка заглушки.
 */
const stamps: StampSummary[] = [
  { id: '0b6c1e20-0001-4f7e-9f1e-8fd0b6480001', name: 'Голубая почта, 100 лет', price: 450, country: 'СССР', year: 1971, url: null },
  { id: '0b6c1e20-0002-4f7e-9f1e-8fd0b6480002', name: 'Полёт Гагарина', price: 1200, country: 'СССР', year: 1961, url: null },
  { id: '0b6c1e20-0003-4f7e-9f1e-8fd0b6480003', name: 'Дефиниция Germania', price: 89.5, country: 'Германия', year: 1905, url: null },
  { id: '0b6c1e20-0004-4f7e-9f1e-8fd0b6480004', name: 'Красный крест', price: 35, country: 'Российская империя', year: 1914, url: null },
  { id: '0b6c1e20-0005-4f7e-9f1e-8fd0b6480005', name: 'Зубр и косуля', price: 210, country: 'СССР', year: 1957, url: null },
  { id: '0b6c1e20-0006-4f7e-9f1e-8fd0b6480006', name: 'Спутник-1', price: 890, country: 'СССР', year: 1957, url: null },
  { id: '0b6c1e20-0007-4f7e-9f1e-8fd0b6480007', name: 'Первая космическая серия', price: 640, country: 'СССР', year: 1962, url: null },
  { id: '0b6c1e20-0008-4f7e-9f1e-8fd0b6480008', name: 'Рейхспочта: Гинденбург', price: 1550, country: 'Германия', year: 1936, url: null },
  { id: '0b6c1e20-0009-4f7e-9f1e-8fd0b6480009', name: 'Олимпийские игры Берлин', price: 2400, country: 'Германия', year: 1936, url: null },
  { id: '0b6c1e20-000a-4f7e-9f1e-8fd0b648000a', name: 'Большой дракон', price: 12.5, country: 'Китай', year: 1878, url: null },
  { id: '0b6c1e20-000b-4f7e-9f1e-8fd0b648000b', name: 'Красная революция', price: 5600, country: 'Китай', year: 1968, url: null },
  { id: '0b6c1e20-000c-4f7e-9f1e-8fd0b648000c', name: 'Серебряный юбилей короля', price: 480, country: 'Великобритания', year: 1935, url: null },
  { id: '0b6c1e20-000d-4f7e-9f1e-8fd0b648000d', name: 'Пенни Блэк (реплика)', price: 95, country: 'Великобритания', year: 1840, url: null },
  { id: '0b6c1e20-000e-4f7e-9f1e-8fd0b648000e', name: 'Морская почта', price: 130, country: 'Франция', year: 1925, url: null },
  { id: '0b6c1e20-000f-4f7e-9f1e-8fd0b648000f', name: 'Арт-нуво: Муха', price: 720, country: 'Франция', year: 1902, url: null },
  { id: '0b6c1e20-0010-4f7e-9f1e-8fd0b6480010', name: 'Эйфелева башня', price: 55, country: 'Франция', year: 1939, url: null },
  { id: '0b6c1e20-0011-4f7e-9f1e-8fd0b6480011', name: 'Белый генерал', price: 340, country: 'СССР', year: 1945, url: null },
  { id: '0b6c1e20-0012-4f7e-9f1e-8fd0b6480012', name: 'Победа. Знамя над Рейхстагом', price: 380, country: 'СССР', year: 1965, url: null },
  { id: '0b6c1e20-0013-4f7e-9f1e-8fd0b6480013', name: 'Дефиниция Bavaria', price: 140, country: 'Германия', year: 1911, url: null },
  { id: '0b6c1e20-0014-4f7e-9f1e-8fd0b6480014', name: 'Инфляционная серия', price: 18, country: 'Германия', year: 1923, url: null },
  { id: '0b6c1e20-0015-4f7e-9f1e-8fd0b6480015', name: 'Джунгарские горы', price: 260, country: 'Китай', year: 1955, url: null },
  { id: '0b6c1e20-0016-4f7e-9f1e-8fd0b6480016', name: 'Олимпийский Мюнхен', price: 160, country: 'Германия', year: 1972, url: null },
  { id: '0b6c1e20-0017-4f7e-9f1e-8fd0b6480017', name: 'Толстой. Серия', price: 510, country: 'СССР', year: 1948, url: null },
  { id: '0b6c1e20-0018-4f7e-9f1e-8fd0b6480018', name: 'Пушкин. 100 лет', price: 630, country: 'СССР', year: 1937, url: null },
  { id: '0b6c1e20-0019-4f7e-9f1e-8fd0b6480019', name: 'Королевская свадьба', price: 88, country: 'Великобритания', year: 1947, url: null },
  { id: '0b6c1e20-001a-4f7e-9f1e-8fd0b648001a', name: 'Мореплаватели', price: 410, country: 'Португалия', year: 1945, url: null },
  { id: '0b6c1e20-001b-4f7e-9f1e-8fd0b648001b', name: 'Луна-16', price: 95, country: 'СССР', year: 1970, url: null },
  { id: '0b6c1e20-001c-4f7e-9f1e-8fd0b648001c', name: 'Миллионный тираж', price: 7.5, country: 'Китай', year: 1980, url: null },
  { id: '0b6c1e20-001d-4f7e-9f1e-8fd0b648001d', name: 'Олимпийские игры Москва', price: 105, country: 'СССР', year: 1980, url: null },
  { id: '0b6c1e20-001e-4f7e-9f1e-8fd0b648001e', name: 'Цирк на Цветном', price: 65, country: 'Российская империя', year: 1913, url: null },
  { id: '0b6c1e20-001f-4f7e-9f1e-8fd0b648001f', name: 'Авиапочта: первый рейс', price: 950, country: 'Франция', year: 1912, url: null },
];

// Константы из stamp_service — уточни, если у вас другие
const MIN_YEAR = 1840;
const MAX_YEAR = 2100;
const MAX_PAGE_SIZE = 500;

/** Зеркало валидации из stamp_service.list_stamps */
const validateQuery = (q: CatalogQuery): void => {
  if (q.limit < 1 || q.limit > MAX_PAGE_SIZE) {
    throw new Error(`limit must be between 1 and ${MAX_PAGE_SIZE}`);
  }
  if ((q.offset ?? 0) < 0) {
    throw new Error('offset must be non-negative');
  }
  if (q.year_from !== undefined && q.year_to !== undefined && q.year_from > q.year_to) {
    throw new Error('year_from must be less than or equal to year_to');
  }
  if (q.min_price !== undefined && q.max_price !== undefined && q.min_price > q.max_price) {
    throw new Error('min_price must be less than or equal to max_price');
  }
  if (q.year !== undefined && !(MIN_YEAR <= q.year && q.year <= MAX_YEAR)) {
    throw new Error(`year must be between ${MIN_YEAR} and ${MAX_YEAR}`);
  }
};

const collator = new Intl.Collator('ru', { sensitivity: 'base' });

const compareBy = (sort: CatalogSort) => (a: StampSummary, b: StampSummary): number => {
  const dir = sort.startsWith('-') ? -1 : 1;
  const field = sort.replace('-', '') as 'name' | 'price' | 'year';
  if (field === 'name') return dir * collator.compare(a.name, b.name);
  const av = a[field] ?? Number.POSITIVE_INFINITY; // null всегда в конец
  const bv = b[field] ?? Number.POSITIVE_INFINITY;
  return dir * (av - bv);
};

const matchesFilters = (s: StampSummary, q: CatalogQuery): boolean => {
  if (q.search) {
    const needle = q.search.toLowerCase();
    const hay = `${s.name} ${s.country ?? ''}`.toLowerCase();
    if (!hay.includes(needle)) return false;
  }
  if (q.country && !(s.country ?? '').toLowerCase().includes(q.country.toLowerCase())) return false;
  if (q.year !== undefined && s.year !== q.year) return false;
  if (q.year_from !== undefined && (s.year === null || s.year < q.year_from)) return false;
  if (q.year_to !== undefined && (s.year === null || s.year > q.year_to)) return false;
  if (q.min_price !== undefined && (s.price === null || s.price < q.min_price)) return false;
  if (q.max_price !== undefined && (s.price === null || s.price > q.max_price)) return false;
  return true;
};

/** Полный аналог read_stamps: валидация → фильтры → сортировка → пагинация */
export const getCatalogPageMock = (q: CatalogQuery): Promise<CatalogListResponse> =>
  new Promise((resolve, reject) => {
    setTimeout(() => {
      try {
        validateQuery(q);
      } catch (exc) {
        reject(new Error((exc as Error).message));
        return;
      }
      const filtered = stamps.filter((s) => matchesFilters(s, q)).sort(compareBy(q.sort));
      resolve({
        items: filtered.slice(q.offset, q.offset + q.limit),
        total: filtered.length,
        limit: q.limit,
        offset: q.offset,
      });
    }, Math.floor(150 + Math.random() * 250));
  });
