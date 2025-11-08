import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
from datetime import datetime, timedelta
import time
import json
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Real-Time Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .positive {
        color: #00cc00;
        font-weight: bold;
    }
    .negative {
        color: #ff3333;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">📈 Real-Time Stock Market Dashboard</h1>', unsafe_allow_html=True)

# Sidebar for stock selection
st.sidebar.header("Stock Selection")

# Popular stocks list
popular_stocks = {
    "AAPL": "Apple Inc.",
    "GOOGL": "Alphabet Inc.",
    "MSFT": "Microsoft Corporation",
    "AMZN": "Amazon.com Inc.",
    "TSLA": "Tesla, Inc.",
    "META": "Meta Platforms Inc.",
    "NVDA": "NVIDIA Corporation",
    "JPM": "JPMorgan Chase & Co.",
    "V": "Visa Inc.",
    "JNJ": "Johnson & Johnson"
}

# Stock selection
selected_symbols = st.sidebar.multiselect(
    "Select Stocks",
    options=list(popular_stocks.keys()),
    default=["AAPL", "GOOGL", "MSFT"],
    format_func=lambda x: f"{x} - {popular_stocks[x]}"
)

# Custom stock input
custom_symbol = st.sidebar.text_input("Or enter custom stock symbol (e.g., AAPL)", "").upper()
if custom_symbol and custom_symbol not in selected_symbols:
    selected_symbols.append(custom_symbol)

# Time period selection
time_period = st.sidebar.selectbox(
    "Time Period",
    options=["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"],
    index=2
)

# Manual refresh button (always available)
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")

# Update interval
update_interval = st.sidebar.slider("Auto-refresh interval (seconds)", 10, 300, 60)

# Auto-refresh toggle
auto_refresh = st.sidebar.checkbox("Enable Auto-refresh", value=False)

# Initialize session state for countdown
if 'last_update' not in st.session_state:
    st.session_state.last_update = time.time()

# Countdown display and auto-refresh logic
if auto_refresh:
    elapsed = time.time() - st.session_state.last_update
    remaining = max(0, update_interval - elapsed)
    if remaining > 0:
        st.sidebar.write(f"🔄 Next update in: {int(remaining)} seconds")
    else:
        st.session_state.last_update = time.time()
        st.cache_data.clear()  # Clear cache to fetch fresh data
    st.rerun()

# Function to fetch stock data using Yahoo Finance API
@st.cache_data(ttl=30)  # Cache for 30 seconds to balance performance and real-time updates
def fetch_stock_data(symbol, period="1mo"):
    try:
        # Convert period to days for API
        period_days = {
            "1d": 1, "5d": 5, "1mo": 30, "3mo": 90, "6mo": 180,
            "1y": 365, "2y": 730, "5y": 1825, "10y": 3650, "ytd": 365, "max": 3650
        }
        days = period_days.get(period, 30)
        
        # Fetch historical data
        end_date = int(datetime.now().timestamp())
        start_date = int((datetime.now() - timedelta(days=days)).timestamp())
        
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        params = {
            'interval': '1d',
            'period1': start_date,
            'period2': end_date
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if 'chart' not in data or 'result' not in data['chart'] or len(data['chart']['result']) == 0:
            st.error(f"Error fetching data for {symbol}: Invalid response")
            return None
        
        result = data['chart']['result'][0]
        timestamps = result['timestamp']
        quote = result['indicators']['quote'][0]
        
        # Create DataFrame
        df = pd.DataFrame({
            'Open': quote['open'],
            'High': quote['high'],
            'Low': quote['low'],
            'Close': quote['close'],
            'Volume': quote['volume']
        }, index=pd.to_datetime(timestamps, unit='s'))
        
        # Remove NaN values
        df = df.dropna()
        
        if df.empty:
            st.error(f"No data available for {symbol}")
            return None
        
        # Get current price and previous close
        current_price = df['Close'].iloc[-1] if not df.empty else None
        previous_close = df['Close'].iloc[-2] if len(df) > 1 else current_price
        
        # Calculate change
        if current_price and previous_close:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
        else:
            change = 0
            change_percent = 0
        
        # Fetch company info
        info_url = f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
        info_params = {
            'modules': 'summaryProfile,financialData,defaultKeyStatistics'
        }
        
        try:
            info_response = requests.get(info_url, params=info_params, headers=headers, timeout=10)
            info_data = info_response.json()
            info = {}
            
            if 'quoteSummary' in info_data and 'result' in info_data['quoteSummary']:
                if len(info_data['quoteSummary']['result']) > 0:
                    result_info = info_data['quoteSummary']['result'][0]
                    if 'summaryProfile' in result_info:
                        profile = result_info['summaryProfile']
                        info.update({
                            'longName': profile.get('longName', symbol),
                            'sector': profile.get('sector', 'N/A'),
                            'industry': profile.get('industry', 'N/A'),
                            'country': profile.get('country', 'N/A')
                        })
                    if 'financialData' in result_info:
                        financial = result_info['financialData']
                        info.update({
                            'marketCap': financial.get('totalMarketCap', {}).get('raw', 0),
                            'trailingPE': financial.get('trailingPE', {}).get('raw', None)
                        })
                    if 'defaultKeyStatistics' in result_info:
                        stats = result_info['defaultKeyStatistics']
                        info.update({
                            'fiftyTwoWeekHigh': stats.get('fiftyTwoWeekHigh', {}).get('raw', None),
                            'fiftyTwoWeekLow': stats.get('fiftyTwoWeekLow', {}).get('raw', None),
                            'averageVolume': stats.get('averageVolume', {}).get('raw', None),
                            'beta': stats.get('beta', {}).get('raw', None),
                            'dividendYield': stats.get('dividendYield', {}).get('raw', 0)
                        })
        except:
            # If info fetch fails, use defaults
            info = {
                'longName': symbol,
                'sector': 'N/A',
                'industry': 'N/A',
                'country': 'N/A',
                'marketCap': 0,
                'trailingPE': None,
                'fiftyTwoWeekHigh': None,
                'fiftyTwoWeekLow': None,
                'averageVolume': None,
                'beta': None,
                'dividendYield': 0
            }
        
        return {
            'history': df,
            'info': info,
            'current_price': current_price,
            'previous_close': previous_close,
            'change': change,
            'change_percent': change_percent,
            'volume': df['Volume'].iloc[-1] if not df.empty else 0,
            'symbol': symbol
        }
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {str(e)}")
        return None

# Function to create candlestick chart
def create_candlestick_chart(data, symbol):
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        row_heights=[0.7, 0.3],
        subplot_titles=(f'{symbol} Stock Price', 'Volume')
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name='Price'
        ),
        row=1, col=1
    )
    
    # Volume bar chart
    colors = ['red' if data['Close'].iloc[i] < data['Open'].iloc[i] else 'green' 
              for i in range(len(data))]
    fig.add_trace(
        go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker_color=colors
        ),
        row=2, col=1
    )
    
    # Update layout
    fig.update_layout(
        height=600,
        showlegend=False,
        xaxis_rangeslider_visible=False,
        template='plotly_white',
        hovermode='x unified'
    )
    
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig

# Function to create line chart
def create_line_chart(data, symbol):
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=data.index,
        y=data['Close'],
        mode='lines',
        name='Close Price',
        line=dict(color='#1f77b4', width=2)
    ))
    
    fig.update_layout(
        title=f'{symbol} Stock Price Over Time',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        height=400,
        template='plotly_white',
        hovermode='x unified'
    )
    
    return fig

# Main dashboard
if not selected_symbols:
    st.warning("Please select at least one stock from the sidebar to view the dashboard.")
else:
    # Display data for each selected stock
    for symbol in selected_symbols:
        stock_data = fetch_stock_data(symbol, time_period)
        
        if stock_data is None:
            continue
        
        # Stock header with metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric(
                label=f"{symbol}",
                value=f"${stock_data['current_price']:.2f}" if stock_data['current_price'] else "N/A",
                delta=f"${stock_data['change']:.2f} ({stock_data['change_percent']:.2f}%)" 
                if stock_data['change'] else None
            )
        
        with col2:
            info = stock_data['info']
            market_cap = info.get('marketCap', 0)
            if market_cap:
                market_cap_str = f"${market_cap / 1e9:.2f}B" if market_cap >= 1e9 else f"${market_cap / 1e6:.2f}M"
                st.metric("Market Cap", market_cap_str)
            else:
                st.metric("Market Cap", "N/A")
        
        with col3:
            volume = stock_data['volume']
            volume_str = f"{volume / 1e6:.2f}M" if volume >= 1e6 else f"{volume / 1e3:.2f}K"
            st.metric("Volume", volume_str)
        
        with col4:
            pe_ratio = info.get('trailingPE', 'N/A')
            st.metric("P/E Ratio", f"{pe_ratio:.2f}" if isinstance(pe_ratio, (int, float)) else pe_ratio)
        
        with col5:
            dividend_yield = info.get('dividendYield', 0)
            if dividend_yield:
                st.metric("Dividend Yield", f"{dividend_yield * 100:.2f}%")
            else:
                st.metric("Dividend Yield", "N/A")
        
        # Charts
        chart_type = st.radio(
            "Chart Type",
            ["Candlestick", "Line Chart"],
            key=f"chart_{symbol}",
            horizontal=True
        )
        
        if chart_type == "Candlestick":
            fig = create_candlestick_chart(stock_data['history'], symbol)
        else:
            fig = create_line_chart(stock_data['history'], symbol)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Additional information
        with st.expander(f"More Information about {symbol}"):
            info_cols = st.columns(3)
            
            with info_cols[0]:
                st.write("**Company Info**")
                st.write(f"**Name:** {info.get('longName', 'N/A')}")
                st.write(f"**Sector:** {info.get('sector', 'N/A')}")
                st.write(f"**Industry:** {info.get('industry', 'N/A')}")
                st.write(f"**Country:** {info.get('country', 'N/A')}")
            
            with info_cols[1]:
                st.write("**Financial Metrics**")
                st.write(f"**52 Week High:** ${info.get('fiftyTwoWeekHigh', 'N/A')}")
                st.write(f"**52 Week Low:** ${info.get('fiftyTwoWeekLow', 'N/A')}")
                st.write(f"**Average Volume:** {info.get('averageVolume', 'N/A'):,}" if isinstance(info.get('averageVolume'), int) else f"**Average Volume:** N/A")
                st.write(f"**Beta:** {info.get('beta', 'N/A')}")
            
            with info_cols[2]:
                st.write("**Trading Info**")
                st.write(f"**Previous Close:** ${stock_data['previous_close']:.2f}" if stock_data['previous_close'] else "**Previous Close:** N/A")
                st.write(f"**Open:** ${stock_data['history']['Open'].iloc[-1]:.2f}" if not stock_data['history'].empty else "**Open:** N/A")
                st.write(f"**High:** ${stock_data['history']['High'].iloc[-1]:.2f}" if not stock_data['history'].empty else "**High:** N/A")
                st.write(f"**Low:** ${stock_data['history']['Low'].iloc[-1]:.2f}" if not stock_data['history'].empty else "**Low:** N/A")
        
        st.divider()

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>Real-Time Stock Market Dashboard | Data provided by Yahoo Finance</div>",
    unsafe_allow_html=True
)
