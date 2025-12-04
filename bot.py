import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from dotenv import load_dotenv
import os
import argparse
import logging

load_dotenv()

API_KEY = os.getenv("API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")

BASE_URL = "https://testnet.binancefuture.com"



os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/trading.log",
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
formatter = logging.Formatter("%(levelname)s - %(message)s")
console_handler.setFormatter(formatter)
logging.getLogger().addHandler(console_handler)



class Signer:
    @staticmethod
    def sign(params: dict) -> str:
        query = urlencode(params)
        signature = hmac.new(
            SECRET_KEY.encode(),
            query.encode(),
            hashlib.sha256
        ).hexdigest()

        logging.debug(f"Signing params: {query}")
        logging.debug(f"Generated signature: {signature}")

        return signature



class Validate:
    @staticmethod
    def symbol(s):
        if not isinstance(s, str) or len(s) < 3:
            logging.error("Invalid symbol input")
            raise ValueError("Invalid symbol")
        return s.upper()

    @staticmethod
    def side(s):
        s = s.upper()
        if s not in ("BUY", "SELL"):
            logging.error("Side must be BUY or SELL")
            raise ValueError("Side must be BUY or SELL")
        return s

    @staticmethod
    def order_type(t):
        t = t.upper()
        if t not in ("MARKET", "LIMIT","STOP_LIMIT"):
            logging.error("Unsupported order type")
            raise ValueError("Only MARKET,STOP_LIMIT and LIMIT supported")
        return t

    @staticmethod
    def quantity(q):
        q = float(q)
        if q <= 0:
            logging.error("Quantity must be > 0")
            raise ValueError("Quantity must be > 0")
        return q

    @staticmethod
    def price(p, order_type):
        if order_type == "LIMIT":
            if p is None:
                logging.error("Price required for LIMIT order")
                raise ValueError("Limit price required for LIMIT order")
            p = float(p)
            if p <= 0:
                logging.error("Price must be > 0")
                raise ValueError("Price must be > 0")
        return p
    
    @staticmethod
    def stop_price(sp, order_type):
        if order_type == "STOP_LIMIT":
            if sp is None:
                logging.error("Stop price required for STOP_LIMIT order")
                raise ValueError("stopPrice is required for STOP_LIMIT")
            sp = float(sp)
            if sp <= 0:
                logging.error("Stop price must be > 0")
                raise ValueError("stopPrice must be > 0")
        return sp



class Order:
    def __init__(self, symbol, side, order_type, quantity):
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.quantity = quantity

    def build_params(self):
        raise NotImplementedError



class MarketOrder(Order):
    def build_params(self):
        params = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
            "recvWindow": 5000,
            "timestamp": int(time.time() * 1000)
        }

        logging.info(f"Building MARKET order for {self.symbol} {self.side} {self.quantity}")
        params["signature"] = Signer.sign(params)

        logging.debug(f"Final MARKET params: {params}")
        return params


class LimitOrder(Order):
    def __init__(self, symbol, side, order_type, quantity, price):
        super().__init__(symbol, side, order_type, quantity)
        self.price = price

    def build_params(self):
        params = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
            "price": self.price,
            "timeInForce": "GTC",
            "recvWindow": 5000,
            "timestamp": int(time.time() * 1000)
        }

        logging.info(f"Building LIMIT order for {self.symbol} {self.side} {self.quantity} @ {self.price}")
        params["signature"] = Signer.sign(params)

        logging.debug(f"Final LIMIT params: {params}")
        return params
    


class StopLimitOrder(Order):
    def __init__(self, symbol, side, order_type, quantity, price, stop_price):
        super().__init__(symbol, side, order_type, quantity)
        self.price = price
        self.stop_price = stop_price

    def build_params(self):
        params = {
            "symbol": self.symbol,
            "side": self.side,
            "type": "STOP",
            "quantity": self.quantity,
            "price": self.price,
            "stopPrice": self.stop_price,
            "timeInForce": "GTC",
            "recvWindow": 5000,
            "timestamp": int(time.time() * 1000)
        }

        logging.info(
            f"Building STOP-LIMIT order {self.symbol} {self.side} qty={self.quantity} price={self.price} stop={self.stop_price}"
        )
        
        params["signature"] = Signer.sign(params)
        logging.debug(f"Final STOP-LIMIT params: {params}")
        
        return params



def send_request(params):
    headers = {"X-MBX-APIKEY": API_KEY}
    url = BASE_URL + "/fapi/v1/order"

    logging.info("Sending request to Binance...")
    logging.debug(f"POST URL: {url}")
    logging.debug(f"POST PARAMS: {params}")

    try:
        response = requests.post(url, params=params, headers=headers)
        logging.debug(f"Raw Response: {response.text}")
        return response.json()

    except Exception as e:
        logging.error(f"Network/Request failure: {str(e)}")
        raise



def execute_cli_order():
    parser = argparse.ArgumentParser(description="Binance Futures Order CLI")

    parser.add_argument("--symbol", required=True)
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"])
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT","STOP_LIMIT"])
    parser.add_argument("--qty", required=True, type=float)
    parser.add_argument("--price", required=False, type=float)
    parser.add_argument("--stopPrice", required=False, type=float)



    args = parser.parse_args()

    try:
        symbol = Validate.symbol(args.symbol)
        side = Validate.side(args.side)
        order_type = Validate.order_type(args.type)
        qty = Validate.quantity(args.qty)
        price = Validate.price(args.price, order_type)
        stop_price = Validate.stop_price(args.stopPrice, order_type)
        
        if order_type == "MARKET":
            order = MarketOrder(symbol, side, order_type, qty)
        elif order_type == "LIMIT":
            order=LimitOrder(symbol,side,order_type,qty,price)
        elif order_type == "STOP_LIMIT":
            order = StopLimitOrder(symbol, side, order_type, qty, price, stop_price)

        params = order.build_params()

        
        result = send_request(params)

        logging.info("Order successfully sent!")
        print("\nORDER RESPONSE:")
        print(result)

    except Exception as e:
        logging.error(f"Order failed: {str(e)}")
        print("\nERROR:", e)



if __name__ == "__main__":
    execute_cli_order()
