from fastapi import FastAPI, WebSocket
from pydantic import BaseModel
from collections import deque
import heapq
import time
import uuid
import asyncio

app = FastAPI(title="GoQuant Matching Engine")


# DATA MODELS

class Order(BaseModel):
    symbol: str
    order_type: str  
    side: str        
    quantity: float
    price: float | None = None
    timestamp: float = time.time()

class Execution:
    def __init__(self, price, qty, maker_id, taker_id, side):
        self.timestamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())
        self.trade_id = str(uuid.uuid4())
        self.price = price
        self.qty = qty
        self.maker = maker_id
        self.taker = taker_id
        self.aggressor = side


# ORDER BOOK STRUCTURE

class PriceLevel:
    def __init__(self, price):
        self.price = price
        self.orders = deque()  

class OrderBook:
    def __init__(self):
        self.bids = {}    
        self.asks = {}
        self.best_bids = []  
        self.best_asks = []  
        self.order_map = {}  

    def _clean_heaps(self):
        while self.best_bids and -self.best_bids[0] not in self.bids:
            heapq.heappop(self.best_bids)
        while self.best_asks and self.best_asks[0] not in self.asks:
            heapq.heappop(self.best_asks)

    def best_bid(self):
        self._clean_heaps()
        return -self.best_bids[0] if self.best_bids else None

    def best_ask(self):
        self._clean_heaps()
        return self.best_asks[0] if self.best_asks else None

    def add_limit(self, order):
        level_dict = self.bids if order.side == "buy" else self.asks
        heap = self.best_bids if order.side == "buy" else self.best_asks
        price = order.price

        if price not in level_dict:
            level_dict[price] = PriceLevel(price)
            heapq.heappush(heap, -price if order.side == "buy" else price)

        order_id = str(uuid.uuid4())
        level_dict[price].orders.append((order_id, order))
        self.order_map[order_id] = (order, order.side)
        return order_id

    def match_order(self, order):
        trades = []
        remaining = order.quantity

        if order.side == "buy":
            while remaining > 0 and self.best_ask() is not None and \
                  (order.order_type in ["market","ioc","fok"] or order.price >= self.best_ask()):
                best_price = self.best_ask()
                level = self.asks[best_price]
                maker_id, maker = level.orders[0]
                trade_qty = min(remaining, maker.quantity)
                trades.append(Execution(best_price, trade_qty, maker_id, str(uuid.uuid4()), "buy"))
                remaining -= trade_qty
                maker.quantity -= trade_qty
                if maker.quantity == 0:
                    level.orders.popleft()
                    del self.order_map[maker_id]
                    if not level.orders:
                        del self.asks[best_price]
                if order.order_type == "fok" and remaining > 0:
                    return []

            if order.order_type == "limit" and remaining > 0:
                order.quantity = remaining
                self.add_limit(order)

        else:  # sell
            while remaining > 0 and self.best_bid() is not None and \
                  (order.order_type in ["market","ioc","fok"] or order.price <= self.best_bid()):
                best_price = self.best_bid()
                level = self.bids[best_price]
                maker_id, maker = level.orders[0]
                trade_qty = min(remaining, maker.quantity)
                trades.append(Execution(best_price, trade_qty, maker_id, str(uuid.uuid4()), "sell"))
                remaining -= trade_qty
                maker.quantity -= trade_qty
                if maker.quantity == 0:
                    level.orders.popleft()
                    del self.order_map[maker_id]
                    if not level.orders:
                        del self.bids[best_price]
                if order.order_type == "fok" and remaining > 0:
                    return []

            if order.order_type == "limit" and remaining > 0:
                order.quantity = remaining
                self.add_limit(order)

        return trades

    def get_depth(self, depth: int = 10):
        """Return top 'depth' levels of bids and asks"""
        self._clean_heaps()
        top_bids = sorted(self.bids.keys(), reverse=True)[:depth]
        bids = [[price, sum(o.quantity for _, o in self.bids[price].orders)] for price in top_bids]

        top_asks = sorted(self.asks.keys())[:depth]
        asks = [[price, sum(o.quantity for _, o in self.asks[price].orders)] for price in top_asks]

        return {"bids": bids, "asks": asks}

order_books = {"BTC-USDT": OrderBook()}
clients = set()


# WEBSOCKET + API

@app.websocket("/ws")
async def ws_feed(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except Exception:
        clients.remove(ws)

async def broadcast(msg):
    for c in clients.copy():
        try:
            await c.send_json(msg)
        except:
            clients.remove(c)

@app.post("/submit_order")
async def submit_order(order: Order):
    ob = order_books.get(order.symbol)
    if not ob:
        return {"error": f"No order book found for {order.symbol}"}

    trades = ob.match_order(order)

    # Send BBO + depth update
    depth_data = ob.get_depth(depth=10)
    bbo = {
        "symbol": order.symbol,
        "best_bid": ob.best_bid(),
        "best_ask": ob.best_ask(),
        "depth": depth_data
    }
    await broadcast(bbo)

    # Send trade updates
    for t in trades:
        await broadcast({
            "symbol": order.symbol,
            "trade_id": t.trade_id,
            "price": t.price,
            "quantity": t.qty,
            "maker": t.maker,
            "taker": t.taker,
            "aggressor": t.aggressor,
        })

    return {"received": order.dict(), "trades": [t.__dict__ for t in trades]}

@app.get("/bbo")
def get_bbo(symbol: str = "BTC-USDT"):
    ob = order_books.get(symbol)
    if not ob:
        return {"error": f"No order book found for {symbol}"}
    return {"symbol": symbol, "best_bid": ob.best_bid(), "best_ask": ob.best_ask()}

@app.get("/order_book")
def get_order_book(symbol: str = "BTC-USDT", depth: int = 10):
    ob = order_books.get(symbol)
    if not ob:
        return {"error": f"No order book found for {symbol}"}
    return {"symbol": symbol, "depth": depth, **ob.get_depth(depth)}


# RUN SERVER

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("matching_engine:app", host="127.0.0.1", port=8000, reload=True)
