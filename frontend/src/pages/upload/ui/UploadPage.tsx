import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Dropzone } from '../../../features/upload';
import { useRecognize } from '../../../features/recognize';
import { Button } from '../../../shared/ui';
import styles from './UploadPage.module.css';

const API_ORIGIN = 'http://localhost:8000';

export const UploadPage = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const { isLoading, error, recognize } = useRecognize();
  const navigate = useNavigate();

//   const handleRecognize = async () => {
//     if (!selectedFile) return;
//
//     const result = await recognize(selectedFile);
//
//     if (result) {
//       navigate('/results', {
//         state: {
//           stamps: result.stamps,
//           imageUrl: `${API_ORIGIN}${result.image_url ?? ''}`,
//         },
//       });
//     }
//   };
     const handleRecognize = async () => {
       if (!selectedFile) return;

       const result = await recognize(selectedFile);

       if (result) {
         // TODO(TEMP): мок для проверки UI, удалить после подключения AI-модуля
         const stamps = result.stamps.length > 0
           ? result.stamps
           : [{
             bbox: [0, 0, 0, 0],
             confidence: 0.9,
             stamp_id: "847a28a4-f873-4869-a352-23a81ae803c7",
             name: 'Тестовая марка',
             country: 'СССР',
             year: 1978,
             price: 350,
           }];

         navigate('/results', {
           state: {
             stamps,
             imageUrl: `${API_ORIGIN}${result.image_url ?? ''}`,
           },
         });
       }
     };


  return (
    <div className={styles.container}>
      <h1 className={styles.heading}>Загрузите фото марок</h1>
      <p className={styles.subheading}>Наш ИИ найдет и оценит каждую марку</p>
      <div className={styles.content}>
        <Dropzone onFileSelect={(f) => { setSelectedFile(f); }} isLoading={isLoading} />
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
