import { type ReactNode } from 'react';
import { type Stamp } from '../model/types';
import { formatPrice } from '../../../shared/lib';
import styles from './StampCard.module.css';

interface StampCardProps {
  stamp: Stamp;
  index?: number;
  /** Слот для действий: страница вставляет сюда компоненты фич (кнопки, бейджи) */
  action?: ReactNode;
}

export const StampCard = ({ stamp, index, action }: StampCardProps) => {
  return (
    <div className={styles.card}>
      <div className={styles.header}>
        {index !== undefined && <span className={styles.number}>{index + 1}</span>}
        <h3 className={styles.name}>{stamp.name}</h3>
      </div>
      <div className={styles.details}>
        <span>{stamp.country ?? '—'}, {stamp.year ?? '—'}</span>
      </div>
      <div className={styles.price}>{formatPrice(stamp.price)}</div>
      {action && <div className={styles.action}>{action}</div>}
    </div>
  );
};