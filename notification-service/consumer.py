import pika
import json


def handle_event(event):
    event_type = event["eventType"]
    data = event["data"]

    if event_type == "OrderPlaced":
        print(f"📩 Email: Order received for item {data['itemId']}.")

    elif event_type == "InventoryReserved":
        print(f"✅ Email: Your order for item {data['itemId']} is confirmed!")

    elif event_type == "Out-of-Stock":
        print(f"❌ Email: Item {data['itemId']} is out of stock.")

    else:
        print(f"Unknown event: {event}")


def callback(ch, method, properties, body):
    event = json.loads(body)
    print(f"Notification received: {event}")
    handle_event(event)


connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost")
)
channel = connection.channel()

channel.queue_declare(queue="order-events")
channel.queue_declare(queue="inventory-events")

channel.basic_consume(
    queue="order-events",
    on_message_callback=callback,
    auto_ack=True
)

channel.basic_consume(
    queue="inventory-events",
    on_message_callback=callback,
    auto_ack=True
)

print("📢 Notification Service is waiting for events...")
channel.start_consuming()