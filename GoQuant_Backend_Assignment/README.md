# GoQuant Backend Assignment – REG NMS Matching Engine

---

## 🧠 Overview

This project implements a simplified **cryptocurrency matching engine** inspired by **REG NMS principles** — ensuring **price–time priority**, **fair order execution**, and **best bid–offer protection**.

It allows users to:

- 📤 Submit **Buy/Sell orders** via REST APIs
- 🔁 Maintain and view **real-time BBO (Best Bid and Offer)**
- 📊 Retrieve **Order Book depth** for any symbol

Built with **Python (FastAPI)** for **speed**, **scalability**, and **clarity**. Tested easily using **Swagger UI**.

---

## ⚙️ Features Implemented

###  1. Core Matching Engine

- Maintains **real-time BBO** for every trading pair
- Matches orders using **price–time (FIFO)** priority
- Supports **Market**, **Limit**, **IOC**, and **FOK** order types
- Ensures **no trade-throughs** (trades always occur at best available price)
- **Instant BBO updates** whenever orders are added, filled, or canceled

### 2. APIs Implemented

| Method   | Endpoint        | Description                                         |
| -------- | --------------- | --------------------------------------------------- |
| **POST** | `/submit_order` | Submit a new order (Market/Limit/IOC/FOK).          |
| **GET**  | `/bbo`          | Fetch Best Bid and Offer (BBO) for a symbol.        |
| **GET**  | `/order_book`   | Retrieve top N (e.g., 10) levels of the order book. |

---

## 🧩 API Details

### 1. `POST /submit_order`

**Request:**

```json
{
  "symbol": "BTC-USDT",
  "order_type": "limit",
  "side": "buy",
  "quantity": 1,
  "price": 50000
}
📤 Response Example
{
  "received": {
    "symbol": "BTC-USDT",
    "order_type": "limit",
    "side": "buy",
    "quantity": 1,
    "price": 50000,
    "timestamp": 1760635542.6585343
  },
  "trades": []
}

🔹 2. GET /bbo

Purpose: Fetch the current Best Bid and Offer for a symbol.

📥 Request
/bbo?symbol=BTC-USDT

📤 Response Example
{
  "symbol": "BTC-USDT",
  "best_bid": 50000,
  "best_ask": 51000
}

🔹 3. GET /order_book

Purpose: Retrieve the order book for a specific symbol.

📥 Request
/order_book?symbol=BTC-USDT&depth=10

📤 Response Example
{
  "symbol": "BTC-USDT",
  "depth": 10,
  "bids": [[50000, 2]],
  "asks": [[51000, 2]]
}

🏗️ System Architecture & Design

🧩 Core Components:

OrderBook: Maintains separate lists for bids and asks

PriceLevel: Each price stores a FIFO queue of orders

MatchingEngine: Handles order matching and BBO updates

API Layer: Exposes endpoints using FastAPI for seamless integration

🧰 Tech Stack:

Language: Python

Framework: FastAPI

Docs & Testing: Swagger UI

Execution: Uvicorn Server

💾 Data Structures & Rationale
Component	Data Structure	Reason
OrderBook	dict {price: deque}	Quick lookup and FIFO order management
PriceLevel	deque	Maintains time priority for each price level
BBO Tracking	heapq	Efficient best-price retrieval (min-heap for asks, max-heap for bids)
Order Map	dict {order_id: order}	Fast access for modification or cancellation

⏱️ Complexity:

Lookup: O(1)

Insertion/Deletion: O(log n)

Matching: O(n) worst-case

⚡ Matching Algorithm Logic

Price–Time Priority:

Highest bid and lowest ask get priority.

Within the same price, earliest order gets matched first.

Matching Process:

A Buy order checks lowest available Sell price ≤ bid price.

A Sell order checks highest Buy price ≥ ask price.

Matching continues until fully filled or no valid orders remain.

Order Type Handling:

🟢 Market: Executes immediately at best available price.

🟡 Limit: Rests in the book if not filled immediately.

🔵 IOC: Partially fills; unfilled quantity is canceled.

🔴 FOK: Either fully fills or gets canceled entirely.

📡 API Specifications Summary
Endpoint	Type	Function
/submit_order	POST	Submit Buy/Sell orders
/bbo	GET	Get best bid and best ask
/order_book	GET	Fetch full or partial order book

⚖️ Trade-Off Decisions
Design Choice	Reasoning
🧠 Single-threaded Engine	Simpler to debug and test; can extend to async later
💾 In-memory OrderBook	Low latency; persistence can be added for production
🧰 Python built-ins only	Keeps the logic transparent and beginner-friendly
💡 Swagger UI only (no frontend)	Focuses on backend and core trading logic


🚀 How to Run Locally
1️⃣ Install Dependencies
pip install -r requirements.txt

2️⃣ Run the FastAPI App
uvicorn matching_engine:app --reload

3️⃣ Open Swagger UI

👉 Go to:

http://127.0.0.1:8000/docs

4️⃣ Test APIs

✅ Use POST /submit_order to create buy/sell orders

🔍 Check GET /bbo for best prices

📈 Use GET /order_book to view market depth

✅ Example Trading Flow

Submit Buy Order

{"symbol":"BTC-USDT","side":"buy","price":50000,"quantity":1,"order_type":"limit"}


→ Appears under bids in order book

Submit Sell Order

{"symbol":"BTC-USDT","side":"sell","price":51000,"quantity":2,"order_type":"limit"}


→ Appears under asks

When Matching Occurs:

If a buy price ≥ sell price → trade executes automatically

Quantities and prices update in real-time

View BBO:

{"best_bid":50000,"best_ask":51000}


View Order Book:

{"bids":[[50000,2]],"asks":[[51000,2]]}

🧩 Trade Execution Example Explained

When a Buy order matches a Sell order, a trade is generated.
For example:

Buy: 1 BTC @ 51,000

Sell: 1 BTC @ 51,000
✅ Trade executed at 51,000 — both orders removed from the book.

If next Buy comes again, new ask (say 51,000, qty: 2) remains on book → shows in asks array like [[51000, 2]].


🔮 Future Enhancements (Bonus Section)

Although not implemented, the following are suggested improvements:

💰 Advanced Order Types: Stop-Loss, Stop-Limit, Take-Profit

💾 Persistence Layer: Save order book state for restart recovery

⚙️ Concurrency Optimization: Async processing and performance benchmarking

💸 Fee Model: Add maker-taker fee calculations in trade reports


🧾 Conclusion

This project showcases a working Matching Engine implementing:
✅ Price–Time Priority
✅ Real-time BBO Maintenance
✅ Core Exchange API Integration (FastAPI)

It lays the foundation for building a scalable and production-grade crypto exchange engine.


🙏 Acknowledgement


Developed with dedication by Neha Kumari as part of the GoQuant Recruitment Assignment .

```
