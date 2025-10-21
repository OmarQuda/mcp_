# Deployment Guide for Render

This guide will help you deploy the MCP Client-Server system to Render.

## Prerequisites

1. A GitHub account
2. A Render account (free tier works)
3. Your API credentials:
   - `GROQ_API_KEY`
   - `GENERAL_BASE_URL`
   - `STRATEGIC_BASE_URL`
   - `API_USERNAME`
   - `API_PASSWORD`

## Step-by-Step Deployment

### 1. Push Code to GitHub

```bash
# Initialize git repository (if not already done)
git init
git add .
git commit -m "Initial commit: MCP client-server for Render"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### 2. Deploy to Render

#### Option A: Using render.yaml (Automatic - Recommended)

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click **"New +"** → **"Blueprint"**
3. Connect your GitHub repository
4. Render will detect `render.yaml` automatically
5. Click **"Apply"**
6. Add your environment variables:
   - Go to your service → **Environment**
   - Add each required variable:
     ```
     GROQ_API_KEY=your_actual_key
     GENERAL_BASE_URL=https://your-api.com/general
     STRATEGIC_BASE_URL=https://your-api.com/strategicanalysis
     API_USERNAME=your_username
     API_PASSWORD=your_password
     ```
7. Click **"Save Changes"**
8. Render will automatically deploy!

#### Option B: Manual Setup

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Configure the service:
   - **Name**: `mcp-client-service` (or your choice)
   - **Environment**: `Python`
   - **Region**: Choose closest to you
   - **Branch**: `main`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. Under **Advanced**:
   - **Python Version**: `3.13.0`
6. Add **Environment Variables** (see above)
7. Click **"Create Web Service"**

### 3. Monitor Deployment

1. Watch the deployment logs in Render dashboard
2. Look for these key messages:
   ```
   🚀 Starting MCP Client Service...
   ✅ Connected to MCP server successfully!
   ```
3. Once deployed, you'll get a URL like: `https://your-service.onrender.com`

### 4. Test Your Deployment

#### Using curl:
```bash
# Health check
curl https://your-service.onrender.com/health

# List tools
curl https://your-service.onrender.com/tools

# Send a query
curl -X POST https://your-service.onrender.com/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the institute about?"}'
```

#### Using Python:
```python
import requests

base_url = "https://your-service.onrender.com"

# Health check
response = requests.get(f"{base_url}/health")
print(response.json())

# Send a query
response = requests.post(
    f"{base_url}/query",
    json={"query": "List the latest 5 strategic plans"}
)
print(response.json()["response"])
```

#### Using the browser:
- Visit: `https://your-service.onrender.com/`
- Visit: `https://your-service.onrender.com/docs` (Interactive API docs)

## Architecture on Render

```
┌─────────────────────────────────────────┐
│  Render Web Service                     │
│  (Public URL: your-app.onrender.com)   │
│                                         │
│  ├─ app.py (FastAPI Server)             │
│  │   ├─ HTTP Endpoint /query            │
│  │   ├─ Receives queries from users     │
│  │   ├─ Uses MCP Client internally      │
│  │   └─ Returns responses               │
│  │                                       │
│  └─ Client spawns Server as subprocess: │
│      ├─ db.py (MCP Server)              │
│      │   └─ Communicates via stdio      │
│      └─ Provides tools to client        │
└─────────────────────────────────────────┘
         ↑                        ↓
    HTTP Requests           HTTP Responses
         ↑                        ↓
    Your Application/Browser/API Client
```

## Environment Variables Explained

| Variable | Example | Description |
|----------|---------|-------------|
| `GROQ_API_KEY` | `gsk_xxx...` | Your Groq API key for LLM |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | LLM model (optional) |
| `GENERAL_BASE_URL` | `https://api.example.com/general` | Base URL for general API |
| `STRATEGIC_BASE_URL` | `https://api.example.com/strategic` | Base URL for strategic API |
| `API_USERNAME` | `your_username` | Username for API authentication |
| `API_PASSWORD` | `your_password` | Password for API authentication |
| `MAX_TURNS` | `10` | Max conversation history (optional) |
| `PORT` | `10000` | Port (Render sets this automatically) |

## Troubleshooting

### Service fails to start

**Check logs for**:
- Missing environment variables
- Python version mismatch
- Dependency installation errors

**Solution**: Verify all environment variables are set correctly in Render dashboard.

### "MCP client not initialized"

**Cause**: Server subprocess failed to start

**Check**:
1. Render logs for error messages
2. Environment variables are correct
3. API endpoints are accessible

### Requests timeout

**Cause**: External API calls taking too long

**Solutions**:
1. Check your API credentials
2. Verify API endpoints are accessible from Render
3. Consider increasing timeout in `external_api_service.py`

### "No module named 'X'"

**Cause**: Missing dependency

**Solution**: Add the package to `requirements.txt` and redeploy

## Free Tier Limitations

Render's free tier:
- ✅ Sufficient for testing and low-traffic use
- ⚠️ Service spins down after 15 minutes of inactivity
- ⚠️ Cold starts take ~30-60 seconds
- ⚠️ 750 hours/month free (enough for continuous running)

**To avoid cold starts**: Upgrade to a paid plan ($7/month minimum)

## Updating Your Deployment

1. Make changes to your code
2. Commit and push to GitHub:
   ```bash
   git add .
   git commit -m "Your update message"
   git push
   ```
3. Render will automatically detect the push and redeploy!

## Monitoring

### View Logs
1. Go to Render Dashboard
2. Click on your service
3. Click **"Logs"** tab
4. Monitor real-time logs

### Check Metrics
1. Click **"Metrics"** tab
2. View:
   - CPU usage
   - Memory usage
   - Request count
   - Response times

## Security Notes

1. **Never commit `.env` file** to GitHub
2. **Always use environment variables** for secrets
3. **Consider adding authentication** to your API endpoints
4. **Use HTTPS** (Render provides this automatically)

## Next Steps

- [ ] Add authentication to your API
- [ ] Implement rate limiting
- [ ] Add logging and monitoring
- [ ] Set up alerts for errors
- [ ] Create a frontend to interact with the API

## Support

- Render Docs: https://render.com/docs
- MCP Docs: https://spec.modelcontextprotocol.io/
- FastAPI Docs: https://fastapi.tiangolo.com/

---

**You're all set!** 🎉 Your MCP client-server is now deployed and accessible worldwide.

