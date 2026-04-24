import { motion } from 'framer-motion';
import SearchForm from './components/SearchForm';
import CompareStocks from './components/CompareStocks';
import TopStocks from './components/TopStocks';

function App() {
  return (
    <div style={styles.page}>
      <motion.div
        style={styles.card}
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        whileHover={{ scale: 1.01 }}
      >
        <div style={styles.badge}>ML • Stock Analysis</div>

        <h1 style={styles.title}>
  Оценка инвестиционной привлекательности
  <br />
</h1>

        <p style={styles.subtitle}>
          Введите тикер компании, чтобы получить предварительный анализ,
          прогноз и ключевые финансовые показатели.
        </p>

        <SearchForm />

        <TopStocks />

        <CompareStocks />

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
    background:
      'linear-gradient(135deg, #0f172a 0%, #111827 45%, #1e293b 100%)',
    fontFamily: 'Arial, sans-serif',
  },

  card: {
    width: '100%',
    maxWidth: '980px',
    background: '#ffffff12',
    border: '1px solid #ffffff1f',
    borderRadius: '32px',
    padding: '42px 40px',
    color: '#ffffff',
    boxShadow:
      '0 20px 60px rgba(0,0,0,0.4), inset 0 0 0.5px rgba(255,255,255,0.3)',
    backdropFilter: 'blur(16px)',
    textAlign: 'center',
  },

  badge: {
    display: 'inline-block',
    marginBottom: '20px',
    padding: '8px 14px',
    borderRadius: '999px',
    background: '#3b82f62e',
    border: '1px solid #60a5fa59',
    fontSize: '14px',
  },

  title: {
  margin: '0 auto 12px auto',
  maxWidth: '720px',
  fontSize: '38px',
  lineHeight: 1.2,
  fontWeight: 700,
  letterSpacing: '-0.02em',
},
titleAccent: {
  color: '#60a5fa',
  fontWeight: 800,
},

  subtitle: {
  margin: '0 auto 28px auto',
  maxWidth: '560px',
  fontSize: '15px',
  lineHeight: 1.5,
  color: '#94a3b8',
},

  features: {
    marginTop: '36px',
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
    gap: '16px',
  },

  featureCard: {
    background: '#ffffff10',
    border: '1px solid #ffffff14',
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