import { useState } from 'react';

type Recommendation = 'BUY' | 'HOLD' | 'SELL';

type Stock = {
  ticker: string;
  score: number;
  recommendation: Recommendation;
};

const stocks: Stock[] = [
  { ticker: 'AAPL', score: 8.2, recommendation: 'BUY' },
  { ticker: 'MSFT', score: 8.7, recommendation: 'BUY' },
  { ticker: 'TSLA', score: 6.4, recommendation: 'HOLD' },
  { ticker: 'META', score: 5.1, recommendation: 'SELL' },
  { ticker: 'NVDA', score: 9.1, recommendation: 'BUY' },
];

export default function CompareStocks() {
  const [selected, setSelected] = useState<string[]>([]);
  const [showResult, setShowResult] = useState(false);

  const toggleTicker = (ticker: string) => {
    setShowResult(false);

    if (selected.includes(ticker)) {
      setSelected(selected.filter((item) => item !== ticker));
      return;
    }

    if (selected.length < 3) {
      setSelected([...selected, ticker]);
    }
  };

  const selectedStocks = stocks.filter((stock) =>
    selected.includes(stock.ticker)
  );

  const bestStock = selectedStocks.reduce<Stock | null>((best, stock) => {
    if (!best || stock.score > best.score) return stock;
    return best;
  }, null);

  const getColor = (rec: Recommendation) => {
    if (rec === 'BUY') return '#22c55e';
    if (rec === 'SELL') return '#ef4444';
    return '#eab308';
  };

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Сравнение акций</h2>

      <div style={styles.tickers}>
        {stocks.map((stock) => (
          <button
            key={stock.ticker}
            onClick={() => toggleTicker(stock.ticker)}
            style={{
              ...styles.tickerButton,
              backgroundColor: selected.includes(stock.ticker)
                ? '#2563eb'
                : '#ffffff10',
              borderColor: selected.includes(stock.ticker)
                ? '#60a5fa'
                : '#ffffff14',
            }}
          >
            {stock.ticker}
          </button>
        ))}
      </div>

      <button
        onClick={() => setShowResult(true)}
        disabled={selected.length < 2}
        style={{
          ...styles.compareButton,
          opacity: selected.length < 2 ? 0.5 : 1,
          cursor: selected.length < 2 ? 'not-allowed' : 'pointer',
        }}
      >
        Сравнить
      </button>

      {selected.length < 2 && (
        <p style={styles.hint}>Выберите минимум 2 акции для сравнения</p>
      )}

      {showResult && selectedStocks.length >= 2 && (
        <div style={styles.results}>
          {bestStock && (
            <div style={styles.winner}>
              Лучший вариант по оценке модели: <strong>{bestStock.ticker}</strong>
            </div>
          )}

          <div style={styles.cards}>
            {selectedStocks.map((stock) => (
              <div key={stock.ticker} style={styles.card}>
                <h3 style={styles.cardTitle}>{stock.ticker}</h3>
                <p style={styles.score}>{stock.score} / 10</p>

                <div
                  style={{
                    ...styles.badge,
                    color: getColor(stock.recommendation),
                    backgroundColor: `${getColor(stock.recommendation)}22`,
                  }}
                >
                  {stock.recommendation}
                </div>

                <div style={styles.progress}>
                  <div
                    style={{
                      ...styles.progressFill,
                      width: `${stock.score * 10}%`,
                      backgroundColor: getColor(stock.recommendation),
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    marginTop: '40px',
    padding: '24px',
    borderRadius: '24px',
    backgroundColor: '#ffffff10',
    color: 'white',
  },
  title: {
    marginTop: 0,
    marginBottom: '20px',
    textAlign: 'center',
  },
  tickers: {
    display: 'flex',
    justifyContent: 'center',
    flexWrap: 'wrap',
    gap: '10px',
    marginBottom: '18px',
  },
  tickerButton: {
    padding: '10px 16px',
    borderRadius: '999px',
    border: '1px solid',
    color: 'white',
    fontWeight: 700,
  },
  compareButton: {
    padding: '12px 24px',
    borderRadius: '14px',
    border: 'none',
    backgroundColor: '#16a34a',
    color: 'white',
    fontWeight: 800,
  },
  hint: {
    marginTop: '12px',
    color: '#94a3b8',
  },
  results: {
    marginTop: '24px',
  },
  winner: {
    marginBottom: '16px',
    padding: '14px',
    borderRadius: '16px',
    backgroundColor: '#22c55e22',
    color: '#86efac',
    fontWeight: 700,
  },
  cards: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
    gap: '14px',
  },
  card: {
    padding: '18px',
    borderRadius: '18px',
    backgroundColor: '#020617',
    border: '1px solid #334155',
  },
  cardTitle: {
    margin: '0 0 10px 0',
  },
  score: {
    margin: '0 0 12px 0',
    fontSize: '22px',
    fontWeight: 800,
  },
  badge: {
    display: 'inline-block',
    padding: '6px 12px',
    borderRadius: '999px',
    fontWeight: 800,
    marginBottom: '14px',
  },
  progress: {
    height: '10px',
    borderRadius: '999px',
    backgroundColor: '#ffffff14',
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: '999px',
  },
};