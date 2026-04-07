export default function PriceChart() {
  const points = [172, 178, 181, 176, 184, 190];
  const labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
  const max = Math.max(...points);
  const min = Math.min(...points);
  const range = max - min || 1;

  const coords = points
    .map((value, index) => {
      const x = (index / (points.length - 1)) * 100;
      const y = 100 - ((value - min) / range) * 80 - 10;
      return `${x},${y}`;
    })
    .join(' ');

  return (
    <div style={styles.card}>
      <h3 style={styles.title}>Динамика цены</h3>

      <div style={styles.chartArea}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={styles.svg}>
          <polyline
            fill="none"
            stroke="#3b82f6"
            strokeWidth="2"
            points={coords}
          />
        </svg>
      </div>

      <div style={styles.labels}>
        {labels.map((label) => (
          <span key={label} style={styles.label}>
            {label}
          </span>
        ))}
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  card: {
    marginTop: '24px',
    padding: '20px',
    borderRadius: '20px',
    background: 'rgba(255,255,255,0.08)',
    color: 'white',
  },
  title: {
    margin: '0 0 16px 0',
    fontSize: '22px',
  },
  chartArea: {
    width: '100%',
    height: '260px',
    background: 'rgba(255,255,255,0.04)',
    borderRadius: '16px',
    padding: '12px',
    boxSizing: 'border-box',
  },
  svg: {
    width: '100%',
    height: '100%',
    display: 'block',
  },
  labels: {
    display: 'flex',
    justifyContent: 'space-between',
    marginTop: '10px',
    color: '#94a3b8',
    fontSize: '14px',
  },
  label: {},
};