import { axiosInstance } from '../../../shared/api/axiosInstance';

/** Зеркало StampSummary на бэкенде */
export interface StampSummary {
  id: string;
  name: string;
  price: number | null;
  country: string | null;
  year: number | null;
  url: string | null;
}

/** Зеркало StampListResponse */
export interface CatalogListResponse {
  items: StampSummary[];
  total: number;
  limit: number;
  offset: number;
}

export type CatalogSort = 'name' | '-name' | 'price' | '-price' | 'year' | '-year';

/** Параметры GET /api/v1/stamps — сверены с app/api/v1/stamps.py */
export interface CatalogQuery {
  search?: string;
  country?: string;
  year?: number;
  year_from?: number;
  year_to?: number;
  min_price?: number;
  max_price?: number;
  sort: CatalogSort;
  limit: number;
  offset: number;
}

// Переключатель мока: VITE_CATALOG_MOCK=true в .env.local
const USE_MOCK = import.meta.env.VITE_CATALOG_MOCK === 'true';

export const getCatalogPage = async (query: CatalogQuery): Promise<CatalogListResponse> => {
  if (USE_MOCK) {
    const { getCatalogPageMock } = await import('../model/mockStamps');
    return getCatalogPageMock(query);
  }
  const { data } = await axiosInstance.get<CatalogListResponse>('/api/v1/stamps', {
    params: query, // axios сам отбрасывает undefined-параметры
  });
  return data;
};

/** GET /api/v1/stamps/{id} — карточка одной марки */
export const getStamp = async (stampId: string): Promise<StampSummary> => {
  const { data } = await axiosInstance.get<StampSummary>(`/api/v1/stamps/${stampId}`);
  return data;
};
