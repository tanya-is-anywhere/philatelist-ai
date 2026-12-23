import { useState } from 'react';
import { type RecognizedStamp, bboxToPercentRect, getFullImageUrl } from '../../../features/recognize';
import styles from './ImageWithBboxes.module.css';

interface ImageWithBboxesProps {
  imageUrl: string;
  stamps: RecognizedStamp[];
  selected: number | null;
  onSelect: (index: number) => void;
}

export const ImageWithBboxes = ({ imageUrl, stamps, selected, onSelect }: ImageWithBboxesProps) => {
  const [naturalSize, setNaturalSize] = useState<{ width: number; height: number } | null>(null);

  return (
    <div className={styles.container}>
      <img
        src={getFullImageUrl(imageUrl)}
        alt="Загруженное фото"
        className={styles.image}
        onLoad={(e) => {
          const img = e.currentTarget;
          setNaturalSize({ width: img.naturalWidth, height: img.naturalHeight });
        }}
      />
      {stamps.map((stamp, index) => {
        const rect = bboxToPercentRect(stamp, naturalSize);
        if (!rect) return null;

        return (
          <button
            key={index}
            className={selected === index ? styles.bboxSelected : styles.bbox}
            style={{
              left: `${rect.left}%`,
              top: `${rect.top}%`,
              width: `${rect.width}%`,
              height: `${rect.height}%`,
            }}
            onClick={() => onSelect(index)}
          >
            <span className={styles.bboxNumber}>{index + 1}</span>
          </button>
        );
      })}
    </div>
  );
};