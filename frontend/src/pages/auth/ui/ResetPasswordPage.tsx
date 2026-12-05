import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { authApi } from '../../../features/auth/api/authApi';
import styles from './ResetPasswordPage.module.css';

export const ResetPasswordPage = () => {
  const [searchParams] = useSearchParams();
  const resetToken = searchParams.get('token');

  // Этап 1: запрос письма
  const [email, setEmail] = useState('');
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Этап 2: новый пароль
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [done, setDone] = useState(false);

  const handleSubmitRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await authApi.requestPasswordReset(email);
      setSent(true);
    } catch {
      setError('Не удалось отправить письмо. Попробуйте ещё раз.');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitNewPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError('Пароль должен быть не короче 8 символов');
      return;
    }
    if (password !== confirm) {
      setError('Пароли не совпадают');
      return;
    }

    setLoading(true);
    try {
      await authApi.resetPassword(resetToken!, password);
      setDone(true);
    } catch {
      // Частый случай: ссылка устарела или уже использована
      setError('Ссылка недействительна или устарела. Запросите сброс заново.');
    } finally {
      setLoading(false);
    }
  };

  // Ссылка из письма открыла этап 2
  if (resetToken) {
    return (
      <div className={styles.container}>
        <h1 className={styles.title}>Новый пароль</h1>
        {done ? (
          <p className={styles.success}>
            Пароль обновлён. Теперь можно войти с новым паролем.
          </p>
        ) : (
          <form className={styles.form} onSubmit={handleSubmitNewPassword}>
            <input
              type="password"
              placeholder="Новый пароль"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={styles.input}
              required
            />
            <input
              type="password"
              placeholder="Повторите пароль"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              className={styles.input}
              required
            />
            {error && <p className={styles.error}>{error}</p>}
            <button type="submit" className={styles.submit} disabled={loading}>
              {loading ? 'Сохраняем...' : 'Сохранить пароль'}
            </button>
          </form>
        )}
      </div>
    );
  }

  // Этап 1: запрос сброса
  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Сброс пароля</h1>
      {sent ? (
        <p className={styles.success}>
          Если такой email зарегистрирован, письмо со ссылкой для сброса уже летит.
          Проверь почту — и папку «Спам» на всякий случай.
        </p>
      ) : (
        <form className={styles.form} onSubmit={handleSubmitRequest}>
          <p className={styles.hint}>
            Укажи email — пришлём ссылку для создания нового пароля.
          </p>
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={styles.input}
            required
          />
          {error && <p className={styles.error}>{error}</p>}
          <button type="submit" className={styles.submit} disabled={loading}>
            {loading ? 'Отправляем...' : 'Отправить ссылку'}
          </button>
        </form>
      )}
    </div>
  );
};