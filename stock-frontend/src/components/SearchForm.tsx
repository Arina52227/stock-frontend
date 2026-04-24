import { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import PriceChart from './PriceChart';

type Recommendation = 'BUY' | 'HOLD' | 'SELL';

type StockData = {
  companyName: string;
  score: number;
  recommendation: Recommendation;
  pe: number;
  roe: number;
  eps: number;
  reasons: string[];
};

const stockDatabase: Record<string, StockData> = {
  AAPL: {
    companyName: 'Apple Inc.',
    score: 8.2,
    recommendation: 'BUY',
    pe: 28.4,
    roe: 35.1,
    eps: 6.13,
    reasons: [
      'Высокий показатель ROE',
      'Стабильный рост прибыли',
      'Низкая волатильность',
      'Положительный прогноз модели',
    ],
  },
  TSLA: {
    companyName: 'Tesla, Inc.',
    score: 6.4,
    recommendation: 'HOLD',
    pe: 62.8,
    roe: 19.7,
    eps: 3.12,
    reasons: [
      'Высокий потенциал роста',
      'Повышенная волатильность',
      'Нейтральная оценка модели',
      'Требуется дополнительный анализ',
    ],
  },
  META: {
    companyName: 'Meta Platforms, Inc.',
    score: 5.1,
    recommendation: 'SELL',
    pe: 34.2,
    roe: 17.4,
    eps: 4.08,
    reasons: [
      'Средняя рентабельность',
      'Повышенные рыночные риски',
      'Слабее прогноз модели',
      'Привлекательность ниже средней',
    ],
  },
  MSFT: {
    companyName: 'Microsoft Corporation',
    score: 8.7,
    recommendation: 'BUY',
    pe: 31.1,
    roe: 38.2,
    eps: 9.14,
    reasons: [
      'Сильные финансовые показатели',
      'Высокая устойчивость бизнеса',
      'Рост выручки',
      'Позитивная оценка модели',
    ],
  },
};

export default function SearchForm() {
  const [ticker, setTicker] = useState('');
  const [currentData, setCurrentData] = useState<StockData | null>(null);

  const handleAnalyze = () => {
    const normalizedTicker = ticker.trim().toUpperCase();

    if (!normalizedTicker) {
      alert('Введите тикер акции');
      return;
    }

    const data = stockDatabase[normalizedTicker] ?? {
      companyName: `${normalizedTicker} Corp.`,
      score: 6.0,
      recommendation: 'HOLD' as Recommendation,
      pe: 20,
      roe: 15,
      eps: 2.5,
      reasons: [
        'Используются демонстрационные данные',
        'Нет точных данных для этого тикера',
        'Нейтральная оценка',
      ],
    };

    setTicker(normalizedTicker);
    setCurrentData(data);
  };

  const getColor = (rec: Recommendation) => {
    if (rec === 'BUY') return '#22c55e';
    if (rec === 'SELL') return '#ef4444';
    return '#eab308';
  };

  const getRiskPercent = (rec: Recommendation) => {
    if (rec === 'BUY') return '28%';
    if (rec === 'SELL') return '76%';
    return '52%';
  };

  const getRiskLabel = (rec: Recommendation) => {
    if (rec === 'BUY') return 'Низкий риск';
    if (rec === 'SELL') return 'Высокий риск';
    return 'Средний риск';
  };

  return (
    <div style={styles.container}>
      <div style={styles.wrapper}>
        <div style={styles.inputWrapper}>
          <span style={styles.icon}>📈</span>

          <input
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="Введите тикер: AAPL, TSLA, META, MSFT"
            style={styles.input}
          />
        </div>

        <motion.button
          onClick={handleAnalyze}
          style={styles.button}
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.96 }}
        >
          Анализировать
        </motion.button>
      </div>

      <AnimatePresence mode="wait">
        {currentData && (
          <motion.div
  key={`${ticker}-${currentData.recommendation}`}
  initial={{ opacity: 0, y: 40, scale: 0.98 }}
  animate={{ opacity: 1, y: 0, scale: 1 }}
  exit={{ opacity: 0, y: -30, scale: 0.98 }}
  transition={{ duration: 0.45 }}
>
            <div style={styles.signalCard}>
              <div>
                <p style={styles.signalLabel}>Model Signal</p>
                <h3 style={styles.signalTitle}>
                  {currentData.recommendation === 'BUY'
                    ? 'STRONG BUY'
                    : currentData.recommendation === 'SELL'
                    ? 'STRONG SELL'
                    : 'HOLD'}
                </h3>
              </div>

              <div
                style={{
                  ...styles.signalScore,
                  color: getColor(currentData.recommendation),
                }}
              >
                {Math.round(currentData.score * 10)}%
              </div>
            </div>

            <PriceChart
              ticker={ticker}
              recommendation={currentData.recommendation}
            />

            <div style={styles.riskCard}>
              <div style={styles.riskHeader}>
                <h3 style={styles.riskTitle}>Оценка риска</h3>

                <span
                  style={{
                    ...styles.riskBadge,
                    color: getColor(currentData.recommendation),
                    backgroundColor:
                      currentData.recommendation === 'BUY'
                        ? '#22c55e22'
                        : currentData.recommendation === 'SELL'
                        ? '#ef444422'
                        : '#eab30822',
                  }}
                >
                  {getRiskLabel(currentData.recommendation)}
                </span>
              </div>

              <div
                style={{
                  ...styles.riskPercent,
                  color: getColor(currentData.recommendation),
                }}
              >
                {getRiskPercent(currentData.recommendation)}
              </div>

              <div style={styles.riskBar}>
                <motion.div
  style={{
    ...styles.riskFill,
    backgroundColor: getColor(currentData.recommendation),
  }}
  initial={{ width: 0 }}
  animate={{
  width: getRiskPercent(currentData.recommendation),
  boxShadow:
    currentData.recommendation === 'SELL'
      ? '0 0 12px #ef4444'
      : 'none',
}}
  transition={{ duration: 0.8, ease: 'easeOut' }}
/>
              </div>

              <p style={styles.riskText}>
                Модель оценивает риск на основе финансовых метрик, рекомендации и динамики цены.
              </p>
            </div>

            <div style={styles.explanation}>
              <h3 style={styles.explanationTitle}>
                Почему модель дала такую оценку
              </h3>

              <ul style={styles.list}>
                {currentData.reasons.map((reason) => (
                  <li key={reason}>{reason}</li>
                ))}
              </ul>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    width: '100%',
    maxWidth: '900px',
    margin: '0 auto',
  },
  wrapper: {
    display: 'grid',
    gridTemplateColumns: '1fr auto',
    gap: '14px',
    alignItems: 'center',
  },
  inputWrapper: {
    height: '58px',
    display: 'flex',
    alignItems: 'center',
    padding: '0 18px',
    borderRadius: '18px',
    backgroundColor: '#ffffff14',
    border: '1px solid #ffffff14',
  },
  icon: {
    marginRight: '10px',
  },
  input: {
    flex: 1,
    border: 'none',
    outline: 'none',
    background: 'transparent',
    color: 'white',
    fontSize: '16px',
  },
  button: {
    height: '58px',
    padding: '0 28px',
    borderRadius: '18px',
    border: 'none',
    cursor: 'pointer',
    backgroundColor: '#2563eb',
    color: 'white',
    fontSize: '16px',
    fontWeight: 800,
    boxShadow: '0 10px 24px #2563eb55',
  },
  signalCard: {
    marginTop: '20px',
    padding: '20px',
    borderRadius: '16px',
    background: '#020617',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    color: 'white',
  },
  signalLabel: {
    margin: '0 0 6px 0',
    color: '#94a3b8',
    fontSize: '13px',
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
  },
  signalTitle: {
    margin: 0,
    fontSize: '24px',
  },
  signalScore: {
    fontSize: '34px',
    fontWeight: 800,
  },
  riskCard: {
    marginTop: '20px',
    padding: '20px',
    borderRadius: '16px',
    background: '#ffffff14',
    color: 'white',
    textAlign: 'left',
  },
  riskHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: '12px',
    marginBottom: '12px',
  },
  riskTitle: {
    margin: 0,
    fontSize: '20px',
  },
  riskBadge: {
    padding: '8px 14px',
    borderRadius: '999px',
    fontWeight: 700,
    fontSize: '14px',
  },
  riskPercent: {
    marginBottom: '10px',
    fontSize: '34px',
    fontWeight: 800,
  },
  riskBar: {
    width: '100%',
    height: '12px',
    background: '#111827',
    borderRadius: '999px',
    overflow: 'hidden',
  },
  riskFill: {
    height: '100%',
    borderRadius: '999px',
  },
  riskText: {
    marginTop: '14px',
    marginBottom: 0,
    color: '#cbd5e1',
    lineHeight: 1.6,
  },
  explanation: {
    marginTop: '20px',
    padding: '20px',
    borderRadius: '16px',
    background: '#ffffff14',
    color: 'white',
    textAlign: 'left',
  },
  explanationTitle: {
    marginBottom: '12px',
    fontSize: '20px',
  },
  list: {
    margin: 0,
    paddingLeft: '20px',
    lineHeight: 1.8,
    color: '#cbd5e1',
  },
};