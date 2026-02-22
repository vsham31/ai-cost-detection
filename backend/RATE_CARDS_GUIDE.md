# LLM Rate Cards - On-Demand Fetching Guide

This system provides multiple ways to fetch and cache LLM pricing rates from official sources.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    API Endpoints                            │
│  GET /api/rates/refresh                                     │
│  GET /api/rates/{provider}                                  │
│  GET /api/rates/cache/stats                                 │
│  POST /api/rates/cache/clear                                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              RateFetcher (with caching)                     │
│  - Checks cache first (TTL: 24 hours)                       │
│  - Fetches from official sources if expired                 │
│  - Falls back to local config.py if fetch fails             │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────┬──────────────────────────┐
│   AdvancedRateParser             │   RateUpdateScheduler    │
│  - HTML scraping (BeautifulSoup) │  - Background task       │
│  - Regex parsing                 │  - Periodic updates      │
│  - Multiple fallback strategies  │  - Configurable interval │
└──────────────────────────────────┴──────────────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- `aiohttp` - Async HTTP client
- `beautifulsoup4` - HTML parsing

### 2. Update FastAPI App (Already Done)

The `main.py` has been updated to include the rates router:

```python
from app.routes import rates
app.include_router(rates.router)
```

### 3. Optional: Enable Background Scheduler

**In `main.py`, add startup/shutdown events:**

```python
from app.services.rate_scheduler import initialize_scheduler, shutdown_scheduler

@app.on_event("startup")
async def startup_event():
    # Fetch rates every 24 hours in background
    await initialize_scheduler(interval_hours=24)

@app.on_event("shutdown")
async def shutdown_event():
    await shutdown_scheduler()
```

## API Endpoints

### 1. Fetch All Provider Rates

**GET /api/rates/refresh**

Fetch fresh rates from all providers with optional cache bypass.

**Query Parameters:**
- `force` (bool, default: false) - Bypass cache and fetch fresh data

**Example:**
```bash
# Use cache if valid
curl http://localhost:8000/api/rates/refresh

# Force fresh fetch
curl http://localhost:8000/api/rates/refresh?force=true
```

**Response:**
```json
{
  "status": "success",
  "message": "Fresh rates fetched",
  "data": {
    "openai": { "gpt-4o": { "input": 2.50, "output": 10.00 } },
    "anthropic": { "claude-3-opus": { "input": 15.00, "output": 75.00 } },
    "google": { "gemini-1.5-pro": { "input": 1.25, "output": 5.00 } },
    "cohere": { "command": { "input": 0.50, "output": 1.50 } }
  },
  "cache": {
    "openai": {
      "cached_at": "2025-02-18T10:30:45.123456",
      "age_seconds": 3600,
      "ttl_seconds": 86400,
      "valid": true
    }
  }
}
```

### 2. Fetch Single Provider Rates

**GET /api/rates/{provider}**

Fetch rates for a specific provider.

**Path Parameters:**
- `provider` - One of: `openai`, `anthropic`, `google`, `cohere`

**Query Parameters:**
- `force` (bool, default: false) - Bypass cache

**Examples:**
```bash
curl http://localhost:8000/api/rates/openai
curl http://localhost:8000/api/rates/anthropic?force=true
```

### 3. Get Cache Statistics

**GET /api/rates/cache/stats**

Check cache age, TTL, and validity for all providers.

**Example:**
```bash
curl http://localhost:8000/api/rates/cache/stats
```

**Response:**
```json
{
  "status": "success",
  "cache_stats": {
    "openai": {
      "cached_at": "2025-02-18T10:30:45.123456",
      "age_seconds": 3600,
      "ttl_seconds": 86400,
      "valid": true
    },
    "anthropic": {
      "cached_at": "2025-02-18T09:45:30.654321",
      "age_seconds": 3605,
      "ttl_seconds": 86400,
      "valid": true
    }
  },
  "default_ttl_seconds": 86400
}
```

### 4. Clear Cache

**POST /api/rates/cache/clear**

Clear rate cache for one provider or all.

**Query Parameters:**
- `provider` (string, optional) - Clear specific provider. If not provided, clears all.

**Examples:**
```bash
# Clear cache for OpenAI only
curl -X POST http://localhost:8000/api/rates/cache/clear?provider=openai

# Clear all caches
curl -X POST http://localhost:8000/api/rates/cache/clear
```

## File Structure

```
backend/app/services/
├── rate_fetcher.py      # Main fetcher with caching logic
├── rate_parser.py       # Advanced HTML parsing for rate extraction
└── rate_scheduler.py    # Background task for periodic updates

backend/app/routes/
└── rates.py            # API endpoints
```

## Features

### ✓ Smart Caching
- In-memory cache with configurable TTL (default: 24 hours)
- Check cache status with `/api/rates/cache/stats`
- Clear cache on-demand with `/api/rates/cache/clear`

### ✓ Async Fetching
- Non-blocking HTTP requests with `aiohttp`
- Concurrent fetching from multiple providers
- Timeout handling (10 seconds per request)

### ✓ Fallback Strategy
1. **Check Cache** → If valid (age < TTL), return cached data
2. **Fetch Fresh** → If cache expired, fetch from source
3. **Parse HTML** → Use BeautifulSoup for websites without APIs
4. **Use Default** → Fall back to hardcoded rates in `config.py` if fetch fails

### ✓ Background Updates
- Optional background scheduler
- Configurable update interval
- Tracks update count and failures

### ✓ Error Handling
- Graceful failures with logged warnings
- Timeout protection
- Per-provider error tracking

## Integration Examples

### Example 1: Fetch Rates in Cost Calculator

```python
from app.services.rate_fetcher import RateFetcher

async def calculate_cost(provider: str, model: str, tokens: int):
    # Get fresh rates
    rates = await RateFetcher.fetch_provider_rates(provider)
    
    if rates and model in rates:
        cost = tokens * rates[model]["input"] / 1_000_000
        return cost
    return 0
```

### Example 2: Enable Background Updates

```python
# In main.py
from app.services.rate_scheduler import initialize_scheduler, shutdown_scheduler

@app.on_event("startup")
async def startup():
    # Update rates every 12 hours
    await initialize_scheduler(interval_hours=12)

@app.on_event("shutdown")
async def shutdown():
    await shutdown_scheduler()
```

### Example 3: Frontend Usage

```javascript
// Fetch rates on page load
async function loadPricing() {
  const response = await fetch('/api/rates/refresh');
  const data = await response.json();
  
  if (data.status === 'success') {
    displayRates(data.data);
    console.log(`Rates cached: ${data.cache}`);
  }
}

// Force refresh if rates are outdated
async function refreshRates() {
  const response = await fetch('/api/rates/refresh?force=true');
  const data = await response.json();
  updateUI(data.data);
}
```

## Troubleshooting

### Rates Not Updating

1. Check cache stats:
   ```bash
   curl http://localhost:8000/api/rates/cache/stats
   ```

2. Force refresh:
   ```bash
   curl http://localhost:8000/api/rates/refresh?force=true
   ```

3. Check logs for any fetch errors

### HTML Parsing Issues

If web scraping fails:
1. Website structure may have changed
2. Update regex patterns in `rate_parser.py`
3. Fallback to `config.py` rates

### Performance

- Cache prevents excessive requests
- Default TTL: 24 hours (configurable)
- Max fetch timeout: 10 seconds per provider

## Future Improvements

- [ ] Database storage for rate history
- [ ] Rate change alerts
- [ ] Webhook notifications for price updates
- [ ] Support for additional providers
- [ ] Elasticsearch for historical rate queries
- [ ] GraphQL API for complex rate queries

## Notes

- **OpenAI**: No public API for pricing; scraping required
- **Anthropic**: Pricing stable; minimal scraping needed
- **Google**: Pricing in documentation; parsing needed
- **Cohere**: Pricing page available; moderate scraping needed

Each provider update cycle should be staggered to avoid rate limiting.
