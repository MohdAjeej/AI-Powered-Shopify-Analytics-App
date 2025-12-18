# Sample API Requests & Responses

This document contains example API requests and their expected responses.

## Prerequisites

1. Both Rails API (port 3000) and Python service (port 8000) should be running
2. You should have authenticated with Shopify via OAuth
3. Replace `your-store.myshopify.com` with your actual Shopify store domain

## Authentication

### Step 1: Initiate OAuth

Navigate to:
```
http://localhost:3000/api/v1/auth/shopify?shop=your-store.myshopify.com
```

This will redirect you to Shopify for authentication.

### Step 2: OAuth Callback

After authentication, Shopify will redirect to:
```
http://localhost:3000/api/v1/auth/shopify/callback
```

The access token will be stored automatically.

## Asking Questions

### Example 1: Inventory Projection

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "How many units of Product X will I need next month?"
  }'
```

**Expected Response:**
```json
{
  "answer": "Based on your sales history, Product X sells approximately 15 units per week. For next month (4 weeks), you should plan to have at least 60 units in stock to meet demand.",
  "confidence": "medium",
  "query_used": "FROM orders SELECT SUM(quantity) WHERE product_title = 'Product X' AND created_at >= '2024-01-01'"
}
```

### Example 2: Stock Alert

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "Which products are likely to go out of stock in 7 days?"
  }'
```

**Expected Response:**
```json
{
  "answer": "Based on current inventory levels and recent sales velocity, 3 products are at risk of going out of stock within 7 days: Product A (5 units remaining, sells 2 per day), Product B (8 units remaining, sells 1.5 per day), and Product C (12 units remaining, sells 2.5 per day). I recommend reordering these products immediately.",
  "confidence": "high",
  "query_used": "FROM products SELECT title, inventory_quantity WHERE inventory_quantity < 20"
}
```

### Example 3: Top Selling Products

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

**Expected Response:**
```json
{
  "answer": "Your top 5 selling products last week were: 1) Premium Headphones (45 units, $4,500 revenue), 2) Wireless Mouse (38 units, $1,140 revenue), 3) USB-C Cable (32 units, $320 revenue), 4) Laptop Stand (28 units, $1,400 revenue), and 5) Keyboard (25 units, $1,250 revenue).",
  "confidence": "high",
  "query_used": "FROM orders SELECT product_title, SUM(quantity), SUM(total_price) WHERE created_at >= '2024-01-15' AND created_at < '2024-01-22' GROUP BY product_title ORDER BY SUM(quantity) DESC LIMIT 5"
}
```

### Example 4: Reorder Recommendation

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "How much inventory should I reorder based on last 30 days sales?"
  }'
```

**Expected Response:**
```json
{
  "answer": "Based on the last 30 days of sales, your average daily sales rate is 12 units per day. To maintain a 2-week safety stock, you should reorder approximately 168 units (12 units/day × 14 days). This will help prevent stockouts while accounting for normal sales fluctuations.",
  "confidence": "medium",
  "query_used": "FROM orders SELECT AVG(quantity), SUM(quantity) WHERE created_at >= '2024-01-01'"
}
```

### Example 5: Customer Analysis

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "Which customers placed repeat orders in the last 90 days?"
  }'
```

**Expected Response:**
```json
{
  "answer": "In the last 90 days, 23 customers placed repeat orders. The top repeat customers are: John Smith (5 orders, $1,250 total), Jane Doe (4 orders, $980 total), and Mike Johnson (3 orders, $750 total). These customers show strong loyalty and are valuable for your business.",
  "confidence": "high",
  "query_used": "FROM orders SELECT customer_email, COUNT(*), SUM(total_price) WHERE created_at >= '2024-01-01' GROUP BY customer_email HAVING COUNT(*) > 1 ORDER BY COUNT(*) DESC"
}
```

## Error Responses

### Missing Parameters

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com"
  }'
```

**Response:**
```json
{
  "error": "store_id and question are required"
}
```
Status: 400 Bad Request

### Service Unavailable

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What are my sales?"
  }'
```

**Response (if Python service is down):**
```json
{
  "error": "Connection error: Connection refused"
}
```
Status: 422 Unprocessable Entity

### Invalid Store

**Response:**
```json
{
  "error": "Failed to process question"
}
```
Status: 422 Unprocessable Entity

## Testing with Postman

1. Create a new POST request
2. URL: `http://localhost:3000/api/v1/questions`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
```json
{
  "store_id": "your-store.myshopify.com",
  "question": "Your question here"
}
```

## Testing with Python

```python
import requests

url = "http://localhost:3000/api/v1/questions"
payload = {
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
}

response = requests.post(url, json=payload)
print(response.json())
```

## Testing with JavaScript (Node.js)

```javascript
const fetch = require('node-fetch');

const url = 'http://localhost:3000/api/v1/questions';
const payload = {
  store_id: 'your-store.myshopify.com',
  question: 'What were my top 5 selling products last week?'
};

fetch(url, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload)
})
  .then(res => res.json())
  .then(data => console.log(data));
```

