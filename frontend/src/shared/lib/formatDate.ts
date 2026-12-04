/**
 * Форматирует дату для отображения.
 * @param value — строка ISO ("2026-12-04T12:53:00Z"), Date или число-таймстамп
 * @param style — "short" → "04.12.2026", "full" → "4 декабря 2026"
 */
export const formatDate = (
  value: string | number | Date | null | undefined,
  style: 'short' | 'full' = 'short',
): string => {
  if (value === null || value === undefined || value === '') return '—';

  const date = value instanceof Date ? value : new Date(value);

  if (Number.isNaN(date.getTime())) return '—';

  if (style === 'full') {
    return date.toLocaleDateString('ru-RU', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
    });
  }

  const dd = String(date.getDate()).padStart(2, '0');
  const mm = String(date.getMonth() + 1).padStart(2, '0');
  return `${dd}.${mm}.${date.getFullYear()}`;
};
