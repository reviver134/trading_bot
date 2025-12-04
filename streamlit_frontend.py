
import streamlit as st
import time
from bot import (
    Validate,
    MarketOrder,
    LimitOrder,
    StopLimitOrder,
    send_request
)

st.set_page_config(page_title="Futures Trading Bot", layout="centered")

st.title("Binance Futures Trading Bot UI")
st.write("Use this UI to place MARKET, LIMIT, and STOP LIMIT orders.")

st.divider()


symbol = st.text_input("Symbol", value="BTCUSDT")

side = st.selectbox("Side", ["BUY", "SELL"])

order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP_LIMIT"])

quantity = st.number_input("Quantity", min_value=0.001, value=0.001, step=0.001)

price = None
stop_price = None

if order_type == "LIMIT":
    price = st.number_input("Limit Price", value=50000.0)

elif order_type == "STOP_LIMIT":
    stop_price = st.number_input("Stop Price (Trigger)", value=51000.0)
    price = st.number_input("Limit Price (Execution Price)", value=50000.0)

submit = st.button("PLACE ORDER")

st.divider()


if submit:
    try:
        st.subheader("Order Result")

        symbol_v = Validate.symbol(symbol)
        side_v = Validate.side(side)
        type_v = Validate.order_type(order_type)
        qty_v = Validate.quantity(quantity)
        price_v = Validate.price(price, type_v)
        stop_v = Validate.stop_price(stop_price, type_v)

        if type_v == "MARKET":
            order = MarketOrder(symbol_v, side_v, type_v, qty_v)

        elif type_v == "LIMIT":
            order = LimitOrder(symbol_v, side_v, type_v, qty_v, price_v)

        elif type_v == "STOP_LIMIT":
            order = StopLimitOrder(symbol_v, side_v, type_v, qty_v, price_v, stop_v)

 
        params = order.build_params()

        with st.spinner("Sending order to Binance..."):
            time.sleep(0.5)
            result = send_request(params)

        st.success("Order executed!")
        st.json(result)

    except Exception as e:
        st.error(f"Error: {str(e)}")
