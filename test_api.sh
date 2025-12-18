#!/bin/bash

# Simple test script for the API
# Make sure both Rails and Python services are running

echo "Testing Shopify AI Analytics API..."
echo ""

# Test health endpoint
echo "1. Testing Python service health..."
curl -s http://localhost:8000/health | jq .
echo ""

# Test question endpoint (replace with your store_id)
STORE_ID="your-store.myshopify.com"
QUESTION="What were my top 5 selling products last week?"

echo "2. Testing question endpoint..."
echo "Store ID: $STORE_ID"
echo "Question: $QUESTION"
echo ""

curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d "{
    \"store_id\": \"$STORE_ID\",
    \"question\": \"$QUESTION\"
  }" | jq .

echo ""
echo "Test complete!"

