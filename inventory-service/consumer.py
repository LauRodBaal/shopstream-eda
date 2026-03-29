import pika
import json

# Inventario simulado
inventory = {
    "itemA": 10,
    "itemB": 5,
    "itemC": 0
}


def publish_event(event_type: str, data: dict) -> None:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="localhost")
    )
    channel = connection.channel()

    channel.queue_declare(queue="inventory-events")

    event = {
        "eventType": event_type,
        "data": data
    }

    channel.basic_publish(
        exchange="",
        routing_key="inventory-events",
        body=json.dumps(event)
    )

    connection.close()


def callback(ch, method, properties, body):
    event = json.loads(body)
    print(f"Received event: {event}")

    if event["eventType"] == "OrderPlaced":
        order = event["data"]
        item_id = order["itemId"]
        quantity = order["quantity"]

        stock = inventory.get(item_id, 0)

        if stock >= quantity:
            inventory[item_id] -= quantity
            print(f"Inventory reserved for {item_id}. Remaining stock: {inventory[item_id]}")

            publish_event("InventoryReserved", order)
        else:
            print(f"Out of stock for {item_id}")

            publish_event("Out-of-Stock", order)


connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost")
)
channel = connection.channel()

channel.queue_declare(queue="order-events")
channel.basic_consume(
    queue="order-events",
    on_message_callback=callback,
    auto_ack=True
)

print("Inventory Service is waiting for OrderPlaced events...")
channel.start_consuming()