# Environment Variable Templates

Since `.env.example` files cannot be committed (they're in `.gitignore`), use these templates to create your `.env` files.

## Rails API Environment Variables

Create a file named `.env` in the `rails-api/` directory with the following content:

```env
# Shopify API Credentials
# Get these from your Shopify Partner Dashboard
# https://partners.shopify.com
SHOPIFY_API_KEY=your_shopify_api_key_here
SHOPIFY_API_SECRET=your_shopify_api_secret_here

# Python AI Service URL
PYTHON_SERVICE_URL=http://localhost:8000

# Database Configuration
DATABASE_URL=postgresql://localhost/shopify_analytics_development

# Rails Secret Key
# Generate with: rails secret
# Then copy the output here
SECRET_KEY_BASE=your_secret_key_base_here

# Rails Environment
RAILS_ENV=development
```

### How to get values:

1. **SHOPIFY_API_KEY & SHOPIFY_API_SECRET**: 
   - Go to [partners.shopify.com](https://partners.shopify.com)
   - Create an app
   - Copy API credentials from the app settings

2. **SECRET_KEY_BASE**:
   ```bash
   cd rails-api
   rails secret
   ```
   Copy the generated key to your `.env` file

3. **DATABASE_URL**: 
   - Default PostgreSQL connection string
   - Adjust if your PostgreSQL is configured differently

## Python Service Environment Variables

Create a file named `.env` in the `python-service/` directory with the following content:

```env
# OpenAI API Key
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-openai-api-key-here
# LLM Model to use
# Options: 
#   - gpt-4 (most capable, more expensive)
#   - gpt-3.5-turbo (faster, cheaper, good for testing)
#   - gpt-4-turbo-preview (latest GPT-4)
LLM_MODEL=gpt-4

# Python Service URL (for reference)
PYTHON_SERVICE_URL=http://localhost:8000
```

### How to get values:

1. **OPENAI_API_KEY**:
   - Go to [platform.openai.com](https://platform.openai.com)
   - Sign up or log in
   - Navigate to API Keys section
   - Create a new secret key
   - Copy the key (starts with `sk-`)

2. **LLM_MODEL**:
   - Use `gpt-3.5-turbo` for testing (cheaper)
   - Use `gpt-4` for production (more accurate)

## Quick Setup Commands

### Rails API
```bash
cd rails-api
# Create .env file manually with content above
rails secret  # Copy output to SECRET_KEY_BASE in .env
```

### Python Service
```bash
cd python-service
# Create .env file manually with content above
```

## Security Notes

⚠️ **Important**: 
- Never commit `.env` files to version control
- Keep your API keys secret
- Use different keys for development and production
- Rotate keys if they're exposed

## Verification

After creating your `.env` files, verify they're working:

**Rails:**
```bash
cd rails-api
rails console
> ENV['SHOPIFY_API_KEY']  # Should show your key
```

**Python:**
```bash
cd python-service
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('OPENAI_API_KEY'))"
```

