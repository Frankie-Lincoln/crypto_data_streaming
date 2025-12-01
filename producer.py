import json
import os
import time
from datetime import datetime

import websocket
from google.cloud import pubsub_v1

# --- Configuration ---
PROJECT_ID = "cryptotrading-479409" 
TOPIC_ID = "realtime-crypto-trades"

# Binance WebSocket URL for Aggregate Trade Stream (BTCUSDT)
# BINANCE_WS_URL = "wss://stream.binance.com:9443/ws/btcusdt@aggTrade"
BINANCE_WS_URL = "wss://fstream.binance.com/stream?streams=btcusdt@aggTrade/ethusdt@aggTrade/solusdt@aggTrade"

# Initialize Pub/Sub Client
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

# --- WebSocket Callbacks ---
def on_message(ws, message):
    """Processes incoming WebSocket messages and publishes to Pub/Sub."""
    
    try:
        data = json.loads(message)

        # The 'data' field holds the actual trade payload for combined streams
        trade_data = data.get('data', data)
        
        # Binance aggTrade schema fields:
        # e: Event type
        # E: Event time (ms)
        # s: Symbol
        # p: Price
        # q: Quantity
        # m: Is the buyer the market maker? (True = Sell)

        # 1. Transform and Enrich the data
        # We convert the Binance JSON structure into the BigQuery schema structure.
        transformed_message = {
            "event_time": datetime.fromtimestamp(trade_data['E'] / 1000.0).isoformat(timespec='milliseconds') + 'Z',
            "symbol": trade_data['s'],
            "price": str(trade_data['p']),    # Send as string to Pub/Sub/BigQuery for exact NUMERIC conversion
            "quantity": str(trade_data['q']), # Send as string to Pub/Sub/BigQuery for exact NUMERIC conversion
            "exchange": "Binance"
        }

        # 2. Serialize and Publish to Pub/Sub
        message_json = json.dumps(transformed_message)
        message_bytes = message_json.encode("utf-8")

        # The .publish() method is asynchronous and returns a Future
        future = publisher.publish(topic_path, data=message_bytes)
        # Optionally wait for the publish to complete for robust error handling
        # For high-throughput, remove .result() to avoid blocking
        # future.result() 
        # print(f"Published: {transformed_message['symbol']} @ {transformed_message['price']}")

    except Exception as e:
        print(f"Error processing or publishing message: {e}\nRaw message: {message}")

def on_error(ws, error):
    print(f"WebSocket Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print(f"WebSocket closed: {close_status_code} - {close_msg}. Attempting to reconnect...")
    # If necessary, add a reconnect logic after a delay

def on_open(ws):
    print("WebSocket connection opened successfully.")

if __name__ == "__main__":
    print(f"Starting WebSocket client for {BINANCE_WS_URL}...")
    
    # Enable tracing for debug if needed: websocket.enableTrace(True)
    ws = websocket.WebSocketApp(
        BINANCE_WS_URL,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )

    # ws.run_forever() will block and automatically handle pings/pongs
    # In a production environment, deploy this on Cloud Run or a VM
    try:
        ws.run_forever(ping_interval=30, ping_timeout=10)
    except KeyboardInterrupt:
        print("Script stopped by user.")
        ws.close()
    except Exception as e:
        print(f"Fatal error during run_forever: {e}")