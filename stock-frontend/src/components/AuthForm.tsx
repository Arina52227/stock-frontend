import { useState } from 'react';
import { motion } from 'framer-motion';

const API_BASE_URL = 'http://127.0.0.1:8000';

type Mode = 'login' | 'register' | 'forgot' | 'reset';

type User = {
  id: number;
  full_name: string;
  username: string;
  email: string;
};

type AuthFormProps = {
  onAuthSuccess: (user: User) => void;
};

export default function AuthForm({ onAuthSuccess }: AuthFormProps) {
  const [mode, setMode] = useState<Mode>('login');

  const [fullName, setFullName] = useState('');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');

  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const [code, setCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmNewPassword, setConfirmNewPassword] = useState('');

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const clearMessages = () => {
    setMessage('');
    setError('');
  };

  const requestJson = async (url: string, body: object) => {
    const response = await fetch(`${API_BASE_URL}${url}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Ошибка запроса');
    }

    return data;
  };

  const handleLogin = async () => {
    try {
      setLoading(true);
      clearMessages();

      const data = await requestJson('/auth/login', {
        username,
        password,
      });

      localStorage.setItem('token', data.access_token);

      const meResponse = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${data.access_token}`,
        },
      });

      const user = await meResponse.json();

      if (!meResponse.ok) {
        throw new Error(user.detail || 'Ошибка получения пользователя');
      }

      onAuthSuccess(user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка входа');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    try {
      setLoading(true);
      clearMessages();

      await requestJson('/auth/register', {
        full_name: fullName,
        username,
        email,
        password,
        confirm_password: confirmPassword,
      });

      setMessage('Регистрация успешна. Теперь войдите в аккаунт.');
      setMode('login');
      setPassword('');
      setConfirmPassword('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка регистрации');
    } finally {
      setLoading(false);
    }
  };

  const handleRequestReset = async () => {
    try {
      setLoading(true);
      clearMessages();

      const data = await requestJson('/auth/request-password-reset', {
        email,
      });

      setMessage(data.message || 'Код отправлен на email');
      setMode('reset');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка отправки кода');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async () => {
    try {
      setLoading(true);
      clearMessages();

      const data = await requestJson('/auth/reset-password', {
        email,
        code,
        new_password: newPassword,
        confirm_new_password: confirmNewPassword,
      });

      setMessage(data.message || 'Пароль восстановлен');
      setMode('login');

      setCode('');
      setNewPassword('');
      setConfirmNewPassword('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка восстановления');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = () => {
    if (mode === 'login') handleLogin();
    if (mode === 'register') handleRegister();
    if (mode === 'forgot') handleRequestReset();
    if (mode === 'reset') handleResetPassword();
  };

  return (
    <div style={styles.page}>
      <motion.div
        style={styles.card}
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
      >
        <div style={styles.badge}>ML • Stock Analysis</div>

        <h1 style={styles.title}>
          {mode === 'login' && 'Вход в аккаунт'}
          {mode === 'register' && 'Регистрация'}
          {mode === 'forgot' && 'Восстановление пароля'}
          {mode === 'reset' && 'Сброс пароля'}
        </h1>

        <p style={styles.subtitle}>
          {mode === 'login' && 'Войдите, чтобы продолжить работу с аналитической системой.'}
          {mode === 'register' && 'Создайте аккаунт для доступа к инвестиционному анализу.'}
          {mode === 'forgot' && 'Введите email, чтобы получить код восстановления.'}
          {mode === 'reset' && 'Введите код из письма и новый пароль.'}
        </p>

        {mode === 'register' && (
          <input
            style={styles.input}
            placeholder="ФИО"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
          />
        )}

        {(mode === 'login' || mode === 'register') && (
          <input
            style={styles.input}
            placeholder="Логин"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
        )}

        {(mode === 'register' || mode === 'forgot' || mode === 'reset') && (
          <input
            style={styles.input}
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        )}

        {(mode === 'login' || mode === 'register') && (
          <input
            style={styles.input}
            placeholder="Пароль"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        )}

        {mode === 'register' && (
          <input
            style={styles.input}
            placeholder="Повторите пароль"
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
          />
        )}

        {mode === 'reset' && (
          <>
            <input
              style={styles.input}
              placeholder="Код из email"
              value={code}
              onChange={(e) => setCode(e.target.value)}
            />

            <input
              style={styles.input}
              placeholder="Новый пароль"
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />

            <input
              style={styles.input}
              placeholder="Повторите новый пароль"
              type="password"
              value={confirmNewPassword}
              onChange={(e) => setConfirmNewPassword(e.target.value)}
            />
          </>
        )}

        {error && <p style={styles.error}>{error}</p>}
        {message && <p style={styles.message}>{message}</p>}

        <motion.button
          style={styles.button}
          onClick={handleSubmit}
          disabled={loading}
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.96 }}
        >
          {loading
            ? 'Загрузка...'
            : mode === 'login'
            ? 'Войти'
            : mode === 'register'
            ? 'Зарегистрироваться'
            : mode === 'forgot'
            ? 'Получить код'
            : 'Сбросить пароль'}
        </motion.button>

        <div style={styles.links}>
          {mode !== 'login' && (
            <button style={styles.link} onClick={() => setMode('login')}>
              Войти
            </button>
          )}

          {mode !== 'register' && (
            <button style={styles.link} onClick={() => setMode('register')}>
              Регистрация
            </button>
          )}

          {mode !== 'forgot' && mode !== 'reset' && (
            <button style={styles.link} onClick={() => setMode('forgot')}>
              Забыли пароль?
            </button>
          )}
        </div>
      </motion.div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  page: {
    minHeight: '100vh',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    padding: '32px',
    background: 'linear-gradient(135deg, #0f172a 0%, #111827 45%, #1e293b 100%)',
    fontFamily: 'Arial, sans-serif',
  },
  card: {
    width: '100%',
    maxWidth: '460px',
    padding: '34px',
    borderRadius: '28px',
    background: '#ffffff12',
    border: '1px solid #ffffff1f',
    color: 'white',
    boxShadow: '0 20px 60px #00000066',
    textAlign: 'center',
  },
  badge: {
    display: 'inline-block',
    marginBottom: '18px',
    padding: '8px 14px',
    borderRadius: '999px',
    background: '#3b82f62e',
    border: '1px solid #60a5fa59',
    fontSize: '14px',
  },
  title: {
    margin: '0 0 10px 0',
    fontSize: '32px',
  },
  subtitle: {
    margin: '0 0 24px 0',
    color: '#cbd5e1',
    lineHeight: 1.5,
  },
  input: {
    width: '100%',
    height: '52px',
    marginBottom: '12px',
    padding: '0 16px',
    borderRadius: '16px',
    border: '1px solid #ffffff14',
    background: '#ffffff14',
    color: 'white',
    outline: 'none',
    fontSize: '15px',
    boxSizing: 'border-box',
  },
  button: {
    width: '100%',
    height: '52px',
    marginTop: '8px',
    borderRadius: '16px',
    border: 'none',
    cursor: 'pointer',
    background: 'linear-gradient(135deg, #2563eb, #3b82f6)',
    color: 'white',
    fontSize: '16px',
    fontWeight: 800,
    boxShadow: '0 10px 24px #2563eb55',
  },
  links: {
    marginTop: '18px',
    display: 'flex',
    justifyContent: 'center',
    gap: '14px',
    flexWrap: 'wrap',
  },
  link: {
    border: 'none',
    background: 'transparent',
    color: '#93c5fd',
    cursor: 'pointer',
    fontWeight: 700,
  },
  error: {
    color: '#f87171',
    margin: '8px 0',
  },
  message: {
    color: '#4ade80',
    margin: '8px 0',
  },
};