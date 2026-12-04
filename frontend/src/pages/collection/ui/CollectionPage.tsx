import { StampCard } from '../../../entities/stamp/ui/StampCard';
import { useCollection, RemoveFromCollectionBtn } from '../../../features/manage-collection';
import { CollectionStats } from '../../../widgets/collection-stats/ui/CollectionStats';
import { Button } from '../../../shared/ui';
import styles from './CollectionPage.module.css';

export const CollectionPage = () => {
  const { items, isLoading, error, reload, removeLocal } = useCollection();

  if (isLoading) {
    return (
      <div className={styles.page}>
        <h1 className={styles.heading}>Моя коллекция</h1>
        <p className={styles.subheading}>Загружаем марки...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className={styles.page}>
        <h1 className={styles.heading}>Моя коллекция</h1>
        <p className={styles.subheading} style={{ color: '#E05A4E' }}>{error}</p>
        <Button onClick={reload}>Попробовать снова</Button>
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.heading}>Моя коллекция</h1>
          <p className={styles.subheading}>Все ваши сохраненные марки</p>
        </div>
      </div>

      <CollectionStats items={items} />

      {items.length === 0 ? (
        <p className={styles.subheading}>
          Коллекция пока пуста — распознайте марку и добавьте её в коллекцию.
        </p>
      ) : (
        <div className={styles.grid}>
          {items.map((item, index) => (
            <StampCard
              key={item.id}
              stamp={item.stamp}
              index={index}
              action={
                <RemoveFromCollectionBtn
                  collectionId={item.id}
                  onRemoved={removeLocal}
                />
              }
            />
          ))}
        </div>
      )}
    </div>
  );
};
