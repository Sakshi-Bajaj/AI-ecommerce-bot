from sentence_transformers import SentenceTransformer
import numpy as np
from scipy.spatial.distance import cosine

class SimpleSemanticRouter:
    def __init__(self, routes, model_name='all-MiniLM-L6-v2', similarity_threshold=0.5):
        """
        routes: list of dicts with keys: 'name', 'utterances' (list of strings)
        model_name: sentence-transformers model to use
        similarity_threshold: minimum cosine similarity to accept a match
        """
        self.routes = routes
        self.similarity_threshold = similarity_threshold
        self.model = SentenceTransformer(f'sentence-transformers/{model_name}')
        self.route_embeddings = {}

        # Precompute embeddings for all utterances in each route
        for route in routes:
            embeddings = self.model.encode(route['utterances'], convert_to_tensor=False, show_progress_bar=False)
            self.route_embeddings[route['name']] = np.array(embeddings)

    def route(self, query):
        query_emb = self.model.encode([query], convert_to_tensor=False)[0]

        best_route = None
        best_score = -1

        # Compare query embedding against each route's utterance embeddings
        for route_name, embeddings in self.route_embeddings.items():
            # Compute cosine similarity for each utterance embedding in this route
            similarities = 1 - np.array([cosine(query_emb, emb) for emb in embeddings])
            max_sim = np.max(similarities)

            if max_sim > best_score:
                best_score = max_sim
                best_route = route_name

        if best_score >= self.similarity_threshold:
            return best_route, best_score
        else:
            return None, best_score
