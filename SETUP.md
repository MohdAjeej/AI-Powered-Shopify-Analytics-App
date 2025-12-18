# Detailed Setup Guide

This guide provides step-by-step instructions for setting up the Shopify AI Analytics Application.

## Prerequisites

Before starting, ensure you have:

- **Ruby 3.2.0+** installed ([rbenv](https://github.com/rbenv/rbenv) or [rvm](https://rvm.io/))
- **Python 3.11+** installed ([python.org](https://www.python.org/downloads/))
- **PostgreSQL** installed and running ([postgresql.org](https://www.postgresql.org/download/))
- **Node.js** (for some Rails dependencies)
- **Git** for version control
- **Shopify Partner Account** ([partners.shopify.com](https://partners.shopify.com))
- **OpenAI API Key** ([platform.openai.com](https://platform.openai.com/api-keys))

## Step 1: Clone/Download the Project

If using Git:
```bash
git clone <repository-url>
cd intern-software
```

Or extract the project files to your workspace.

## Step 2: Set Up Rails API

### 2.1 Navigate to Rails Directory

```bash
cd rails-api
```

### 2.2 Install Ruby Dependencies

```bash
bundle install
```

If you encounter issues:
- Ensure Ruby version matches (check with `ruby -v`)
- Install bundler: `gem install bundler`
- On macOS, you may need: `bundle config build.pg --with-pg-config=/usr/local/bin/pg_config`

### 2.3 Configure Environment Variables

Create a `.env` file in the `rails-api` directory:

**Create `rails-api/.env` with the following content:**

```env
# Shopify API Credentials
# Get these from your Shopify Partner Dashboard
SHOPIFY_API_KEY=your_shopify_api_key_here
SHOPIFY_API_SECRET=your_shopify_api_secret_here

# Python AI Service URL
PYTHON_SERVICE_URL=http://localhost:8000

# Database Configuration
DATABASE_URL=postgresql://localhost/shopify_analytics_development

# Rails Secret Key
# Generate with: rails secret
SECRET_KEY_BASE=your_secret_key_base_here

# Rails Environment
RAILS_ENV=development
```

Generate a secret key:
```bash
rails secret
```
Copy the output to `SECRET_KEY_BASE` in `.env`.

### 2.4 Set Up Database

```bash
# Create database
rails db:create

# Run migrations
rails db:migrate
```

If PostgreSQL is not running:
- **macOS**: `brew services start postgresql`
- **Linux**: `sudo systemctl start postgresql`
- **Windows**: Start PostgreSQL service from Services panel

### 2.5 Test Rails Setup

```bash
rails server
```

You should see:
```
=> Booting Puma
=> Rails 7.1.0 application starting in development
=> Run `bin/rails server --help` for more startup options
Puma starting in single mode...
* Listening on http://127.0.0.1:3000
```

Press `Ctrl+C` to stop the server.

## Step 3: Set Up Python AI Service

### 3.1 Navigate to Python Directory

Open a new terminal window:

```bash
cd python-service
```

### 3.2 Create Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3.3 Install Python Dependencies

```bash
pip install -r requirements.txt
```

If you encounter issues:
- Ensure Python 3.11+ is installed: `python --version`
- Upgrade pip: `pip install --upgrade pip`
- On some systems, use `pip3` instead of `pip`

### 3.4 Configure Environment Variables

Create a `.env` file in the `python-service` directory:

**Create `python-service/.env` with the following content:**

```env
# OpenAI API Key
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-openai-api-key-here

# LLM Model to use
# Options: gpt-4, gpt-3.5-turbo, gpt-4-turbo-preview
# gpt-3.5-turbo is cheaper for testing
LLM_MODEL=gpt-4

# Python Service URL (for reference)
PYTHON_SERVICE_URL=http://localhost:8000
```

**Getting OpenAI API Key:**
1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new secret key
5. Copy and paste into `.env`

**Note:** For testing, you can use `gpt-3.5-turbo` (cheaper) instead of `gpt-4`:
```env
LLM_MODEL=gpt-3.5-turbo
```

### 3.5 Test Python Service

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Or use the provided script (macOS/Linux):
```bash
chmod +x run.sh
./run.sh
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Test the health endpoint:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"healthy"}
```

Press `Ctrl+C` to stop the server.

## Step 4: Set Up Shopify App

### 4.1 Create Shopify Partner Account

1. Go to [partners.shopify.com](https://partners.shopify.com)
2. Sign up for a free Partner account
3. Verify your email

### 4.2 Create a New App

1. In Partner Dashboard, click "Apps"
2. Click "Create app"
3. Choose "Custom app" or "Public app" (Custom is easier for development)
4. Name your app (e.g., "AI Analytics")
5. Click "Create app"

### 4.3 Configure OAuth

1. In your app settings, go to "Configuration"
2. Set **App URL**: `http://localhost:3000`
3. Set **Allowed redirection URL(s)**:
   ```
   http://localhost:3000/api/v1/auth/shopify/callback
   http://localhost:3000/auth/shopify/callback
   ```

### 4.4 Set API Scopes

In "API scopes", enable:
- ✅ `read_orders`
- ✅ `read_products`
- ✅ `read_inventory`

### 4.5 Get API Credentials

1. Go to "API credentials" tab
2. Copy:
   - **API key** → `SHOPIFY_API_KEY` in Rails `.env`
   - **API secret key** → `SHOPIFY_API_SECRET` in Rails `.env`

### 4.6 Install App on Development Store

1. Create a development store (if you don't have one)
2. In your app settings, click "Install on development store"
3. Authorize the app

## Step 5: Start Both Services

### Terminal 1: Rails API

```bash
cd rails-api
rails server
```

### Terminal 2: Python Service

```bash
cd python-service
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Step 6: Test the Application

### 6.1 Authenticate with Shopify

Open your browser and navigate to:
```
http://localhost:3000/api/v1/auth/shopify?shop=your-store.myshopify.com
```

Replace `your-store.myshopify.com` with your actual Shopify store domain.

You'll be redirected to Shopify to authorize the app. After authorization, you'll be redirected back with a success message.

### 6.2 Ask a Question

Using curl:
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

Or using a tool like Postman or httpie:
```bash
http POST http://localhost:3000/api/v1/questions \
  store_id="your-store.myshopify.com" \
  question="What were my top 5 selling products last week?"
```

## Troubleshooting

### Rails Issues

**Problem:** `bundle install` fails
- **Solution:** Ensure Ruby version is correct: `ruby -v` should show 3.2.0+
- Try: `bundle update`

**Problem:** Database connection error
- **Solution:** Ensure PostgreSQL is running
- Check `DATABASE_URL` in `.env`
- Try: `rails db:create` again

**Problem:** Port 3000 already in use
- **Solution:** Kill the process: `lsof -ti:3000 | xargs kill` (macOS/Linux)
- Or use a different port: `rails server -p 3001`

### Python Issues

**Problem:** `pip install` fails
- **Solution:** Upgrade pip: `pip install --upgrade pip`
- Use Python 3.11+: `python3 --version`

**Problem:** OpenAI API errors
- **Solution:** Check your API key is correct
- Ensure you have credits in your OpenAI account
- Check API rate limits

**Problem:** Port 8000 already in use
- **Solution:** Change port in `run.sh` or command: `--port 8001`

### Shopify Issues

**Problem:** OAuth redirect fails
- **Solution:** Check redirect URL matches exactly in Shopify app settings
- Ensure `SHOPIFY_API_KEY` and `SHOPIFY_API_SECRET` are correct

**Problem:** "Invalid API key" error
- **Solution:** Regenerate API credentials in Shopify Partner Dashboard
- Update `.env` file with new credentials

### Connection Issues

**Problem:** Rails can't connect to Python service
- **Solution:** Ensure Python service is running on port 8000
- Check `PYTHON_SERVICE_URL` in Rails `.env`
- Test: `curl http://localhost:8000/health`

## Next Steps

- Read [README.md](README.md) for overview
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- See [SAMPLE_REQUESTS.md](SAMPLE_REQUESTS.md) for API examples

## Production Deployment

For production deployment:

1. Set up production database (PostgreSQL on cloud)
2. Configure production environment variables
3. Set up SSL/TLS certificates
4. Use process manager (PM2, systemd, etc.)
5. Configure reverse proxy (Nginx)
6. Set up monitoring and logging
7. Implement rate limiting
8. Use environment-specific secrets management

## Support

For issues or questions:
1. Check error logs in both Rails and Python services
2. Verify all environment variables are set correctly
3. Ensure all services are running
4. Test each component independently

