import websocket
import json
import threading
import time

RELAY_URL = "wss://visionvoice-production.up.railway.app/ws"

def on_message(ws, message):
    msg = json.loads(message)
    print("⬅️", msg)

def on_open(ws):
    print("✅ Connected to relay")

def run():
    ws = websocket.WebSocketApp(
        RELAY_URL,
        on_open=on_open,
        on_message=on_message
    )
    ws.run_forever()

threading.Thread(target=run, daemon=True).start()

while True:
    time.sleep(1)
