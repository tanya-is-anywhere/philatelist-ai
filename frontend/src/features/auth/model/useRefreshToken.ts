import { type AxiosError, type AxiosInstance, type InternalAxiosRequestConfig } from 'axios';
import { authApi } from '../api/authApi';
import { useAuthStore } from '../../../entities/user/model/store';

interface RetryConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

// Гарантия «одного refresh на волну 401»: параллельные запросы
// дожидаются одного и того же промиса
let refreshPromise: Promise<string> | null = null;

// Эндпоинты, где 401 не должен запускать обновление токена:
// на refresh — чтобы не зациклиться, на login/register — это обычная ошибка входа
const SKIP_RETRY = ['/api/v1/auth/refresh', '/api/v1/auth/login', '/api/v1/auth/register'];

/**
 * Обновляет пару токенов. Гарантирует один запрос на «волну» 401:
 * параллельные запросы дожидаются того же промиса, а не гонят каждый свой refresh.
 * Важно: бэкенд ротирует refresh-токен, поэтому сохраняем ОБА новых токена.
 */
export const refreshAccessToken = (): Promise<string> => {
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const { refreshToken, setTokens, logout } = useAuthStore.getState();
    if (!refreshToken) throw new Error('Нет refresh-токена');

    try {
      const { access_token, refresh_token } = await authApi.refresh(refreshToken);
      setTokens(access_token, refresh_token);
      return access_token;
    } catch (error) {
      // Refresh отклонён — сессия мертва, выходим из защищённого состояния
      logout();
      throw error;
    } finally {
      refreshPromise = null;
    }
  })();

  return refreshPromise;
};

/** Регистрирует перехватчики. Вызывается один раз из app-слоя */
export const setupAuthInterceptors = (instance: AxiosInstance) => {
  // Подставляем access-токен в каждый запрос
  instance.interceptors.request.use((config) => {
    const token = useAuthStore.getState().accessToken;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  // При 401 — обновляем токен и повторяем исходный запрос
  instance.interceptors.response.use(undefined, async (error: AxiosError) => {
    const config = error.config as RetryConfig | undefined;
    const status = error.response?.status;

    if (
      status !== 401 ||
      !config ||
      config._retry ||
      SKIP_RETRY.some((url) => config.url?.includes(url))
    ) {
      return Promise.reject(error);
    }

    config._retry = true;

    try {
      const token = await refreshAccessToken();
      config.headers.Authorization = `Bearer ${token}`;
      return instance(config); // повтор исходного запроса с новым токеном
    } catch {
      // Refresh не удался — редирект на вход, чтобы не висеть на мёртвой сессии
      if (window.location.pathname !== '/login') {
        window.location.assign('/login');
      }
      return Promise.reject(error);
    }
  });
};