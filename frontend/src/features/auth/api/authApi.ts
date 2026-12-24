import { axiosInstance } from '../../../shared/api/axiosInstance';

// Типы ответов бэкенда (см. backend/app/db/schemas.py)
export interface UserResponse {
  id: string;
  email: string;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: UserResponse;
}

export const authApi = {
  // Бэкенд отвечает UserResponse: только id и email, без токенов
  register: async (email: string, password: string): Promise<UserResponse> => {
    const { data } = await axiosInstance.post<UserResponse>('/api/v1/auth/register', {
      email,
      password,
    });
    return data;
  },

  // Бэкенд отвечает TokenResponse: пара токенов и объект user
  login: async (email: string, password: string): Promise<TokenResponse> => {
    const { data } = await axiosInstance.post<TokenResponse>('/api/v1/auth/login', {
      email,
      password,
      // TODO(captcha): согласовать с Викторией формат токена.
      // Схема UserLogin принимает captcha_token: string | null
      captcha_token: 'string',
    });
    return data;
  },

  // Ротация пары: старый refresh отзывается, приходит новая пара токенов
  refresh: async (refreshToken: string): Promise<TokenResponse> => {
    const { data } = await axiosInstance.post<TokenResponse>('/api/v1/auth/refresh', {
      refresh_token: refreshToken,
    });
    return data;
  },

  // Отзывает текущую refresh-сессию на бэкенде и чистит CSRF-cookie
  logout: async (refreshToken: string): Promise<void> => {
    await axiosInstance.post('/api/v1/auth/logout', { refresh_token: refreshToken });
  },

  requestPasswordReset: async (email: string): Promise<void> => {
    await axiosInstance.post('/api/v1/auth/password-reset', { email });
  },

  resetPassword: async (token: string, newPassword: string): Promise<void> => {
    await axiosInstance.post('/api/v1/auth/password-reset/confirm', {
      token,
      new_password: newPassword,
    });
  },
};
