import { useState } from 'react';
import { type RecognizedStamp } from '../../../features/recognize';
import { ImageWithBboxes } from './ImageWithBboxes';
import { SingleStampView } from './SingleStampView';
import { Modal } from '../../../shared/ui';
import { formatPrice } from '../../../shared/lib';
import styles from './ResultsPanel.module.css';

interface ResultsPanelProps {
  imageUrl: string;
  stamps: RecognizedStamp[];
}

export const ResultsPanel = ({ imageUrl, stamps }: ResultsPanelProps) => {
  const [selected, setSelected] = useState<number | null>(null);
  const hasPrices = stamps.some((stamp) => stamp.price != null);
  const totalPrice = stamps.reduce((sum, stamp) => sum + (stamp.price ?? 0), 0);

  return (
    <div className={styles.panel}>
      <div className={styles.left}>
        <ImageWithBboxes
          imageUrl={imageUrl}
          stamps={stamps}
          selected={selected}
          onSelect={setSelected}
        />
      </div>

      <div className={styles.right}>
        <div className={styles.summary}>
          <h2>Найдено марок: {stamps.length}</h2>
          <div className={styles.total}>
            <span>Общая стоимость:</span>
            <strong>{hasPrices ? formatPrice(totalPrice) : '—'}</strong>
          </div>
        </div>

        <div className={styles.list}>
          {stamps.map((stamp, index) => (
            <button
              key={index}
              className={selected === index ? `${styles.item} ${styles.itemSelected}` : styles.item}
              onClick={() => setSelected(index)}
            >
              <span className={styles.itemNumber}>{index + 1}</span>
              <span className={styles.itemName}>{stamp.name ?? 'Название определяется'}</span>
              <span className={styles.itemPrice}>{formatPrice(stamp.price)}</span>
            </button>
          ))}
        </div>
      </div>

      <Modal isOpen={selected !== null} onClose={() => setSelected(null)}>
        {selected !== null && stamps[selected] && (
          <SingleStampView stamp={stamps[selected]} imageUrl={imageUrl} />
        )}
      </Modal>
    </div>
  );
};