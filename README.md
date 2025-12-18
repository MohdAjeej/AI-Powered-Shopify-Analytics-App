# Shopify AI Analytics Application

A mini AI-powered analytics application that connects to Shopify stores, reads customer/order/inventory data, and allows users to ask natural-language questions. The system translates these questions into ShopifyQL, fetches data from Shopify, and returns answers in simple, layman-friendly language.

## Architecture

The application consists of two main components:

1. **Rails API (Backend Gateway)**: Handles authentication, request validation, and forwards questions to the Python AI service
2. **Python AI Service (LLM-Powered Agent)**: Uses LLM to interpret questions, generate ShopifyQL queries, execute them, and return human-readable answers

### System Flow

```
User Question → Rails API → Python AI Service → LLM Agent → Shopify API → Results → Human-readable Answer
```

### Agentic Workflow

The Python AI agent follows a structured workflow:

1. **Intent Classification**: Understands what the user is asking (inventory, sales, customers, etc.)
2. **Data Planning**: Determines what Shopify data tables and fields are needed
3. **Query Generation**: Generates appropriate ShopifyQL query
4. **Query Execution**: Executes query against Shopify API
5. **Result Explanation**: Converts technical results into simple, business-friendly language

## Tech Stack

- **Backend API**: Ruby on Rails 7.1 (API-only)
- **AI Service**: Python 3.11+ with FastAPI
- **LLM**: OpenAI GPT-4 (configurable)
- **Database**: PostgreSQL (for storing store credentials)
- **Authentication**: Shopify OAuth2

## Setup Instructions

### Prerequisites

- Ruby 3.2.0+
- Python 3.11+
- PostgreSQL
- Shopify Partner account with app credentials
- OpenAI API key

### Rails API Setup

1. Navigate to the Rails API directory:
```bash
cd rails-api
```

2. Install dependencies:
```bash
bundle install
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. Set up database:
```bash
rails db:create
rails db:migrate
```

5. Start the Rails server:
```bash
rails server
```

The API will be available at `http://localhost:3000`

### Python AI Service Setup

1. Navigate to the Python service directory:
```bash
cd python-service
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key
```

5. Start the Python service:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Or use the provided script:
```bash
chmod +x run.sh
./run.sh
```

The service will be available at `http://localhost:8000`

### Shopify OAuth Setup

1. Create a Shopify Partner account and app
2. Set OAuth redirect URL to: `http://localhost:3000/api/v1/auth/shopify/callback`
3. Add the following scopes:
   - `read_orders`
   - `read_products`
   - `read_inventory`
4. Update `.env` in Rails API with your Shopify API credentials

## API Endpoints

### POST /api/v1/questions

Ask a natural language question about your Shopify store data.

**Request:**
```json
{
  "store_id": "example-store.myshopify.com",
  "question": "How much inventory should I reorder for next week?"
}
```

**Response:**
```json
{
  "answer": "Based on the last 30 days, you sell around 10 units per day. You should reorder at least 70 units to avoid stockouts next week.",
  "confidence": "medium",
  "query_used": "FROM orders SELECT SUM(quantity) WHERE created_at >= '2024-01-01'"
}
```

### GET /api/v1/auth/shopify

Initiate Shopify OAuth authentication.

### GET /api/v1/auth/shopify/callback

OAuth callback endpoint (handled automatically).

## Example Questions

The system can handle various types of questions:

- **Inventory**: "How many units of Product X will I need next month?"
- **Stock Alerts**: "Which products are likely to go out of stock in 7 days?"
- **Sales Analysis**: "What were my top 5 selling products last week?"
- **Reorder Suggestions**: "How much inventory should I reorder based on last 30 days sales?"
- **Customer Analysis**: "Which customers placed repeat orders in the last 90 days?"

## Agent Design

### Intent Classification

The agent classifies questions into categories:
- `inventory`: Questions about stock levels and reordering
- `sales`: Questions about revenue, orders, and sales trends
- `customers`: Questions about customer behavior
- `products`: Questions about product performance
- `mixed`: Complex questions requiring multiple data sources

### Query Generation

The agent generates ShopifyQL queries based on:
- User intent
- Time periods mentioned
- Specific metrics requested
- Products or categories mentioned

### Result Explanation

The agent converts technical query results into:
- Simple, non-technical language
- Actionable business insights
- Clear recommendations
- Easy-to-understand numbers

## Error Handling

The system includes comprehensive error handling:
- Invalid requests return appropriate HTTP status codes
- LLM errors are caught and returned as user-friendly messages
- Shopify API errors are handled gracefully
- Connection issues between Rails and Python services are managed

## Security Considerations

- Shopify access tokens are stored securely in the database
- OAuth tokens are handled according to Shopify best practices
- API keys are stored in environment variables
- CORS is configured appropriately

## Development Notes

### ShopifyQL Limitations

Note: Full ShopifyQL execution requires Shopify GraphQL Admin API with bulk operations. The current implementation uses REST API as a fallback for simplicity. In production, implement proper ShopifyQL execution via GraphQL.

### LLM Configuration

The system uses OpenAI GPT-4 by default, but can be configured to use other models via the `LLM_MODEL` environment variable.

## Testing

### Test Rails API

```bash
cd rails-api
rspec
```

### Test Python Service

```bash
cd python-service
pytest
```

### Manual Testing

1. Start both services
2. Authenticate with Shopify via `/api/v1/auth/shopify`
3. Send questions to `/api/v1/questions`

Example using curl:
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

## Future Enhancements (Bonus Features)

- [ ] Caching Shopify responses
- [ ] Conversation memory for follow-up questions
- [ ] Query validation layer for ShopifyQL
- [ ] Metrics dashboard
- [ ] Retry & fallback logic in agent
- [ ] Support for more complex multi-step queries

## License

MIT

## Author

Built as an assignment demonstrating:
- System design & API architecture
- Rails API design
- Python + LLM orchestration
- Agentic workflows
- Shopify API & ShopifyQL understanding
- Practical problem-solving

