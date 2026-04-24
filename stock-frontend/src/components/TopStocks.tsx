export default function TopStocks() {
  const stocks = [
    { ticker: 'AAPL', score: 8.2, recommendation: 'BUY' },
    { ticker: 'MSFT', score: 8.7, recommendation: 'BUY' },
    { ticker: 'TSLA', score: 6.4, recommendation: 'HOLD' },
    { ticker: 'META', score: 5.1, recommendation: 'SELL' },
    { ticker: 'NVDA', score: 9.1, recommendation: 'BUY' },
  ];

  const getColor = (rec: string) => {
    if (rec === 'BUY') return '#4ade80';
    if (rec === 'SELL') return '#f87171';
    return '#facc15';
  };

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Топ акций</h2>

      <div style={styles.table}>
        {stocks.map((stock) => (
          <div key={stock.ticker} style={styles.row}>
            <div style={styles.cell}>{stock.ticker}</div>

            <div style={styles.cell}>
              {stock.score} / 10
            </div>

            <div
              style={{
                ...styles.badge,
                color: getColor(stock.recommendation),
                backgroundColor: getColor(stock.recommendation) + '33',
              }}
            >
              {stock.recommendation}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    marginTop: '40px',
    padding: '20px',
    borderRadius: '20px',
    backgroundColor: '#ffffff14',
    color: 'white',
  },

  title: {
    marginBottom: '16px',
  },

  table: {
    display: 'flex',
    flexDirection: 'column',
    gap: '10px',
  },

  row: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr 1fr',
    padding: '12px',
    borderRadius: '12px',
    backgroundColor: '#ffffff10',
    alignItems: 'center',
  },

  cell: {
    fontWeight: 600,
  },

  badge: {
    padding: '6px 12px',
    borderRadius: '999px',
    textAlign: 'center',
    fontWeight: 700,
  },
};