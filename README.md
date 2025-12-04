

# Binance Futures Trading Bot

This project is a lightweight trading bot built for the Binance Futures Testnet. It demonstrates the ability to interact with exchange APIs, implement secure order execution, and structure backend systems using clean, modular Python code.

The bot supports Market, Limit, and Stop-Limit orders, includes full request signing, input validation, logging, and both a command-line and Streamlit-based interface.

## Key Features

* Market, Limit, and Stop-Limit order execution
* HMAC SHA256 authentication with Binance Futures REST API
* Structured, object-oriented design for extensibility
* Input validation and error handling
* Logging to file and console
* Command-line interface for automated usage
* Streamlit frontend for quick manual testing



## Tech Stack

* Python
* requests (HTTP client)
* python-dotenv (environment management)
* streamlit (frontend)



## How It Works

1. User inputs order details through the CLI or Streamlit UI.
2. The bot validates the parameters and constructs an order object.
3. A signed request is sent to the Binance Futures Testnet API.
4. The response is logged and displayed to the user.

The project follows a clean architecture with dedicated classes for signing, validation, and order construction.


## Running the Project

Install dependencies:


pip install -r requirements.txt


Set environment variables in a `.env` file:


API_KEY=your_api_key
SECRET_KEY=your_secret_key


Run via CLI:-  python bot.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01


Run the Streamlit interface:-
                            streamlit run streamlit_frontend.py

