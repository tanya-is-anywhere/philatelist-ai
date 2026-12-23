import { axiosInstance, API_URL } from '../../../shared/api/axiosInstance';

export const getFullImageUrl = (url: string): string =>
  url.startsWith('http') ? url : `${API_URL}${url}`;

/** Одна марка в ответе распознавания — зеркалит RecognizedStamp бэкенда */
export interface RecognizedStamp {
  bbox: number[]; // [x1, y1, x2, y2] — 4 обязательных числа
  bbox_xywh?: number[] | null; // [x, y, width, height] — опционально
  confidence: number; // 0..1
  stamp_id?: string | null; // uuid марки в каталоге, если найдена
  name?: string | null;
  price?: number | null;
  country?: string | null;
  year?: number | null;
}

/** Ответ эндпоинта POST /api/v1/recognize */
export interface RecognizeResponse {
  stamps: RecognizedStamp[];
  message?: string | null; // пояснение бэкенда, если марок не нашлось
  image_url?: string | null; // путь к загруженному фото: /uploads/xxx.jpg
}

/**
 * Отправляет фото на распознавание.
 * @param file — файл изображения, выбранный пользователем
 * @returns данные распознавания: список марок и путь к загруженному изображению
 */
export const recognizeImage = async (file: File): Promise<RecognizeResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await axiosInstance.post<RecognizeResponse>(
    '/api/v1/recognize',
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  );

  return response.data;
};
