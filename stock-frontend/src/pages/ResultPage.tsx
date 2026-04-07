import { useSearchParams, Link } from 'react-router-dom';

export default function ResultPage() {
  const [params] = useSearchParams();
  const ticker = params.get('ticker') || 'AAPL';

  return (
    <div style={{ padding: 40, color: 'white' }}>
      <Link to="/">← Назад</Link>

      <h1>Результат анализа</h1>
      <h2>{ticker}</h2>

      <p>Score: 8.2 / 10</p>
      <p>Recommendation: BUY</p>
    </div>
  );
}