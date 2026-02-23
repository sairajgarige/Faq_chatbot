import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
from utils.preprocessing import TextPreprocessor

class TFIDFModel:
    def __init__(self, faq_file='faq_data.csv', model_dir='model'):
        self.faq_file = faq_file
        self.model_dir = model_dir
        self.vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
        self.preprocessor = TextPreprocessor()
        self.vectorizer = None
        self.faq_vectors = None
        self.faq_data = None
        self.load_or_train_model()

    def load_or_train_model(self):
        """
        Load the vectorizer if it exists, otherwise train and save it.
        """
        if os.path.exists(self.vectorizer_path):
            with open(self.vectorizer_path, 'rb') as f:
                self.vectorizer = pickle.load(f)
            print("Loaded existing TF-IDF vectorizer.")
        else:
            self.train_model()

        # Load FAQ data
        self.faq_data = pd.read_csv(self.faq_file)
        self.faq_data['processed_question'] = self.faq_data['question'].apply(self.preprocessor.preprocess)
        self.faq_vectors = self.vectorizer.transform(self.faq_data['processed_question'])

    def train_model(self):
        """
        Train the TF-IDF vectorizer on the FAQ questions.
        """
        faq_data = pd.read_csv(self.faq_file)
        processed_questions = faq_data['question'].apply(self.preprocessor.preprocess)

        self.vectorizer = TfidfVectorizer()
        self.vectorizer.fit(processed_questions)

        # Save the vectorizer
        os.makedirs(self.model_dir, exist_ok=True)
        with open(self.vectorizer_path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
        print("Trained and saved TF-IDF vectorizer.")

    def get_response(self, user_query, threshold=0.1):
        """
        Get the best matching response for the user query.
        """
        processed_query = self.preprocessor.preprocess(user_query)
        query_vector = self.vectorizer.transform([processed_query])

        similarities = cosine_similarity(query_vector, self.faq_vectors).flatten()
        max_similarity = similarities.max()
        best_match_idx = similarities.argmax()

        if max_similarity >= threshold:
            response = self.faq_data.iloc[best_match_idx]['answer']
            matching_question = self.faq_data.iloc[best_match_idx]['question']
            return response, max_similarity, matching_question
        else:
            return "Sorry, I didn't understand your question.", 0.0, ""