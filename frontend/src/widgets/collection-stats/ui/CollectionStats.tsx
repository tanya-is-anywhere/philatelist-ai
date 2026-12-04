import { type CollectionItem } from '../../../features/manage-collection';
import { formatPrice } from '../../../shared/lib';
import styles from './CollectionStats.module.css';

interface CollectionStatsProps {
  items: CollectionItem[];
}

/** Сводка по коллекции: количество марок, общая стоимость, средняя цена */
export const CollectionStats = ({ items }: CollectionStatsProps) => {
  const count = items.length;
  const totalPrice = items.reduce((sum, item) => sum + (item.stamp.price ?? 0), 0);
  const avgPrice = count > 0 ? totalPrice / count : 0;

  return (
    <div className={styles.grid}>
      <div className={styles.card}>
        <span className={styles.label}>Всего марок</span>
        <span className={styles.value}>{count}</span>
      </div>
      <div className={styles.card}>
        <span className={styles.label}>Общая стоимость</span>
        <span className={styles.value}>{formatPrice(totalPrice)}</span>
      </div>
      <div className={styles.card}>
        <span className={styles.label}>Средняя цена</span>
        <span className={styles.value}>{formatPrice(Math.round(avgPrice))}</span>
      </div>
    </div>
  );
};
