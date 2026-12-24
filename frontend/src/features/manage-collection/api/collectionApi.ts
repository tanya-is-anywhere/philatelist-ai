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

/** Пагинированный ответ GET /api/v1/collection (CollectionListResponse) */
export interface CollectionListResponse {
  items: CollectionItem[];
  total: number;
  limit: number;
  offset: number;
}

/**
 * GET /api/v1/collection — вся коллекция текущего пользователя.
 * Бэкенд возвращает страницы {items, total, limit, offset}; собираем все страницы.
 */
export const getCollection = async (): Promise<CollectionItem[]> => {
  const limit = 100;
  let offset = 0;
  const items: CollectionItem[] = [];
  for (;;) {
    const { data } = await axiosInstance.get<CollectionListResponse>('/api/v1/collection', {
      params: { limit, offset, sort: '-added_at' },
    });
    items.push(...data.items);
    offset += data.items.length;
    if (!data.items.length || offset >= data.total) break;
  }
  return items;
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
