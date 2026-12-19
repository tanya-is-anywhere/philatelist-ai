import { useState } from 'react';
import { addToCollection } from '../api/collectionApi';
import { getErrorMessage } from '../../../shared/lib';
import { Button } from '../../../shared/ui';
import styles from './AddToCollectionBtn.module.css';

interface AddToCollectionBtnProps {
  /** uuid марки из каталога. null/undefined — марка не найдена в каталоге */
  stampId?: string | null;
  /** Вызывается после успешного добавления (родитель может показать тост) */
  onAdded?: () => void;
  className?: string;
}

/**
 * Кнопка «В коллекцию»: отправляет POST /api/v1/collection с stamp_id.
 * Пока марка не найдена в каталоге (нет stamp_id) — заблокирована.
 */
export const AddToCollectionBtn = ({ stampId, onAdded, className }: AddToCollectionBtnProps) => {
  const [isAdded, setIsAdded] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleClick = async () => {
    if (!stampId) return;
    setIsLoading(true);
    setError('');

    try {
      await addToCollection(stampId);
      setIsAdded(true);
      onAdded?.();
    } catch (err) {
      // 409 «Stamp is already in your collection» — не поломка: считаем успехом
      const message = getErrorMessage(err);
      if (message.toLowerCase().includes('already')) {
        setIsAdded(true);
      } else {
        setError(message);
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.wrapper}>
      <Button
          onClick={handleClick}
          disabled={!stampId || isLoading || isAdded}
          className={isAdded ? styles.added : ''}
        >
          {isAdded ? '✓ В коллекции' : isLoading ? 'Добавляем...' : 'В коллекцию'}
      </Button>
      {error && <p className={styles.error}>{error}</p>}
    </div>
  );
};
