# 100% Private Agentic RAG API

A complete AI-powered research and writing assistant using CrewAI and LitServe with a modern web interface.

## Features

✨ **Agentic AI System** - Multi-agent collaboration with researcher and writer agents  
🔒 **100% Private** - Run completely locally with Ollama or use your own API keys  
🌐 **Modern Web UI** - Beautiful dark-themed interface with glassmorphism effects  
📊 **Query History** - Track and revisit previous queries  
💾 **Export Options** - Export responses as JSON, Markdown, or Plain Text  
🎨 **Theme Toggle** - Switch between dark and light themes  
🧪 **Comprehensive Tests** - Full test suite included

## Installation

1. **Clone the repository**

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Configure environment variables**:

Rename `.env.example` to `.env` and add your API keys:

```bash
SERPER_API_KEY=your-serper-api-key
OPENAI_API_KEY=your-openai-api-key
```

4. **(Optional) Use Local LLM with Ollama**:

Download Ollama and run:

```bash
ollama pull qwen3
```

Then uncomment the `llm` lines in `server.py` to use the local model.

## Usage

### Option 1: Web UI (Recommended)

1. **Start the LitServe API server** (in one terminal):

```bash
python server.py
```

2. **Start the web application** (in another terminal):

```bash
python app.py
```

3. **Open your browser** to `http://localhost:5000`

4. **Start asking questions!** The AI agents will research and provide comprehensive answers.

### Option 2: Command Line

1. **Start the server**:

```bash
python server.py
```

2. **Run queries** (in another terminal):

```bash
python client.py --query "What is quantum computing?"
```

## Testing

Run the comprehensive test suite:

```bash
pytest test_server.py -v
```

This will run:
- Unit tests for API components
- Integration tests for agent workflows
- Error handling tests

## Architecture

- **server.py** - LitServe API with CrewAI agents (Researcher + Writer)
- **app.py** - Flask web server for the UI
- **client.py** - Command-line client
- **static/** - Modern web interface (HTML, CSS, JavaScript)
- **test_server.py** - Comprehensive test suite

## API Endpoints

### Web Application
- `GET /` - Web UI
- `POST /api/query` - Submit a query
- `GET /api/history` - Get query history
- `DELETE /api/history` - Clear history
- `GET /api/health` - Health check

### LitServe API
- `POST /predict` - Direct API access

## Troubleshooting

**Web UI shows "API Server Offline"**
- Make sure `server.py` is running on port 8000
- Check that both servers are running simultaneously

**Tests failing**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that your `.env` file is properly configured

**Slow responses**
- The AI agents perform real web searches and analysis
- Typical response time: 30-60 seconds
- Consider using a local LLM with Ollama for faster responses

## Keyboard Shortcuts (Web UI)

- `Ctrl/Cmd + Enter` - Submit query
- `Ctrl/Cmd + K` - Focus input field

## Contribution

Contributions are welcome! Please fork the repository and submit a pull request with your improvements.
