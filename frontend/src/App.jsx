import { useState, useEffect } from 'react'

const API_URL = 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('market');
  const [logs, setLogs] = useState([]);
  const [account, setAccount] = useState({ assets: [], positions: [] });
  const [loading, setLoading] = useState(false);

  // Form States
  const [symbol, setSymbol] = useState('BTCUSDT');
  const [side, setSide] = useState('BUY');
  const [quantity, setQuantity] = useState(0.001);
  const [price, setPrice] = useState(50000);
  const [stopPrice, setStopPrice] = useState(49000);
  const [chunks, setChunks] = useState(5);
  const [interval, setInterval] = useState(10);

  useEffect(() => {
    fetchLogs();
    fetchAccount();
    const intervalId = window.setInterval(() => {
        fetchLogs();
    }, 2000);
    return () => clearInterval(intervalId);
  }, []);

  const fetchLogs = async () => {
    try {
      const res = await fetch(`${API_URL}/logs`);
      const data = await res.json();
      setLogs(data.logs);
    } catch (e) {
      console.error(e);
    }
  };

  const fetchAccount = async () => {
    try {
      const res = await fetch(`${API_URL}/account`);
      const data = await res.json();
      setAccount(data);
    } catch (e) {
      console.error(e);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    let endpoint = '';
    let body = {};

    switch (activeTab) {
      case 'market':
        endpoint = '/order/market';
        body = { symbol, side, quantity: parseFloat(quantity) };
        break;
      case 'limit':
        endpoint = '/order/limit';
        body = { symbol, side, quantity: parseFloat(quantity), price: parseFloat(price) };
        break;
      case 'oco':
        endpoint = '/order/oco';
        body = { 
          symbol, side, 
          quantity: parseFloat(quantity), 
          tp_price: parseFloat(price), 
          sl_price: parseFloat(stopPrice) 
        };
        break;
      case 'twap':
        endpoint = '/order/twap';
        body = { 
          symbol, side, 
          total_quantity: parseFloat(quantity),
          chunks: parseInt(chunks),
          interval: parseInt(interval)
        };
        break;
    }

    try {
      const res = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      if (!res.ok) alert(`Error: ${data.detail}`);
      else alert('Order Placed Successfully!');
      fetchLogs();
      fetchAccount();
    } catch (e) {
      alert(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>Binance Futures Bot 🚀</h1>
        <p style={{color: 'var(--text-secondary)'}}>Advanced Algorithmic Trading Interface</p>
      </header>

      <div className="grid">
        <div className="main-panel">
          <div className="card">
            <div className="tabs">
              <button className={`tab ${activeTab === 'market' ? 'active' : ''}`} onClick={() => setActiveTab('market')}>Market</button>
              <button className={`tab ${activeTab === 'limit' ? 'active' : ''}`} onClick={() => setActiveTab('limit')}>Limit</button>
              <button className={`tab ${activeTab === 'oco' ? 'active' : ''}`} onClick={() => setActiveTab('oco')}>OCO (Bonus)</button>
              <button className={`tab ${activeTab === 'twap' ? 'active' : ''}`} onClick={() => setActiveTab('twap')}>TWAP (Bonus)</button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Symbol</label>
                <input value={symbol} onChange={e => setSymbol(e.target.value.toUpperCase())} placeholder="BTCUSDT" />
              </div>

              <div className="form-group">
                <label>Side</label>
                <select value={side} onChange={e => setSide(e.target.value)}>
                  <option value="BUY">BUY (Long)</option>
                  <option value="SELL">SELL (Short)</option>
                </select>
              </div>

              <div className="form-group">
                <label>Quantity {activeTab === 'twap' && '(Total)'}</label>
                <input type="number" step="0.001" value={quantity} onChange={e => setQuantity(e.target.value)} />
              </div>

              {(activeTab === 'limit' || activeTab === 'oco') && (
                <div className="form-group">
                  <label>{activeTab === 'oco' ? 'Take Profit Price' : 'Price'}</label>
                  <input type="number" step="0.1" value={price} onChange={e => setPrice(e.target.value)} />
                </div>
              )}

              {activeTab === 'oco' && (
                <div className="form-group">
                  <label>Stop Loss Price</label>
                  <input type="number" step="0.1" value={stopPrice} onChange={e => setStopPrice(e.target.value)} />
                </div>
              )}

              {activeTab === 'twap' && (
                <>
                  <div className="form-group">
                    <label>Chunks</label>
                    <input type="number" value={chunks} onChange={e => setChunks(e.target.value)} />
                  </div>
                  <div className="form-group">
                    <label>Interval (Seconds)</label>
                    <input type="number" value={interval} onChange={e => setInterval(e.target.value)} />
                  </div>
                </>
              )}

              <button type="submit" className="primary" disabled={loading}>
                {loading ? 'Processing...' : 'Place Order'}
              </button>
            </form>
          </div>

          <div className="card">
            <h3>System Logs</h3>
            <div className="log-window">
              {logs.slice().reverse().map((log, i) => (
                <div key={i} className="log-entry">{log}</div>
              ))}
            </div>
          </div>
        </div>

        <div className="side-panel">
          <div className="card">
            <h3>Account Info</h3>
            <div style={{marginBottom: '1rem'}}>
               <button onClick={fetchAccount} style={{background: 'transparent', color: 'var(--accent)', border: '1px solid var(--accent)', padding: '5px', borderRadius: '4px', cursor: 'pointer'}}>Refresh</button>
            </div>
            {account.assets.length === 0 ? <p style={{color: 'var(--text-secondary)'}}>No active assets or keys not set.</p> : (
              account.assets.map((asset, i) => (
                <div key={i} className="balance-item">
                  <span>{asset.asset}</span>
                  <span className="balance-value">{parseFloat(asset.walletBalance).toFixed(2)}</span>
                </div>
              ))
            )}
          </div>

          <div className="card">
            <h3>Open Positions</h3>
             {(!account.positions || account.positions.filter(p => parseFloat(p.positionAmt) !== 0).length === 0) ? 
               <p style={{color: 'var(--text-secondary)'}}>No open positions.</p> : 
               (
                 account.positions.filter(p => parseFloat(p.positionAmt) !== 0).map((p, i) => (
                    <div key={i} className="balance-item" style={{flexDirection: 'column', alignItems: 'flex-start'}}>
                      <div style={{display:'flex', justifyContent:'space-between', width:'100%'}}>
                        <strong>{p.symbol}</strong>
                        <span className={parseFloat(p.unrealizedProfit) >= 0 ? 'text-success' : 'text-danger'}>
                           PNL: {parseFloat(p.unrealizedProfit).toFixed(2)}
                        </span>
                      </div>
                      <span style={{fontSize: '0.8rem', color: 'var(--text-secondary)'}}>
                        Amt: {p.positionAmt} | Entry: {parseFloat(p.entryPrice).toFixed(2)}
                      </span>
                    </div>
                 ))
               )
             }
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
