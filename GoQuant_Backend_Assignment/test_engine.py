import requests
import json

BASE_URL = "http://127.0.0.1:8000"

order = {
    "symbol": "BTC-USDT",
    "order_type": "market",
    "side": "buy",
    "quantity": 1
}

response = requests.post(f"{BASE_URL}/submit_order", json=order)
print("Submit Order Response:")
print(json.dumps(response.json(), indent=2))

response = requests.get(f"{BASE_URL}/bbo", params={"symbol": "BTC-USDT"})
print("\nBBO Response:")
print(json.dumps(response.json(), indent=2))

response = requests.get(f"{BASE_URL}/order_book", params={"symbol": "BTC-USDT", "depth": 10})
print("\nOrder Book Response:")
print(json.dumps(response.json(), indent=2))
