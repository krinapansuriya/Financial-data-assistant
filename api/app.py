
from flask import Flask, request, jsonify, render_template
from services.query_service import QueryService
import os

# Set environment variable to avoid parallelism issues with tokenizers
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# Note: We specify the template folder to be relative to the project root
app = Flask(__name__, template_folder='../templates')

@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template('index.html')

# Initialize the QueryService
try:
    query_service = QueryService()
except Exception as e:
    print(f"Error initializing QueryService: {e}")
    query_service = None

@app.route('/api/query', methods=['POST'])
def handle_query():
    """
    API endpoint to handle natural language queries for a specific user.
    Expects a JSON payload with "userId" and "query" keys.
    e.g., {"userId": "user_1", "query": "Show my top 5 expenses"}
    """
    if query_service is None:
        return jsonify({"error": "Query service is not available. Please run setup.py."}), 500

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    user_id = data.get('userId')
    query = data.get('query')

    if not user_id or not query:
        return jsonify({"error": "Missing 'userId' or 'query' in request body"}), 400

    k = data.get('k', 10)

    try:
        results = query_service.perform_query(user_id, query, k=k)
        return jsonify(results)
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        print(f"An error occurred during query processing: {e}")
        return jsonify({"error": "An internal error occurred."}), 500

if __name__ == '__main__':
    # To run this app: flask --app api/app run
    # Or in a production environment, use a WSGI server like Gunicorn.
    app.run(debug=True, port=5000)
