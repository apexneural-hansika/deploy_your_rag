"""
Flask web application for the Agentic RAG UI.
Serves the web interface and proxies requests to the LitServe API.
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='static')
CORS(app)

# Configuration
LITSERVE_URL = os.getenv('LITSERVE_URL', 'http://localhost:8000')
QUERY_HISTORY = []

@app.route('/')
def index():
    """Serve the main UI."""
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc.)."""
    return send_from_directory('static', filename)

@app.route('/api/query', methods=['POST'])
def query():
    """
    Handle query requests from the UI and forward to LitServe API.
    """
    try:
        data = request.get_json()
        query_text = data.get('query', '')
        
        if not query_text:
            return jsonify({'error': 'Query cannot be empty'}), 400
        
        # Forward request to LitServe API
        payload = {'query': query_text}
        response = requests.post(f'{LITSERVE_URL}/predict', json=payload, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        
        # Extract the raw response
        if 'output' in result:
            if hasattr(result['output'], 'raw'):
                output_text = result['output'].raw
            elif isinstance(result['output'], dict) and 'raw' in result['output']:
                output_text = result['output']['raw']
            else:
                output_text = str(result['output'])
        else:
            output_text = str(result)
        
        # Store in history
        history_entry = {
            'id': len(QUERY_HISTORY) + 1,
            'query': query_text,
            'response': output_text,
            'timestamp': datetime.now().isoformat()
        }
        QUERY_HISTORY.append(history_entry)
        
        return jsonify({
            'success': True,
            'response': output_text,
            'timestamp': history_entry['timestamp']
        })
        
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timeout. The query is taking too long to process.'}), 504
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Cannot connect to the API server. Please ensure the server is running on port 8000.'}), 503
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An unexpected error occurred: {str(e)}'}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get query history."""
    return jsonify({
        'success': True,
        'history': QUERY_HISTORY
    })

@app.route('/api/history', methods=['DELETE'])
def clear_history():
    """Clear query history."""
    global QUERY_HISTORY
    QUERY_HISTORY = []
    return jsonify({
        'success': True,
        'message': 'History cleared'
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    try:
        # Check if LitServe API is accessible
        response = requests.get(f'{LITSERVE_URL}/health', timeout=5)
        api_status = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        api_status = 'unreachable'
    
    return jsonify({
        'web_app': 'healthy',
        'litserve_api': api_status,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Agentic RAG Web Application")
    print("=" * 60)
    print(f"📡 LitServe API URL: {LITSERVE_URL}")
    print(f"🌐 Web UI: http://localhost:5000")
    print("=" * 60)
    print("\n⚠️  Make sure the LitServe API is running on port 8000!")
    print("   Start it with: python server.py\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
