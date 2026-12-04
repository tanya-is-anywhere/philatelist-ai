import { type RecognizedStamp } from '../../../features/recognize';
import { AddToCollectionBtn } from '../../../features/manage-collection';
import { formatPrice } from '../../../shared/lib';
import styles from './SingleStampView.module.css';

interface SingleStampViewProps {
  stamp: RecognizedStamp;
  imageUrl: string;
}

export const SingleStampView = ({ stamp, imageUrl }: SingleStampViewProps) => {
  return (
    <div className={styles.container}>
      <div className={styles.imageSection}>
        <img src={imageUrl} alt={stamp.name ?? 'Марка'} className={styles.mainImage} />
      </div>

      <div className={styles.infoSection}>
        <h1 className={styles.name}>{stamp.name ?? 'Название определяется'}</h1>

        <div className={styles.meta}>
          {stamp.country && (
            <div className={styles.metaItem}>
              <span className={styles.label}>Страна:</span>
              <span className={styles.value}>{stamp.country}</span>
            </div>
          )}
          {stamp.year && (
            <div className={styles.metaItem}>
              <span className={styles.label}>Год:</span>
              <span className={styles.value}>{stamp.year}</span>
            </div>
          )}
        </div>

        <div className={styles.priceBlock}>
          <span className={styles.priceLabel}>Ориентировочная стоимость:</span>
          <span className={styles.priceValue}>{formatPrice(stamp.price)}</span>
        </div>

        <AddToCollectionBtn stampId={stamp.stamp_id} className={styles.saveBtn} />
      </div>
    </div>
  );
};
