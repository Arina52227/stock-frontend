import {
  Area,
  AreaChart,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts';

type Recommendation = 'BUY' | 'HOLD' | 'SELL';

type PriceChartProps = {
  ticker: string;
  recommendation?: Recommendation;
};

export default function PriceChart({
  ticker,
  recommendation = 'BUY',
}: PriceChartProps) {
  const chartData = [
    { date: '04-02', price: 255.92 },
    { date: '04-06', price: 258.86 },
    { date: '04-07', price: 253.5 },
    { date: '04-08', price: 258.9 },
    { date: '04-09', price: 260.49 },
    { date: '04-10', price: 260.48 },
  ];

  const firstPrice = chartData[0].price;
  const lastPrice = chartData[chartData.length - 1].price;
  const minPrice = Math.min(...chartData.map((item) => item.price));
  const maxPrice = Math.max(...chartData.map((item) => item.price));
  const trendPercent = (((lastPrice - firstPrice) / firstPrice) * 100).toFixed(2);

  const trendColor =
    recommendation === 'SELL'
      ? '#ef4444'
      : recommendation === 'HOLD'
      ? '#eab308'
      : '#22c55e';

  const gradientId = `priceGradient-${ticker}`;
  const glowId = `glow-${ticker}`;

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <div>
          <p style={styles.kicker}>Market chart</p>
          <h3 style={styles.title}>{ticker.toUpperCase()}</h3>
        </div>

        <div style={styles.rightPanel}>
          <div style={{ ...styles.price, color: trendColor }}>
            {lastPrice.toFixed(2)}
          </div>

          <div
            style={{
              ...styles.trendBadge,
              color: trendColor,
              backgroundColor:
                recommendation === 'SELL'
                  ? '#ef444422'
                  : recommendation === 'HOLD'
                  ? '#eab30822'
                  : '#22c55e22',
            }}
          >
            {recommendation} • {trendPercent}%
          </div>
        </div>
      </div>

      <div style={styles.statsRow}>
        <div style={styles.statBox}>
          <span style={styles.statLabel}>MIN</span>
          <strong>{minPrice.toFixed(2)}</strong>
        </div>

        <div style={styles.statBox}>
          <span style={styles.statLabel}>MAX</span>
          <strong>{maxPrice.toFixed(2)}</strong>
        </div>

        <div style={styles.statBox}>
          <span style={styles.statLabel}>LAST</span>
          <strong>{lastPrice.toFixed(2)}</strong>
        </div>
      </div>

      <div style={styles.chartBox}>
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={trendColor} stopOpacity={0.5} />
                <stop offset="55%" stopColor={trendColor} stopOpacity={0.18} />
                <stop offset="100%" stopColor={trendColor} stopOpacity={0.02} />
              </linearGradient>

              <filter id={glowId} x="-40%" y="-40%" width="180%" height="180%">
                <feGaussianBlur stdDeviation="4" result="coloredBlur" />
                <feMerge>
                  <feMergeNode in="coloredBlur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>

            <CartesianGrid stroke="#ffffff12" vertical={false} />

            <XAxis
              dataKey="date"
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 12 }}
              axisLine={{ stroke: '#334155' }}
              tickLine={false}
            />

            <YAxis
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 12 }}
              axisLine={{ stroke: '#334155' }}
              tickLine={false}
              domain={['dataMin - 2', 'dataMax + 2']}
            />

            <Tooltip
              cursor={{ stroke: trendColor, strokeWidth: 1 }}
              contentStyle={{
                backgroundColor: '#020617',
                border: '1px solid #334155',
                borderRadius: '14px',
                color: 'white',
                boxShadow: '0 12px 30px #00000066',
              }}
              labelStyle={{ color: '#94a3b8' }}
              itemStyle={{ color: trendColor }}
            />

            <Area
              type="monotone"
              dataKey="price"
              stroke={trendColor}
              strokeWidth={4}
              fill={`url(#${gradientId})`}
              filter={`url(#${glowId})`}
              dot={{
                r: 4,
                fill: '#020617',
                stroke: trendColor,
                strokeWidth: 2,
              }}
              activeDot={{
                r: 7,
                fill: trendColor,
                stroke: '#ffffff',
                strokeWidth: 2,
              }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  card: {
    marginTop: '24px',
    padding: '24px',
    borderRadius: '24px',
    background:
      'linear-gradient(180deg, #111827 0%, #0f172a 100%)',
    border: '1px solid #334155',
    color: 'white',
    boxShadow: '0 20px 50px #00000055',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    gap: '16px',
    alignItems: 'flex-start',
    marginBottom: '18px',
  },
  kicker: {
    margin: 0,
    color: '#64748b',
    fontSize: '13px',
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
  },
  title: {
    margin: '4px 0 0 0',
    fontSize: '28px',
  },
  rightPanel: {
    textAlign: 'right',
  },
  price: {
    fontSize: '28px',
    fontWeight: 800,
    marginBottom: '8px',
  },
  trendBadge: {
    padding: '8px 14px',
    borderRadius: '999px',
    fontWeight: 700,
    fontSize: '14px',
  },
  statsRow: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))',
    gap: '12px',
    marginBottom: '18px',
  },
  statBox: {
    padding: '12px',
    borderRadius: '16px',
    backgroundColor: '#ffffff0d',
    border: '1px solid #ffffff10',
  },
  statLabel: {
    display: 'block',
    color: '#64748b',
    fontSize: '12px',
    marginBottom: '4px',
  },
  chartBox: {
    width: '100%',
    height: '340px',
  },
};