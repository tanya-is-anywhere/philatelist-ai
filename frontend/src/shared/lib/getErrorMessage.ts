import { isAxiosError } from 'axios';

/**
 * Достаёт человекочитаемое сообщение из любой ошибки.
 *
 * Приоритет источника сообщения:
 *  1. detail/message/message из ответа сервера (API обычно кладёт текст сюда)
 *  2. message самого Axios (например, "Network Error", "timeout of 5000ms exceeded")
 *  3. message у стандартного Error
 *  4. строка, если в catch прилетел не объект
 *  5. общий fallback — чтобы в UI никогда не оказалось "undefined"
 *
 * @param error — то, что словили в catch (тип unknown — TypeScript заставит
 *                нас явно вызвать эту функцию вместо доверия к error.message)
 */
export const getErrorMessage = (error: unknown): string => {
  // 1. Ошибка Axios: у неё есть response от сервера
  if (isAxiosError(error)) {
    const data = error.response?.data as
      | { detail?: unknown; message?: unknown; msg?: unknown }
      | string
      | undefined;

    // Внутри data текст может лежать в detail (FastAPI по умолчанию),
    // в message или msg — перебираем все популярные варианты
    if (typeof data === 'string' && data.length > 0) return data;
    if (typeof data?.detail === 'string' && data.detail.length > 0) return data.detail;
    if (typeof data?.message === 'string' && data.message.length > 0) return data.message;
    if (typeof data?.msg === 'string' && data.msg.length > 0) return data.msg;

    // Сервер не ответил или отдал пустой body: например, сеть отвалилась
    if (error.message) return error.message;
  }

  // 2. Обычный объект Error или строка
  if (error instanceof Error && error.message) return error.message;
  if (typeof error === 'string' && error.length > 0) return error;

  // 3. Fallback
  return 'Что-то пошло не так. Попробуйте ещё раз.';
};
