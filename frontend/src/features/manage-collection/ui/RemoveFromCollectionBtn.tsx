import { useState } from 'react';
import { removeFromCollection } from '../api/collectionApi';
import { getErrorMessage } from '../../../shared/lib';
import { Button } from '../../../shared/ui';
import styles from './RemoveFromCollectionBtn.module.css';

interface RemoveFromCollectionBtnProps {
  /** uuid записи коллекции — именно её удаляет DELETE */
  collectionId: string;
  /** Вызывается после успешного удаления, чтобы страница обновила список */
  onRemoved?: (collectionId: string) => void;
}

export const RemoveFromCollectionBtn = ({ collectionId, onRemoved }: RemoveFromCollectionBtnProps) => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleClick = async () => {
    setIsLoading(true);
    setError('');
    try {
      await removeFromCollection(collectionId);
      onRemoved?.(collectionId);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <Button isLoading={isLoading} onClick={handleClick}>
        {isLoading ? 'Удаляем...' : 'Убрать из коллекции'}
      </Button>
      {error && <p className={styles.error}>{error}</p>}
    </div>
  );
};