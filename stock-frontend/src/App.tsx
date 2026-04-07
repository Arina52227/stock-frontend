import SearchForm from './components/SearchForm';

function App() {
  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div style={styles.badge}>ML • Stock Analysis</div>

        <h1 style={styles.title}>
          Оценка инвестиционной привлекательности акций
        </h1>

        <p style={styles.subtitle}>
          Введите тикер компании, чтобы получить предварительный анализ,
          прогноз и ключевые финансовые показатели.
        </p>

        <SearchForm />

        <div style={styles.features}>
          <div style={styles.featureCard}>
            <h3 style={styles.featureTitle}>Быстрый анализ</h3>
            <p style={styles.featureText}>
              Получение оценки по введённому тикеру
            </p>
          </div>

          <div style={styles.featureCard}>
            <h3 style={styles.featureTitle}>Финансовые метрики</h3>
            <p style={styles.featureText}>
              Отображение P/E, ROE, EPS и других показателей
            </p>
          </div>

          <div style={styles.featureCard}>
            <h3 style={styles.featureTitle}>Наглядный интерфейс</h3>
            <p style={styles.featureText}>
              Удобная визуализация результатов анализа
            </p>
          </div>
        </div>
      </div>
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
    background:
      'linear-gradient(135deg, #0f172a 0%, #111827 45%, #1e293b 100%)',
    fontFamily: 'Arial, sans-serif',
  },
  card: {
    width: '100%',
    maxWidth: '1100px',
    background: 'rgba(255,255,255,0.08)',
    border: '1px solid rgba(255,255,255,0.12)',
    borderRadius: '28px',
    padding: '48px 36px',
    color: '#ffffff',
    boxShadow: '0 20px 60px rgba(0,0,0,0.35)',
    backdropFilter: 'blur(12px)',
    textAlign: 'center',
  },
  badge: {
    display: 'inline-block',
    marginBottom: '20px',
    padding: '8px 14px',
    borderRadius: '999px',
    background: 'rgba(59,130,246,0.18)',
    border: '1px solid rgba(96,165,250,0.35)',
    fontSize: '14px',
  },
  title: {
    margin: '0 0 16px 0',
    fontSize: '48px',
    lineHeight: 1.15,
  },
  subtitle: {
    margin: '0 auto 32px auto',
    maxWidth: '760px',
    fontSize: '18px',
    lineHeight: 1.6,
    color: '#cbd5e1',
  },
  features: {
    marginTop: '36px',
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
    gap: '16px',
  },
  featureCard: {
    background: 'rgba(255,255,255,0.06)',
    border: '1px solid rgba(255,255,255,0.08)',
    borderRadius: '20px',
    padding: '22px',
    textAlign: 'center',
  },
  featureTitle: {
    margin: '0 0 10px 0',
    fontSize: '20px',
  },
  featureText: {
    margin: 0,
    color: '#cbd5e1',
    lineHeight: 1.5,
  },
};

export default App;