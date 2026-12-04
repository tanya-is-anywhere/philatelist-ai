import { axiosInstance } from '../../../shared/api/axiosInstance';

/** Одна марка в ответе распознавания */
export interface RecognizedStamp {
  name: string;
  country: string;
  year: number | null;
  confidence: number;
  bbox_xywh?: number[]; // [x, y, width, height] — заполняется бэкендом
}

/** Ответ эндпоинта /api/v1/recognize */
export interface RecognizeResponse {
  stamps: RecognizedStamp[];
  image_url: string;
}

/**
 * Отправляет фото на распознавание.
 * @param file — файл изображения, выбранный пользователем
 * @returns данные распознавания: список марок и ссылка на загруженное изображение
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
