import { useState, useCallback } from 'react';
import { recognizeImage, type RecognizeResponse } from '../api/recognizeApi';
import { getErrorMessage } from '../../../shared/lib';

/**
 * Хук распознавания: инкапсулирует запрос к /api/v1/recognize
 * и состояние — данные, загрузка, ошибка.
 */
export const useRecognize = () => {
  const [data, setData] = useState<RecognizeResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const recognize = useCallback(async (file: File): Promise<RecognizeResponse | null> => {
    setIsLoading(true);
    setError('');

    try {
      const result = await recognizeImage(file);
      setData(result);
      return result; // возвращаем результат, чтобы страница могла сделать навигацию
    } catch (err) {
      setError(getErrorMessage(err));
      return null;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const reset = useCallback(() => {
    setData(null);
    setError('');
  }, []);

  return { data, isLoading, error, recognize, reset };
};
