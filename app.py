from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline

# Initialize Flask app
app = Flask(__name__)
# Enable CORS (Cross-Origin Resource Sharing)
CORS(app) 

# Initialize a pre-trained, powerful sentiment analysis model
# This model (cardiffnlp/twitter-roberta-base-sentiment-latest) is trained 
# on millions of tweets and understands context, slang, and misspellings much better.
# It will be downloaded the first time you run the app.
print("Loading AI model... This may take a moment.")
sentiment_pipeline = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
print("AI Model Loaded. Server is ready.")


# Define the API endpoint
@app.route('/analyze', methods=['POST'])
def analyze_sentiment():
    # Get the text from the JSON request body
    data = request.get_json()
    if 'text' not in data:
        return jsonify({'error': 'Missing "text" field'}), 400

    text_to_analyze = data['text']

    # Truncate text if it's too long for the model (max 512 tokens)
    if len(text_to_analyze) > 512:
         text_to_analyze = text_to_analyze[:512]

    try:
        # Analyze sentiment
        result = sentiment_pipeline(text_to_analyze)[0]

        # The model outputs 'positive', 'negative', or 'neutral'
        # We map the label to our existing format.
        sentiment = result['label']
        score = result['score']

        # Adjust score polarity (e.g., negative labels should have negative scores)
        if sentiment == 'negative':
            score = -score
        elif sentiment == 'neutral':
            # Center neutral score around 0
            score = score - 0.5 

        # Return the result as JSON
        return jsonify({
            'text': text_to_analyze,
            'sentiment': sentiment,
            'score': score # This score is now the model's "confidence"
        })

    except Exception as e:
        print(f"Error during analysis: {e}")
        return jsonify({'error': 'Failed to analyze text.'}), 500


# Run the app
if __name__ == '__main__':
    # Run on port 5000 in debug mode
    # We turn debug=False because the model loading is slow
    app.run(host='0.0.0.0', port=5000)
