# Setup Guide - Agentic RAG API

This guide will help you get the Agentic RAG codebase up and running.

## ✅ Prerequisites

- Python 3.8 or higher (Python 3.12.6 detected ✓)
- pip (Python package manager)

## 🚀 Quick Start

### 1. Environment Setup

A `.env` file has been created with `SIMPLE_MODE=true` for testing without API keys.

**For testing (current setup):**
- `SIMPLE_MODE=true` - Enables instant test responses
- No API keys required

**For full AI capabilities:**
- Set `SIMPLE_MODE=false` in `.env`
- Add your API keys:
  - `OPENROUTER_API_KEY` - Required for LLM functionality
  - `SERPER_API_KEY` - Required for web search (optional)
  - `OPENAI_API_KEY` - Alternative to OpenRouter (optional)

### 2. Dependencies

All dependencies are already installed! ✓

If you need to reinstall:
```bash
pip install -r requirements.txt
```

### 3. Running the Application

#### Option A: Use the Startup Scripts (Windows)

**Start both servers:**
```bash
start_all.bat
```

**Or start individually:**
- `start_server.bat` - Starts LitServe API (port 8000)
- `start_web.bat` - Starts Web Application (port 5000)

#### Option B: Manual Start

**Terminal 1 - Start LitServe API:**
```bash
python server.py
```

**Terminal 2 - Start Web Application:**
```bash
python app.py
```

### 4. Access the Application

- **Web UI:** http://localhost:5000
- **LitServe API:** http://localhost:8000

## 🧪 Testing

### Test the API directly:
```bash
python client.py --query "What is AI?"
```

### Test with simple mode:
The system is currently in SIMPLE MODE, which means:
- Instant responses (no waiting for AI agents)
- Test messages to verify the system works
- No API keys required

### Enable Full AI Mode:
1. Edit `.env` file
2. Set `SIMPLE_MODE=false`
3. Add your `OPENROUTER_API_KEY`
4. Restart the servers

## 📁 Project Structure

- `server.py` - LitServe API with CrewAI agents
- `app.py` - Flask web server for the UI
- `client.py` - Command-line client
- `static/` - Web interface (HTML, CSS, JavaScript)
- `.env` - Environment configuration

## 🔧 Troubleshooting

**Port already in use:**
- Change ports in `server.py` (line 127) and `app.py` (line 128)

**Import errors:**
- Run: `pip install -r requirements.txt`

**API not responding:**
- Make sure `server.py` is running before starting `app.py`
- Check that port 8000 is not blocked

**Simple mode not working:**
- Verify `.env` file exists and has `SIMPLE_MODE=true`

## 📝 Next Steps

1. Test the system in SIMPLE MODE (current setup)
2. When ready, add API keys and set `SIMPLE_MODE=false`
3. Explore the web UI at http://localhost:5000
4. Try the command-line client with `python client.py --query "your question"`

---

**Status:** ✅ Ready to run! All dependencies installed, `.env` configured for testing.


