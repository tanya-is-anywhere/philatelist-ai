import { axiosInstance } from '../../../shared/api/axiosInstance';

/** Компактные данные марки из каталога (StampSummary на бэкенде) */
export interface StampSummary {
  id: string; // uuid
  name: string;
  price: number | null;
  country: string | null;
  year: number | null;
  url: string | null;
}

/** Одна запись коллекции (CollectionResponse на бэкенде) */
export interface CollectionItem {
  id: string; // uuid записи коллекции — именно он нужен для DELETE
  stamp_id: string; // uuid марки в каталоге
  added_at: string; // ISO datetime, для отображения — formatDate()
  stamp: StampSummary;
}

/** GET /api/v1/collection — вся коллекция текущего пользователя */
export const getCollection = async (): Promise<CollectionItem[]> => {
  const response = await axiosInstance.get<CollectionItem[]>('/api/v1/collection');
  return response.data;
};

/**
 * POST /api/v1/collection — добавить марку по её id из каталога.
 * Бэкенд вернёт 409, если марка уже в коллекции —
 * getErrorMessage покажет текст «Stamp is already in your collection».
 */
export const addToCollection = async (stampId: string): Promise<CollectionItem> => {
  const response = await axiosInstance.post<CollectionItem>('/api/v1/collection', {
    stamp_id: stampId,
  });
  return response.data;
};

/** DELETE /api/v1/collection/{id} — id записи коллекции, НЕ марки! */
export const removeFromCollection = async (collectionId: string): Promise<void> => {
  await axiosInstance.delete(`/api/v1/collection/${collectionId}`);
};
