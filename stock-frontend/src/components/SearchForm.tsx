import { useState } from 'react';
import PriceChart from './PriceChart';

export default function SearchForm() {
  const [ticker, setTicker] = useState('');
  const [showResult, setShowResult] = useState(false);

  const mockData = {
    companyName: 'Apple Inc.',
    score: 8.2,
    recommendation: 'BUY',
    pe: 28.4,
    roe: 35.1,
    eps: 6.13,
  };

  const handleAnalyze = () => {
    if (!ticker.trim()) return;
    setShowResult(true);
  };

  return (
    <div style={styles.container}>
      <div style={styles.wrapper}>
        <div style={styles.inputWrapper}>
          <span style={styles.icon}>📈</span>
          <input
            type="text"
            placeholder="Введите тикер"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            style={styles.input}
          />
        </div>

        <button onClick={handleAnalyze} style={styles.button}>
          Анализировать
        </button>
      </div>

      {showResult && (
        <>
          <div style={styles.resultCard}>
            <p style={styles.resultLabel}>Тикер</p>
            <h2 style={styles.resultTicker}>{ticker}</h2>
            <p style={styles.companyName}>{mockData.companyName}</p>

            <div style={styles.metrics}>
              <div style={styles.metricBox}>
                <span style={styles.metricTitle}>Score</span>
                <strong style={styles.metricValue}>
                  {mockData.score} / 10
                </strong>
              </div>

              <div style={styles.metricBox}>
                <span style={styles.metricTitle}>Recommendation</span>
                <div
                  style={{
                    ...styles.badge,
                    background:
                      mockData.recommendation === 'BUY'
                        ? 'rgba(34,197,94,0.2)'
                        : mockData.recommendation === 'SELL'
                        ? 'rgba(239,68,68,0.2)'
                        : 'rgba(234,179,8,0.2)',
                    color:
                      mockData.recommendation === 'BUY'
                        ? '#4ade80'
                        : mockData.recommendation === 'SELL'
                        ? '#f87171'
                        : '#facc15',
                  }}
                >
                  {mockData.recommendation}
                </div>
              </div>

              <div style={styles.metricBox}>
                <span style={styles.metricTitle}>P/E</span>
                <strong style={styles.metricValue}>{mockData.pe}</strong>
              </div>

              <div style={styles.metricBox}>
                <span style={styles.metricTitle}>ROE</span>
                <strong style={styles.metricValue}>{mockData.roe}%</strong>
              </div>

              <div style={styles.metricBox}>
                <span style={styles.metricTitle}>EPS</span>
                <strong style={styles.metricValue}>{mockData.eps}</strong>
              </div>
            </div>
          </div>

          <PriceChart />

          <div style={styles.explanation}>
            <h3 style={styles.explanationTitle}>
              Почему модель дала такую оценку
            </h3>

            <ul style={styles.list}>
              <li>Высокий показатель ROE (рентабельность капитала)</li>
              <li>Стабильный рост прибыли компании</li>
              <li>Низкая волатильность акций</li>
              <li>Положительный прогноз модели</li>
            </ul>
          </div>
        </>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    width: '100%',
    maxWidth: '860px',
    margin: '0 auto',
  },
  wrapper: {
    display: 'flex',
    gap: '14px',
    flexWrap: 'wrap',
    justifyContent: 'center',
  },
  inputWrapper: {
    flex: 1,
    minWidth: '300px',
    height: '56px',
    display: 'flex',
    alignItems: 'center',
    padding: '0 16px',
    borderRadius: '16px',
    background: 'rgba(255,255,255,0.08)',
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
  },
  button: {
    height: '56px',
    padding: '0 24px',
    borderRadius: '16px',
    border: 'none',
    cursor: 'pointer',
    background: '#2563eb',
    color: 'white',
  },
  resultCard: {
    marginTop: '24px',
    background: 'rgba(255,255,255,0.08)',
    borderRadius: '20px',
    padding: '20px',
    color: 'white',
  },
  resultLabel: {
    color: '#94a3b8',
  },
  resultTicker: {
    fontSize: '32px',
  },
  companyName: {
    color: '#cbd5e1',
  },
  metrics: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
    gap: '10px',
  },
  metricBox: {
    background: 'rgba(255,255,255,0.06)',
    padding: '10px',
    borderRadius: '12px',
  },
  metricTitle: {
    color: '#94a3b8',
  },
  metricValue: {
    fontSize: '18px',
  },
  badge: {
    marginTop: '6px',
    padding: '6px 12px',
    borderRadius: '999px',
    fontWeight: 700,
    display: 'inline-block',
    fontSize: '14px',
  },
  explanation: {
    marginTop: '24px',
    padding: '20px',
    borderRadius: '20px',
    background: 'rgba(255,255,255,0.08)',
    color: 'white',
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