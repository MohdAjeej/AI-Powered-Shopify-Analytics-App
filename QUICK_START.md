# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

- [ ] Ruby 3.2.0+ installed
- [ ] Python 3.11+ installed
- [ ] PostgreSQL running
- [ ] Shopify Partner account
- [ ] OpenAI API key

## 1. Rails API Setup (2 minutes)

```bash
cd rails-api
bundle install
# Create .env file (see contents below)
rails db:create db:migrate
rails server
```

**Create `rails-api/.env` file:**
```env
SHOPIFY_API_KEY=your_key
SHOPIFY_API_SECRET=your_secret
PYTHON_SERVICE_URL=http://localhost:8000
DATABASE_URL=postgresql://localhost/shopify_analytics_development
SECRET_KEY_BASE=$(rails secret)
```

## 2. Python Service Setup (2 minutes)

```bash
# In a new terminal
cd python-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Create .env file (see contents below)
uvicorn app.main:app --reload
```

**Create `python-service/.env` file:**
```env
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4
```

## 3. Test It (1 minute)

```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

## Environment Variables

### rails-api/.env
```env
SHOPIFY_API_KEY=your_key
SHOPIFY_API_SECRET=your_secret
PYTHON_SERVICE_URL=http://localhost:8000
DATABASE_URL=postgresql://localhost/shopify_analytics_development
SECRET_KEY_BASE=$(rails secret)
```

### python-service/.env
```env
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4
```

## Common Issues

**Port already in use?**
- Rails: `rails server -p 3001`
- Python: `uvicorn app.main:app --port 8001`

**Database error?**
- Ensure PostgreSQL is running
- Check `DATABASE_URL` in `.env`

**Python import errors?**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`

## Next Steps

- Read [SETUP.md](SETUP.md) for detailed instructions
- Check [SAMPLE_REQUESTS.md](SAMPLE_REQUESTS.md) for API examples
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design

## Need Help?

1. Check both services are running
2. Verify environment variables
3. Check logs for errors
4. Test each service independently

