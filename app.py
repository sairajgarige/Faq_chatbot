from flask import Flask, render_template, request, jsonify
import logging
from utils.tfidf_model import TFIDFModel
from utils.bert_model import BERTModel
from utils.database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)

# Initialize models and database
tfidf_model = TFIDFModel()
bert_model = BERTModel()
db_manager = DatabaseManager()

@app.route('/')
def index():
    """
    Render the homepage.
    """
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """
    Handle chat requests and return bot responses.
    """
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        method = data.get('method', 'tfidf')

        if not user_message:
            return jsonify({'error': 'Empty message'}), 400

        # Get response based on selected method
        if method == 'bert':
            response, similarity, matching_question = bert_model.get_response(user_message)
        else:
            response, similarity, matching_question = tfidf_model.get_response(user_message)

        # Log the interaction to database
        db_manager.log_interaction(user_message, response, similarity, method)

        return jsonify({
            'response': response,
            'similarity': similarity,
            'matching_question': matching_question
        })

    except Exception as e:
        logging.error(f"Error in chat endpoint: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.teardown_appcontext
def close_db_connection(exception):
    """
    Close database connection when app context is torn down.
    """
    db_manager.close()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)