import { useState, useEffect, useCallback } from 'react';
import {
  getCollection,
  addToCollection,
  removeFromCollection,
  type CollectionItem,
} from '../api/collectionApi';
import { getErrorMessage } from '../../../shared/lib';

/**
 * Хук коллекции: загрузка списка, добавление и удаление.
 * addItem/removeItem обновляют список по ответу сервера — без оптимистичных
 * догадок: формат записи (uuid, added_at) приходит только с бэкенда.
 */
export const useCollection = () => {
  const [items, setItems] = useState<CollectionItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setIsLoading(true);
    setError('');
    try {
      setItems(await getCollection());
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const addItem = useCallback(async (stampId: string): Promise<CollectionItem | null> => {
    try {
      const item = await addToCollection(stampId);
      setItems((prev) => [item, ...prev]); // бэкенд отдаёт новые первыми
      return item;
    } catch (err) {
      setError(getErrorMessage(err)); // сюда попадёт и 409 «уже в коллекции»
      return null;
    }
  }, []);

  const removeItem = useCallback(async (collectionId: string): Promise<boolean> => {
    try {
      await removeFromCollection(collectionId);
      setItems((prev) => prev.filter((item) => item.id !== collectionId));
      return true;
    } catch (err) {
      setError(getErrorMessage(err));
      return false;
    }
  }, []);

  return { items, isLoading, error, reload: load, addItem, removeItem };
};
