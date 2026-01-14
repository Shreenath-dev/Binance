# Binance Futures Trading Bot 🚀

A powerful, automated trading bot for Binance Futures (Testnet) featuring a modern React dashboard and advanced algorithmic trading strategies.

##  Features

*   **Core Trading**:
    *   **Market Orders**: Instant execution.
    *   **Limit Orders**: Price-triggered execution.
    *   **Stop-Limit Orders**: Advanced trigger capability.
*   **Advanced Algorithms**:
    *   **OCO (One-Cancels-the-Other)**: Simultaneous Take Profit and Stop Loss orders with automatic cancellation.
    *   **TWAP (Time-Weighted Average Price)**: Splits large orders into smaller chunks over time to minimize market impact.
    *   **Grid Strategy**: Automated buying and selling at pre-defined price intervals.
*   **Modern Frontend**:
    *   Real-time Wallet Balance & PNL (Profit and Loss) tracking.
    *   Visual indicators for positions (Long/Short).
    *   Live System Terminal logs.
    *   Responsive Dashboard design.

## 🛠️ Prerequisites

*   **Python**: 3.9+
*   **Node.js**: 18+ (for Frontend)
*   **Binance Testnet Account**: [Create one here](https://testnet.binancefuture.com/en/login)
*   **(Optional) Docker**: For single-command deployment.

## ⚙️ Configuration

1.  Clone the repository.
2.  Create a `.env` file in the project root:
    ```env
    BINANCE_API_KEY=your_testnet_api_key
    BINANCE_API_SECRET=your_testnet_api_secret
    ```
    *Note: Ensure these keys are for the **Futures Testnet**, not the main exchange.*

---

## 🚀 How to Run

### Option 1: Docker (Recommended for Simplicity)
*Requires Docker Desktop installed.*

1.  Open a terminal in the project root.
2.  Run the following command:
    ```bash
    docker-compose up --build
    ```
3.  Open your browser to: **http://localhost:5173**

### Option 2: Manual Setup (Development)

**1. Start the Backend (API)**
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the server
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

**2. Start the Frontend (UI)**
Open a new terminal window:
```bash
cd frontend

# Install Node dependencies
npm install

# Start the dev server
npm run dev
```
Access the dashboard at **http://localhost:5173**.

---

## 📂 Project Structure

```
binance_bot/
├── src/
│   ├── advanced/           # Advanced strategies (OCO, TWAP, Grid)
│   ├── api.py              # FastAPI Backend Server
│   ├── market_orders.py    # Core Order Logic
│   ├── limit_orders.py
│   └── utils.py            # Logger & Authentication
├── frontend/               # React Application
│   ├── src/
│   │   ├── App.jsx         # Main Dashboard Logic
│   │   └── App.css         # Styling
├── Dockerfile              # Backend Container Config
├── docker-compose.yml      # Orchestration Config
├── requirements.txt        # Python Dependencies
└── bot.log                 # Execution Logs
```


