# Real-Time Stock Market Dashboard 📈

A powerful, real-time stock market dashboard built with Python, Streamlit, Plotly, and yfinance. Track and visualize live stock market data with beautiful, interactive charts and comprehensive financial metrics.

## Features

- 🎯 **Real-Time Data**: Live stock prices and market data from Yahoo Finance
- 📊 **Interactive Charts**: Candlestick and line charts using Plotly
- 📈 **Multiple Stocks**: Track multiple stocks simultaneously
- 🔄 **Auto-Refresh**: Automatic data updates at configurable intervals
- 💹 **Financial Metrics**: Price, volume, market cap, P/E ratio, dividend yield, and more
- 📱 **Responsive Design**: Beautiful, modern UI with Streamlit
- ⚡ **Fast Performance**: Cached data for optimal performance

## Technologies Used

- **Python 3.8+**
- **Streamlit**: Web framework for creating the dashboard
- **Plotly**: Interactive data visualization
- **Pandas**: Data manipulation and analysis
- **yfinance**: Yahoo Finance API for stock data
- **Requests**: HTTP library for API calls

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

2. **Access the dashboard**:
   - The dashboard will open automatically in your default web browser
   - If not, navigate to `http://localhost:8501`

3. **Use the dashboard**:
   - Select stocks from the sidebar (popular stocks are pre-loaded)
   - Or enter custom stock symbols
   - Choose your preferred time period (1 day to max)
   - Enable auto-refresh for real-time updates
   - Switch between candlestick and line chart views
   - View detailed financial information in the expandable sections

## Features Overview

### Stock Selection
- Pre-loaded popular stocks (AAPL, GOOGL, MSFT, etc.)
- Custom stock symbol input
- Multi-select support for comparing multiple stocks

### Visualization
- **Candlestick Charts**: Traditional OHLC (Open, High, Low, Close) visualization with volume
- **Line Charts**: Clean line graphs showing price trends over time

### Financial Metrics
- Current price and price change
- Market capitalization
- Trading volume
- P/E ratio
- Dividend yield
- 52-week high/low
- Beta coefficient
- And more...

### Auto-Refresh
- Configurable refresh interval (10-300 seconds)
- Countdown timer showing time until next update
- Toggle to enable/disable auto-refresh

## Supported Stock Symbols

The dashboard supports any stock symbol available on Yahoo Finance, including:
- US stocks (e.g., AAPL, GOOGL, MSFT)
- International stocks
- ETFs
- Cryptocurrencies (if available on Yahoo Finance)

## Customization

You can easily customize the dashboard by:
- Adding more stocks to the `popular_stocks` dictionary in `app.py`
- Modifying the time period options
- Adjusting chart styles and colors
- Adding additional financial metrics

## Troubleshooting

### Common Issues

1. **Data not loading**:
   - Check your internet connection
   - Verify the stock symbol is correct
   - Some stocks may have limited data availability

2. **Import errors**:
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version (3.8+ required)

3. **Slow performance**:
   - Reduce the number of selected stocks
   - Increase the cache TTL in the code
   - Disable auto-refresh if not needed

## License

This project is open source and available for educational purposes.

## Disclaimer

This dashboard is for informational purposes only. It is not intended as financial advice. Always do your own research before making investment decisions.

## Data Source

Stock data is provided by Yahoo Finance through the `yfinance` library. Data availability and accuracy depend on Yahoo Finance's services.

---

**Happy Trading! 📈**
