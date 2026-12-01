import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Dropzone } from '../../../features/upload/ui/Dropzone';
import { Button } from '../../../shared/ui';
import { axiosInstance } from '../../../shared/api/axiosInstance';
import styles from './UploadPage.module.css';

export const UploadPage = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleRecognize = async () => {
    if (!selectedFile) return;
    setIsLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axiosInstance.post('/api/v1/recognize', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      navigate('/results', {
        state: {
          stamps: response.data.stamps,
          imageUrl: `http://localhost:8000${response.data.image_url}`
        }
      });
    } catch (err: any) {
      console.error(err);
      setError('Ошибка при загрузке. Проверьте, что бэкенд запущен.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <h1 className={styles.heading}>Загрузите фото марок</h1>
      <p className={styles.subheading}>Наш ИИ найдет и оценит каждую марку</p>
      <div className={styles.content}>
        <Dropzone onFileSelect={(f) => { setSelectedFile(f); setError(''); }} isLoading={isLoading} />
        {error && <p style={{ color: '#E05A4E', textAlign: 'center' }}>{error}</p>}
        {selectedFile && (
          <div className={styles.actions}>
            <Button onClick={handleRecognize} isLoading={isLoading} className={styles.recognizeBtn}>
              {isLoading ? 'Распознаем...' : 'Распознать марки'}
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};