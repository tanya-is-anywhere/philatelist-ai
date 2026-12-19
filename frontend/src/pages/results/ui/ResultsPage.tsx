import { useLocation, useNavigate } from 'react-router-dom';
import { ResultsPanel } from '../../../widgets/results-panel';
import { SingleStampView } from '../../../widgets/results-panel';
import { Button } from '../../../shared/ui';
import styles from './ResultsPage.module.css';

export const ResultsPage = () => {
  const location = useLocation();
  const navigate = useNavigate();

  const { stamps = [], imageUrl = '' } = location.state || {};

  if (!imageUrl) {
    return (
      <div className={`${styles.page} ${styles.empty}`}>
        <h2>Нет данных для отображения</h2>
        <Button onClick={() => navigate('/upload')} className={styles.actionBtn}>
          Перейти к загрузке
        </Button>
      </div>
    );
  }

  if (stamps.length === 0) {
    return (
      <div className={`${styles.page} ${styles.empty}`}>
        <h2>Марки не найдены</h2>
        <p className={styles.noResults}>
          Попробуйте загрузить более четкое фото.
        </p>
        <Button onClick={() => navigate('/upload')} className={styles.actionBtn}>
          Попробовать снова
        </Button>
      </div>
    );
  }

  const isSingle = stamps.length === 1;

  return (
    <div className={styles.page}>
      <h1 className={styles.heading}>Результаты распознавания</h1>
      {isSingle ? (
        <SingleStampView stamp={stamps[0]} imageUrl={imageUrl} />
      ) : (
        <ResultsPanel imageUrl={imageUrl} stamps={stamps} />
      )}
    </div>
  );
};