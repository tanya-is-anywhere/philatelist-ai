import { useCallback } from 'react';
import { authApi } from '../api/authApi';
import { useAuthStore } from '../../../entities/user';

export const useAuth = () => {
  const setAuth = useAuthStore((s) => s.setAuth);
  const logout = useAuthStore((s) => s.logout);

  const login = useCallback(
    async (email: string, password: string) => {
      const tokens = await authApi.login(email, password);
      // ID уточним позже через /users/me — Viktorija возвращает user в /login (TODO)
      setAuth({ id: 'temp-id', email }, tokens.access_token, tokens.refresh_token);
    },
    [setAuth],
  );

  return { login, logout };
};