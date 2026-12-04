/** Марка каталога — зеркально бэкенд-модели Stamp (StampSummary в ответах API) */
export interface Stamp {
  id: string; // uuid
  name: string;
  price: number | null;
  country: string | null;
  year: number | null;
  url: string | null;
}
