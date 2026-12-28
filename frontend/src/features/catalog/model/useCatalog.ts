import { useCallback, useEffect, useRef, useState } from 'react';
import type { CatalogListResponse, CatalogQuery, CatalogSort } from '../api/catalogApi';
import { getCatalogPage } from '../api/catalogApi';

const PAGE_SIZE = 24;

type Filters = Omit<CatalogQuery, 'limit' | 'offset' | 'sort'>;

export const useCatalog = (initialSort: CatalogSort = 'name') => {
  // В .py дефолт сортировки — "name", берём тот же
  const [sort, setSort] = useState<CatalogSort>(initialSort);
  const [filters, setFilters] = useState<Filters>({});
  const [offset, setOffset] = useState(0);
  const [data, setData] = useState<CatalogListResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Защита от гонки: отвечать имеет право только последний запрос
  const seq = useRef(0);

  const load = useCallback(async () => {
    const mySeq = ++seq.current;
    setLoading(true);
    setError(null);
    try {
      const result = await getCatalogPage({ ...filters, sort, limit: PAGE_SIZE, offset });
      if (mySeq !== seq.current) return;
      setData(result);
    } catch (exc) {
      if (mySeq !== seq.current) return;
      // axios кладёт detail бэкенда в response.data.detail
      const detail = (exc as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(detail ?? (exc instanceof Error ? exc.message : null) ?? 'Не удалось загрузить каталог. Попробуйте ещё раз.');
    } finally {
      if (mySeq === seq.current) setLoading(false);
    }
  }, [filters, sort, offset]);

  useEffect(() => {
    void load();
  }, [load]);

  const setSortSafe = (value: CatalogSort) => {
    setOffset(0);
    setSort(value);
  };
  const setFilterSafe = (patch: Filters) => {
    setOffset(0);
    setFilters((f) => ({ ...f, ...patch }));
  };

  return {
    items: data?.items ?? [],
    total: data?.total ?? 0,
    offset,
    loading,
    error,
    sort,
    filters,
    setSort: setSortSafe,
    setFilter: setFilterSafe,
    nextPage: () => setOffset((o) => o + PAGE_SIZE),
    prevPage: () => setOffset((o) => Math.max(0, o - PAGE_SIZE)),
    hasNext: data !== null && offset + PAGE_SIZE < data.total,
  };
};
