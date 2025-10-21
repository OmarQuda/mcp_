# Quick Start Guide

Get your MCP Client-Server running in minutes!

## 🚀 Local Development

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
# Required: Groq API Key
GROQ_API_KEY=your_groq_api_key_here

# Required: API Endpoints
GENERAL_BASE_URL=https://your-api.com/general
STRATEGIC_BASE_URL=https://your-api.com/strategicanalysis

# Required: API Credentials
API_USERNAME=your_username
API_PASSWORD=your_password

# Optional
GROQ_MODEL=llama-3.3-70b-versatile
MAX_TURNS=10
```

### 3. Run the Application

#### Option A: Web Interface (Recommended)

```bash
python app.py
```

Then open your browser to: **http://localhost:8000**

You'll see a beautiful chat interface where you can interact with your MCP server!

#### Option B: Command Line Interface

```bash
cd mcp-client
uv run python client.py ../db_chat/db.py
```

Type your queries interactively in the terminal.

### 4. Test It Out

Try these example queries:
- "What is the institute about?"
- "List the latest 5 strategic plans"
- "Show me the strategic map"
- "What tools are available?"

## 🌐 Deploy to Render

### Quick Deploy (3 minutes)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. **Deploy on Render**
   - Go to https://dashboard.render.com
   - Click "New +" → "Blueprint"
   - Connect your GitHub repo
   - Render detects `render.yaml` automatically
   - Add your environment variables
   - Click "Apply"

3. **Access Your Deployment**
   - Your app will be live at: `https://your-service.onrender.com`
   - Open it in your browser to use the web interface!

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md)

## 📚 API Endpoints

Once running, you have access to:

### Web Interface
- **GET /** - Beautiful chat interface

### API Endpoints
- **GET /health** - Check if server is running
- **GET /tools** - List available MCP tools
- **POST /query** - Send a query to the system
- **GET /docs** - Interactive API documentation (Swagger UI)

### Example API Usage

```bash
# Health check
curl http://localhost:8000/health

# List tools
curl http://localhost:8000/tools

# Send a query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the institute about?"}'
```

Or use Python:

```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"query": "List the latest 5 strategic plans"}
)

print(response.json()["response"])
```

## 🔧 How It Works

```
User Input (Browser/API)
        ↓
    FastAPI Server (app.py)
        ↓
    MCP Client (client.py)
        ↓
    Groq LLM (decides if tools needed)
        ↓
    MCP Server (db.py - subprocess via stdio)
        ↓
    External API (fetches data)
        ↓
    Response flows back to user
```

**Key Point**: When you run `python app.py`, it:
1. Starts the FastAPI web server
2. Automatically spawns the MCP server (`db.py`) as a subprocess
3. They communicate via stdin/stdout (stdio)
4. Everything works seamlessly!

## 📁 Project Structure

```
.
├── app.py                  # ⭐ Main entry point (FastAPI server)
├── requirements.txt        # Python dependencies
├── render.yaml            # Render deployment config
├── static/
│   └── index.html         # Web interface
├── db_chat/               # MCP Server
│   ├── db.py             # Server implementation
│   └── external_api_service.py
└── mcp-client/            # MCP Client
    ├── client.py         # Client implementation
    └── llm_service.py    # LLM integration
```

## 🐛 Troubleshooting

### "Module not found"
```bash
pip install -r requirements.txt
```

### "MCP client not initialized"
Check your `.env` file has all required variables.

### Server won't start
Make sure port 8000 is not already in use:
```bash
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000
```

### Can't connect to external API
Verify your `GENERAL_BASE_URL`, `STRATEGIC_BASE_URL`, and credentials in `.env`

## 💡 Tips

1. **Use the web interface** - It's the easiest way to interact
2. **Check /docs** - FastAPI provides automatic interactive docs
3. **Monitor logs** - Watch the terminal for useful debug info
4. **Test locally first** - Make sure everything works before deploying

## 🎉 You're Ready!

Start the server and visit http://localhost:8000 to see your MCP client in action!

For more details:
- Full deployment guide: [DEPLOYMENT.md](DEPLOYMENT.md)
- Architecture details: [README.md](README.md)

