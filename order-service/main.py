from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import JSONResponse
import pika
import json
from typing import List

app = FastAPI()

orders: List[dict] = []
order_id_counter = 1


class OrderRequest(BaseModel):
    userId: str
    itemId: str
    quantity: int


def publish_order_placed_event(order_data: dict) -> None:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="localhost")
    )
    channel = connection.channel()

    channel.queue_declare(queue="order-events")

    event = {
        "eventType": "OrderPlaced",
        "data": order_data
    }

    channel.basic_publish(
        exchange="",
        routing_key="order-events",
        body=json.dumps(event)
    )

    connection.close()


@app.get("/")
def root():
    return {"message": "Order Service is running"}


@app.post("/orders")
def create_order(order: OrderRequest):
    global order_id_counter

    new_order = {
        "orderId": order_id_counter,
        "userId": order.userId,
        "itemId": order.itemId,
        "quantity": order.quantity,
        "status": "PENDING"
    }

    orders.append(new_order)
    order_id_counter += 1

    publish_order_placed_event(new_order)

    return JSONResponse(
        status_code=202,
        content={
            "message": "Order received and event published",
            "order": new_order
        }
    )


@app.get("/orders")
def get_orders():
    return {"orders": orders}