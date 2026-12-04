/**
 * Форматирует цену для красивого отображения.
 * @param value — число или строка с ценой (может быть пустой или невалидной)
 * @param currency — символ валюты, по умолчанию ₽
 * @returns строка вида "12 500 ₽" или "—" для пустого значения
 */
export const formatPrice = (
  value: number | string | null | undefined,
  currency = '₽',
): string => {
  if (value === null || value === undefined || value === '') return '—';

  const num = typeof value === 'string' ? Number(value.replace(/\s/g, '').replace(',', '.')) : value;

  if (Number.isNaN(num)) return '—';

  // ru-RU даёт неразрывные пробелы между разрядами: 12 500
  const formatted = num.toLocaleString('ru-RU', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  });

  return `${formatted} ${currency}`;
};
