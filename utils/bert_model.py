import pickle
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
from utils.preprocessing import TextPreprocessor

class BERTModel:
    def __init__(self, faq_file='faq_data.csv', model_dir='model'):
        self.faq_file = faq_file
        self.model_dir = model_dir
        self.embeddings_path = os.path.join(model_dir, 'bert_embeddings.pkl')
        self.preprocessor = TextPreprocessor()
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Lightweight BERT model
        self.faq_embeddings = None
        self.faq_data = None
        self.load_or_compute_embeddings()

    def load_or_compute_embeddings(self):
        """
        Load embeddings if they exist, otherwise compute and save them.
        """
        if os.path.exists(self.embeddings_path):
            with open(self.embeddings_path, 'rb') as f:
                self.faq_embeddings = pickle.load(f)
            print("Loaded existing BERT embeddings.")
        else:
            self.compute_embeddings()

        # Load FAQ data
        self.faq_data = pd.read_csv(self.faq_file)

    def compute_embeddings(self):
        """
        Compute BERT embeddings for the FAQ questions.
        """
        faq_data = pd.read_csv(self.faq_file)
        processed_questions = faq_data['question'].apply(self.preprocessor.preprocess).tolist()

        self.faq_embeddings = self.model.encode(processed_questions)

        # Save the embeddings
        os.makedirs(self.model_dir, exist_ok=True)
        with open(self.embeddings_path, 'wb') as f:
            pickle.dump(self.faq_embeddings, f)
        print("Computed and saved BERT embeddings.")

    def get_response(self, user_query, threshold=0.5):
        """
        Get the best matching response for the user query using BERT embeddings.
        """
        processed_query = self.preprocessor.preprocess(user_query)
        query_embedding = self.model.encode([processed_query])

        similarities = cosine_similarity(query_embedding, self.faq_embeddings).flatten()
        max_similarity = similarities.max()
        best_match_idx = similarities.argmax()

        if max_similarity >= threshold:
            response = self.faq_data.iloc[best_match_idx]['answer']
            matching_question = self.faq_data.iloc[best_match_idx]['question']
            return response, max_similarity, matching_question
        else:
            return "Sorry, I didn't understand your question.", 0.0, ""