# Architecture Documentation

## System Overview

The Shopify AI Analytics Application is a microservices-based system that enables natural language querying of Shopify store data through an AI-powered agent.

## Component Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       │ HTTP POST /api/v1/questions
       │
┌──────▼─────────────────────────────────────┐
│         Rails API (Port 3000)              │
│  ┌──────────────────────────────────────┐  │
│  │  QuestionsController                 │  │
│  │  - Validates request                 │  │
│  │  - Retrieves store credentials       │  │
│  │  - Forwards to Python service        │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  AuthController                      │  │
│  │  - Handles Shopify OAuth             │  │
│  │  - Stores access tokens              │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Store Model (PostgreSQL)            │  │
│  │  - shopify_domain                    │  │
│  │  - access_token                      │  │
│  └──────────────────────────────────────┘  │
└──────┬─────────────────────────────────────┘
       │
       │ HTTP POST /api/v1/analyze
       │
┌──────▼─────────────────────────────────────┐
│      Python AI Service (Port 8000)         │
│  ┌──────────────────────────────────────┐  │
│  │  FastAPI Main                         │  │
│  │  - Receives question + store context  │  │
│  │  - Routes to AnalyticsAgent           │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  AnalyticsAgent (LLM-Powered)        │  │
│  │  1. Intent Classification            │  │
│  │  2. Data Planning                     │  │
│  │  3. ShopifyQL Generation              │  │
│  │  4. Query Execution                   │  │
│  │  5. Result Explanation                │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  ShopifyClient                        │  │
│  │  - REST API calls                     │  │
│  │  - ShopifyQL execution (via GraphQL)  │  │
│  └──────────────────────────────────────┘  │
└──────┬─────────────────────────────────────┘
       │
       │ REST API / GraphQL
       │
┌──────▼─────────────────────────────────────┐
│         Shopify Platform                   │
│  - Orders API                              │
│  - Products API                            │
│  - Inventory API                           │
│  - GraphQL Admin API (ShopifyQL)           │
└────────────────────────────────────────────┘
```

## Data Flow

### 1. Question Processing Flow

```
User Question
    ↓
Rails API (Validation)
    ↓
Python Service (Agent)
    ↓
LLM: Intent Classification
    ↓
LLM: Data Planning
    ↓
LLM: ShopifyQL Generation
    ↓
ShopifyClient: Query Execution
    ↓
Shopify API: Data Retrieval
    ↓
LLM: Result Explanation
    ↓
Formatted Response to User
```

### 2. Authentication Flow

```
User initiates OAuth
    ↓
Rails redirects to Shopify
    ↓
User authorizes app
    ↓
Shopify redirects with code
    ↓
Rails exchanges code for token
    ↓
Store credentials saved to DB
    ↓
Token used for API calls
```

## Agentic Workflow Details

### Step 1: Intent Classification

The agent uses LLM to classify user questions into categories:

- **Inventory**: Questions about stock levels, reordering, stockouts
- **Sales**: Questions about revenue, orders, sales trends
- **Customers**: Questions about customer behavior, repeat purchases
- **Products**: Questions about product performance, top sellers
- **Mixed**: Complex questions requiring multiple data sources

**LLM Prompt Structure:**
```
Analyze question → Extract intent_type, time_period, metrics, product_mentioned
```

### Step 2: Data Planning

Based on intent, the agent determines:

- **Tables needed**: orders, products, inventory_levels, customers
- **Fields required**: quantity, total_price, created_at, etc.
- **Aggregations**: SUM, COUNT, AVG, MAX, MIN
- **Filters**: Date ranges, product names, customer segments

**LLM Prompt Structure:**
```
Intent + Question → Determine data requirements
```

### Step 3: ShopifyQL Generation

The agent generates syntactically correct ShopifyQL queries:

**Example:**
```sql
FROM orders 
SELECT SUM(quantity), product_title 
WHERE created_at >= '2024-01-01' 
GROUP BY product_title 
ORDER BY SUM(quantity) DESC 
LIMIT 5
```

**LLM Prompt Structure:**
```
Question + Intent + Data Requirements → ShopifyQL Query
```

### Step 4: Query Execution

The ShopifyClient executes queries:

1. **ShopifyQL via GraphQL**: For complex analytics (preferred)
2. **REST API Fallback**: For simpler queries or when GraphQL unavailable

**Current Implementation:**
- Uses REST API as primary method (simplified)
- Can be extended to full ShopifyQL via GraphQL Admin API

### Step 5: Result Explanation

The agent converts technical results into business-friendly language:

**Input:** Raw JSON data from Shopify
**Output:** Simple, actionable insights

**LLM Prompt Structure:**
```
Question + Query Result + Intent → Human-readable explanation
```

## Technology Stack

### Rails API

- **Framework**: Ruby on Rails 7.1 (API-only mode)
- **Database**: PostgreSQL
- **Authentication**: OmniAuth with Shopify OAuth2
- **HTTP Client**: HTTParty
- **Server**: Puma

### Python AI Service

- **Framework**: FastAPI
- **LLM**: OpenAI GPT-4 (configurable)
- **HTTP Client**: httpx (async)
- **Server**: Uvicorn

### External Services

- **Shopify**: REST API + GraphQL Admin API
- **OpenAI**: GPT-4 for LLM operations

## Security Considerations

### Authentication

- Shopify OAuth2 flow for secure token exchange
- Access tokens stored in PostgreSQL (encrypted in production)
- Tokens scoped to: `read_orders`, `read_products`, `read_inventory`

### API Security

- CORS configured for cross-origin requests
- Input validation on all endpoints
- Error messages don't expose sensitive information

### Data Privacy

- Store credentials isolated per store
- No customer PII stored locally
- All data fetched on-demand from Shopify

## Scalability Considerations

### Current Limitations

- Single-threaded LLM processing
- No caching of Shopify responses
- No rate limiting
- Synchronous request handling

### Future Enhancements

- **Caching**: Redis for Shopify API responses
- **Queue System**: Background job processing for long queries
- **Rate Limiting**: Protect against API abuse
- **Connection Pooling**: Optimize database connections
- **Load Balancing**: Multiple Python service instances

## Error Handling Strategy

### Rails API

- Input validation errors → 400 Bad Request
- Service unavailable → 422 Unprocessable Entity
- Internal errors → 500 Internal Server Error

### Python Service

- LLM errors → Caught and returned as user-friendly messages
- Shopify API errors → Graceful degradation with error explanation
- Query execution errors → Fallback to simpler queries

### Agent Resilience

- Try-catch blocks around each agent step
- Fallback to REST API if ShopifyQL fails
- Confidence scoring based on result quality

## Deployment Considerations

### Environment Variables

**Rails API:**
- `SHOPIFY_API_KEY`
- `SHOPIFY_API_SECRET`
- `PYTHON_SERVICE_URL`
- `DATABASE_URL`
- `SECRET_KEY_BASE`

**Python Service:**
- `OPENAI_API_KEY`
- `LLM_MODEL`

### Production Checklist

- [ ] Set up PostgreSQL database
- [ ] Configure environment variables
- [ ] Set up SSL/TLS certificates
- [ ] Configure CORS for production domains
- [ ] Set up monitoring and logging
- [ ] Implement rate limiting
- [ ] Set up error tracking (e.g., Sentry)

## Testing Strategy

### Unit Tests

- Rails: RSpec for controllers and models
- Python: pytest for agent and client logic

### Integration Tests

- End-to-end question processing
- OAuth flow testing
- Shopify API mocking

### Manual Testing

- Sample questions from requirements
- Error scenarios
- Edge cases (empty results, invalid queries)

## Performance Considerations

### LLM Latency

- GPT-4 API calls add ~2-5 seconds per question
- Consider caching common queries
- Use faster models for simple questions

### Shopify API Limits

- REST API: 2 requests/second (leaky bucket)
- GraphQL: 1000 points/second
- Implement retry logic with exponential backoff

### Database Queries

- Store credentials cached in memory (optional)
- Index on shopify_domain for fast lookups

## Future Enhancements

1. **Full ShopifyQL Support**: Implement proper GraphQL Admin API integration
2. **Conversation Memory**: Track context across multiple questions
3. **Query Validation**: Pre-validate ShopifyQL before execution
4. **Dashboard**: Visual analytics interface
5. **Scheduled Reports**: Automated insights delivery
6. **Multi-store Support**: Handle multiple stores per user
7. **Advanced Analytics**: Predictive inventory, trend analysis

