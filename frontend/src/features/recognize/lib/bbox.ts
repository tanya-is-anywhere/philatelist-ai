import type { RecognizedStamp } from '../api/recognizeApi';

export interface BoxRect {
  left: number;
  top: number;
  width: number;
  height: number;
}

/**
 * Приводит рамку распознанной марки к процентам относительно размеров фото.
 *
 * TODO(CONFIRM): единицы координат бэкенда не подтверждены — сверить с Артёмом.
 * Принято пока: значения 0..1 — нормализованные доли, значения >1 — пиксели
 * относительно исходного размера фото. Если бэкенд отдаёт проценты,
 * правится только эта функция.
 */
export const bboxToPercentRect = (
  stamp: RecognizedStamp,
  imageSize: { width: number; height: number } | null,
): BoxRect | null => {
  // bbox_xywh уже [x, y, w, h]; из bbox [x1, y1, x2, y2] вычисляем w и h
  const [x, y, w, h] = stamp.bbox_xywh ?? [
    stamp.bbox[0],
    stamp.bbox[1],
    stamp.bbox[2] - stamp.bbox[0],
    stamp.bbox[3] - stamp.bbox[1],
  ];

  const maxValue = Math.max(x, y, x + w, y + h);

  // Нормализованные доли 0..1 → сразу в проценты
  if (maxValue <= 1) {
    return { left: x * 100, top: y * 100, width: w * 100, height: h * 100 };
  }

  // Пиксели → делим на реальный размер фото
  if (imageSize && imageSize.width > 0 && imageSize.height > 0) {
    return {
      left: (x / imageSize.width) * 100,
      top: (y / imageSize.height) * 100,
      width: (w / imageSize.width) * 100,
      height: (h / imageSize.height) * 100,
    };
  }

  // Размер фото ещё не известен (img не догрузился) — рамку рисовать рано
  return null;
};
