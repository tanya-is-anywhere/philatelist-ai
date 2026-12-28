import { useState } from 'react';
import type { CatalogQuery } from '../../../features/catalog';
import { Button, Input } from '../../../shared/ui';
import styles from './CatalogFilters.module.css';

export interface FiltersState {
  search: string;
  country: string;
  yearFrom: string;
  yearTo: string;
  minPrice: string;
  maxPrice: string;
}

export const EMPTY_FILTERS: FiltersState = {
  search: '',
  country: '',
  yearFrom: '',
  yearTo: '',
  minPrice: '',
  maxPrice: '',
};

/** Пустые строки → undefined, запятая в цене → точка (не отправляем пустоту) */
export const toQueryFilters = (
  state: FiltersState,
): Omit<CatalogQuery, 'limit' | 'offset' | 'sort'> => {
  const num = (value: string): number | undefined => {
    if (value.trim() === '') return undefined;
    const parsed = Number(value.replace(',', '.'));
    return Number.isFinite(parsed) ? parsed : undefined;
  };
  const year = (value: string): number | undefined => {
    if (value.trim() === '') return undefined;
    const parsed = parseInt(value, 10);
    return Number.isFinite(parsed) ? parsed : undefined;
  };
  const search = state.search.trim();
  return {
    search: search === '' ? undefined : search,
    country: state.country.trim() || undefined,
    year_from: year(state.yearFrom),
    year_to: year(state.yearTo),
    min_price: num(state.minPrice),
    max_price: num(state.maxPrice),
  };
};

interface CatalogFiltersProps {
  onApply: (filters: Omit<CatalogQuery, 'limit' | 'offset' | 'sort'>) => void;
}

export const CatalogFilters = ({ onApply }: CatalogFiltersProps) => {
  const [draft, setDraft] = useState<FiltersState>(EMPTY_FILTERS);

  const patch = (key: keyof FiltersState) => (value: string) =>
    setDraft((d) => ({ ...d, [key]: value }));

  return (
    <div className={styles.toolbar}>
      <Input
        compact
        icon="search"
        placeholder="Поиск по названию или стране"
        value={draft.search}
        onChange={(e) => patch('search')(e.target.value)}
      />
      <Input
        compact
        placeholder="Страна"
        value={draft.country}
        onChange={(e) => patch('country')(e.target.value)}
      />
      <Input
        compact
        type="number"
        placeholder="Год с"
        value={draft.yearFrom}
        onChange={(e) => patch('yearFrom')(e.target.value)}
      />
      <Input
        compact
        type="number"
        placeholder="Год до"
        value={draft.yearTo}
        onChange={(e) => patch('yearTo')(e.target.value)}
      />
      <Input
        compact
        type="number"
        placeholder="Цена от"
        value={draft.minPrice}
        onChange={(e) => patch('minPrice')(e.target.value)}
      />
      <Input
        compact
        type="number"
        placeholder="Цена до"
        value={draft.maxPrice}
        onChange={(e) => patch('maxPrice')(e.target.value)}
      />
      <Button onClick={() => onApply(toQueryFilters(draft))}>Применить</Button>
      <Button
        variant="secondary"
        onClick={() => {
          setDraft(EMPTY_FILTERS);
          onApply({});
        }}
      >
        Сбросить
      </Button>
    </div>
  );
};