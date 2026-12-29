import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LineChart, Line, CartesianGrid } from 'recharts'
const api_url = window.location.hostname === "localhost" ? "http://127.0.0.1:8000" : "https://salesscope-api.onrender.com";
export default function App() {
  const [summary, setSummary] = useState({ total_revenue: 0, total_rows: 0, total_quantity: 0, top_products: {} })
  const [monthly, setMonthly] = useState([])
  const [regionData, setRegionData] = useState([]);
const [categoryData, setCategoryData] = useState([]);
  const [forecastData, setForecastData] = useState([]);
  const [forecastInfo, setForecastInfo] = useState({});
  const [categoryFilter, setCategoryFilter] = useState('All');
const [regionFilter, setRegionFilter] = useState('All');
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  useEffect(() => {
    fetch(`${api_url}/api/summary?region=${regionFilter}&category=${categoryFilter}&from_date=${fromDate}&to_date=${toDate}`)
          .then(r => r.json()).then(d => setSummary(d[0] || {})).catch(() => {})

      fetch(`${api_url}/api/region?category=${categoryFilter}`)
  .then (r => r.json())
  .then(d => setRegionData((d.labels || []).map((name, i) => ({ name, value: d.values[i] }))))
  .catch(() => {});

 fetch('${api_url}/api/category')
  .then(r => r.json())
  .then(d => setCategoryData((d.labels || []).map((name, i) => ({ name, value: d.values[i] }))))
  .catch(() => {});
      fetch(`${api_url}/api/forecast?category=${categoryFilter}`)
      .then(r => r.json())
      .then(d => { setForecastData(d.chart_data || []); setForecastInfo(d); })
      .catch(() => {});
    fetch(`${api_url}/api/monthly-trend?region=${regionFilter}&category=${categoryFilter}&from_date=${fromDate}&to_date=${toDate}`)
          .then(r => r.json())
      .then(d => {
        const arr = Object.entries(d.monthly_revenue || {}).map(([month, revenue]) => ({ month, revenue }))
        setMonthly(arr.length ? arr : [
          { month: '2024-01', revenue: 120000 },
          { month: '2024-02', revenue: 150000 },
          { month: '2024-03', revenue: 180000 },
          { month: '2024-04', revenue: 165000 },
        ])
      })
      .catch(() => setMonthly([
        { month: '2024-01', revenue: 120000 },
        { month: '2024-02', revenue: 150000 },
        { month: '2024-03', revenue: 180000 },
        { month: '2024-04', revenue: 165000 },
      ]))
  }, [regionFilter, categoryFilter, fromDate, toDate]);

  const topData = Object.entries(summary.top_products || {}).slice(0, 5).map(([product, revenue]) => ({ product, revenue }))
  const chartData = topData.length ? topData : [
    { product: 'Product A', revenue: 50000 },
    { product: 'Product B', revenue: 40000 },
    { product: 'Product C', revenue: 30000 },
  ]
  const aov = summary.total_rows ? Math.round(summary.total_revenue / summary.total_rows) : 0

  const card = { background: '#fff', padding: '20px', borderRadius: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)', flex: 1, minWidth: '180px' }

  return (
    <div style={{ fontFamily: 'sans-serif', background: '#f5f6fa', minHeight: '100vh', padding: '20px' }}>
      <h1>SalesScope Dashboard</h1>
      <p>Week 3 - Dashboard & Forecast</p>
      <a href="http://localhost:8000/api/exports/clean.csv" style={{display:'inline-block', background:'#6c2bd9', color:'#fff', padding:'10px 16px', borderRadius:'8px', textDecoration:'none', fontWeight:'bold', margin:'10px 0'}}>Download Clean CSV</a>
      <a href="http://localhost:8000/api/exports/summary.pdf" style={{display:'inline-block', background:'#0a7d42', color:'#fff', padding:'10px 16px', borderRadius:'8px', textDecoration:'none', fontWeight:'bold', margin:'10px 0 10px 10px'}}>Download Summary PDF</a>
      <div style={{display:'flex', gap:'10px', margin:'15px 0'}}>
  
  <select value={regionFilter} onChange={e=>setRegionFilter(e.target.value)} style={{padding:'8px'}}>
    <option value="All">All Region</option>
    <option>United Kingdom</option>
    <option>France</option>
    <option>Germany</option>
    <option>Spain</option>
  </select>
  <select value={categoryFilter} onChange={e=>setCategoryFilter(e.target.value)} style={{padding:'8px'}}>
  <option value="All">All Category</option>
  <option>Low</option>
  <option>Medium</option>
  <option>High</option>
</select>
  <input type="date" value={fromDate} onChange={e=>setFromDate(e.target.value)} style={{padding:'8px'}} />
<input type="date" value={toDate} onChange={e=>setToDate(e.target.value)} style={{padding:'8px'}} />
</div>
      <div style={{ display: 'flex', gap: '15px', flexWrap: 'wrap', margin: '20px 0' }}>
        <div style={card}><h3>Total Revenue</h3><h2>₹{Math.round(summary.total_revenue).toLocaleString('en-IN')}</h2></div>
        <div style={card}><h3>Total Orders</h3><h2>{summary.total_rows}</h2></div>
        <div style={card}><h3>Total Quantity</h3><h2>{summary.total_quantity}</h2></div>
        <div style={card}><h3>AOV</h3><h2>₹{aov.toLocaleString('en-IN')}</h2></div>
      </div>

      <div style={{ background: '#fff', padding: '20px', borderRadius: '12px', marginBottom: '20px' }}>
        <h3>Monthly Revenue Trend</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={monthly}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="revenue" stroke="#8884d8" strokeWidth={3} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div style={{ background: '#fff', padding: '20px', borderRadius: '12px' }}>
        <h3>Top Products</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <XAxis dataKey="product" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="revenue" fill="#82ca9d" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ background: '#fff', padding: '20px' }}>
  <h3>Sales by Region</h3>
  <ResponsiveContainer width="100%" height={300}>
    <BarChart data={regionData}>
      <XAxis dataKey="name" />
      <YAxis />
      <Tooltip />
      <Bar dataKey="value" fill="#8884d8" />
    </BarChart>
  </ResponsiveContainer>
</div>

<div style={{ background: '#fff', padding: '20px' }}>
  <h3>Sales by Category</h3>
  <ResponsiveContainer width="100%" height={300}>
    <BarChart data={categoryData}>
      <XAxis dataKey="name" />
      <YAxis />
      <Tooltip />
      <Bar dataKey="value" fill="#82ca9d" />
    </BarChart>
  </ResponsiveContainer>
</div>
      <div style={{background:'#fff',padding:'20px',borderRadius:'12px',marginTop:'20px'}}>
        <h3>Sales Forecast</h3>
        <p>Next Month Forecast: {forecastInfo.next_month_forecast?.toFixed(2)}</p>
<p>MAPE: {forecastInfo.mape?.toFixed(2)}% | Best Model: {forecastInfo.best_model}</p>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={forecastData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="actual" stroke="#8884d8" />
                        <Line type="monotone" dataKey="predicted" stroke="#ff7300" strokeDasharray="5 5" />

          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}