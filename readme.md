# ShopStream Event-Driven Architecture (EDA) Microservices System

##Overview

This project demonstrates the implementation of an Event-Driven Architecture (EDA) using microservices and RabbitMQ as a message broker.

The system simulates an e-commerce workflow where services communicate asynchronously using events instead of direct calls. This approach improves scalability, flexibility, and system decoupling.

---

##System Components

The system is composed of three independent microservices:

### 1. Order Service (Producer)

* Exposes a REST API (`POST /orders`)
* Receives order data (userId, itemId, quantity)
* Stores the order in memory with status **PENDING**
* Publishes an `OrderPlaced` event to RabbitMQ
* Returns **HTTP 202 Accepted**

---

### 2. Inventory Service (Consumer)

* Listens to `OrderPlaced` events
* Checks available stock
* If stock is available:

  * Deducts inventory
  * Publishes `InventoryReserved`
* If not available:

  * Publishes `Out-of-Stock`

---

### 3. Notification Service (Consumer)

* Listens to:

  * `OrderPlaced`
  * `InventoryReserved`
  * `Out-of-Stock`
* Simulates sending notifications using console logs:

  * Order received
  * Order confirmed
  * Out of stock message

---

## Technologies Used

* Python 3
* FastAPI
* RabbitMQ
* Pika (Python RabbitMQ client)
* Uvicorn
* Docker

---

## Architecture Explanation

This system follows an **Event-Driven Architecture (EDA)**.

Instead of calling each other directly, services communicate through events published to a message broker (RabbitMQ).

### Event Flow:

1. A user sends a request to the Order Service
2. Order Service publishes an event: `OrderPlaced`
3. Inventory Service consumes the event and processes stock
4. Inventory publishes:

   * `InventoryReserved` OR
   * `Out-of-Stock`
5. Notification Service consumes events and sends notifications

---

## Why This Demonstrates Decoupling

This system is loosely coupled because:

* Services do not directly depend on each other
* Communication happens through events
* Each service runs independently
* A failure in one service does not stop others
* Services can be modified or scaled independently

This contrasts with a monolithic system, where all components are tightly connected and executed synchronously.

---

## How to Run the Project

### 1. Start RabbitMQ (using Docker)

Run the following command:

```bash
docker run -d --hostname rabbitmq-host --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

Then open:

```
http://localhost:15672
```

Credentials:

```
user: guest
password: guest
```

---

### 2. Run Order Service

```bash
cd order-service
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open Swagger:

```
http://127.0.0.1:8000/docs
```

---

### 3. Run Inventory Service

```bash
cd inventory-service
.\venv\Scripts\python.exe consumer.py
```

---

### 4. Run Notification Service

```bash
cd notification-service
.\venv\Scripts\python.exe consumer.py
```

---

## 🧪 Testing the System

1. Open:

```
http://127.0.0.1:8000/docs
```

2. Use `POST /orders` with:

```json
{
  "userId": "user123",
  "itemId": "itemA",
  "quantity": 2
}
```

3. Expected behavior:

* Order Service returns **202 Accepted**
* Inventory Service updates stock
* Notification Service prints messages
* Events flow through RabbitMQ

---

## Expected Output

### Inventory Service Terminal

```
Received event: OrderPlaced
Inventory reserved for itemA. Remaining stock: X
```

### Notification Service Terminal

```
Notification received: {...}
Email sent: Your order for item itemA has been confirmed!
```

---

## 🎯 Conclusion

This project successfully demonstrates how microservices can communicate asynchronously using events and a message broker.

By implementing producers and multiple consumers, the system achieves loose coupling, improved scalability, and better separation of concerns compared to a traditional monolithic architecture.

## 📸 System Evidence

### Swagger UI
![Swagger](images/swagger.png)

### Order Response
![Order](images/order-response.png)

### Inventory Service
![Inventory](images/inventory.png)

### Notification Service
![Notification](images/notification.png)

### RabbitMQ Dashboard
![RabbitMQ](images/rabbitmq.png)