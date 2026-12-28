import { useCatalog } from '../../../features/catalog';
import type { CatalogSort } from '../../../features/catalog';
import { Button, Icon, Spinner } from '../../../shared/ui';
import { CatalogFilters, toQueryFilters } from './CatalogFilters';
import styles from './CatalogPage.module.css';

const PAGE_SIZE = 24;

const SORT_OPTIONS = [
  { value: 'name', label: 'По названию (А–Я)' },
  { value: '-name', label: 'По названию (Я–А)' },
  { value: 'price', label: 'Цена: по возрастанию' },
  { value: '-price', label: 'Цена: по убыванию' },
  { value: 'year', label: 'Сначала старые' },
  { value: '-year', label: 'Сначала новые' },
] as const;

export const CatalogPage = () => {
  const {
    items,
    total,
    offset,
    loading,
    error,
    sort,
    setSort,
    setFilter,
    nextPage,
    prevPage,
    hasNext,
  } = useCatalog();

  return (
    <div className={styles.page}>
      <h1>Каталог марок</h1>

      <CatalogFilters onApply={(f) => setFilter(toQueryFilters(f))} />

      <div className={styles.sortRow}>
        <select value={sort} onChange={(e) => setSort(e.target.value as CatalogSort)}>
          {SORT_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
      </div>

      {loading && <Spinner />}

      {error && (
        <p className={styles.error} role="alert">
          {error}
        </p>
      )}

      {!loading && !error && (
        <>
          <p className={styles.total}>Найдено марок: {total}</p>

          {items.length === 0 ? (
            <p className={styles.empty}>Ничего не найдено. Измените фильтры или сбросьте их.</p>
          ) : (
            <div className={styles.grid}>
              {items.map((stamp) => (
                <div key={stamp.id} className={styles.card}>
                  {stamp.url ? (
                    <img src={stamp.url} alt={stamp.name} className={styles.stampImage} />
                  ) : (
                    <div className={styles.stampPlaceholder}>Нет фото</div>
                  )}
                  <h3 className={styles.cardTitle}>{stamp.name}</h3>
                  {stamp.country && (
                    <span className={styles.cardMeta}>
                      {stamp.country}
                      {stamp.year !== null ? `, ${stamp.year}` : ''}
                    </span>
                  )}
                  {stamp.price !== null && (
                    <strong className={styles.cardPrice}>{stamp.price} ₽</strong>
                  )}
                </div>
              ))}
            </div>
          )}

          <div className={styles.pagination}>
            <Button onClick={prevPage} disabled={offset === 0}>
              <Icon name="arrow_left" size={16} /> Назад
            </Button>
            <span>
              Стр. {Math.floor(offset / PAGE_SIZE) + 1} из{' '}
              {Math.max(1, Math.ceil(total / PAGE_SIZE))}
            </span>
            <Button onClick={nextPage} disabled={!hasNext}>
              Вперёд <Icon name="arrow_right" size={16} />
            </Button>
          </div>
        </>
      )}
    </div>
  );
};