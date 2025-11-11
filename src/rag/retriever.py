from typing import List, Dict, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class TfidfRetriever:
	def __init__(self, clauses: List[Dict[str, str]]):
		self.clauses = clauses
		self.vectorizer = TfidfVectorizer(
			ngram_range=(1, 2),
			min_df=1,
			max_df=0.9,
			stop_words="english",
		)
		self.doc_texts = [c["clause_text"] for c in clauses]
		self.tfidf = self.vectorizer.fit_transform(self.doc_texts)

	def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, str]]:
		q_vec = self.vectorizer.transform([query])
		sims = (self.tfidf @ q_vec.T).toarray().ravel()
		idxs = np.argsort(-sims)[:top_k]
		results = []
		for i in idxs:
			item = dict(self.clauses[i])
			item["score"] = float(sims[i])
			results.append(item)
		return results

from typing import List, Dict, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class TfidfRetriever:
	def __init__(self, clauses: List[Dict[str, str]]):
		self.clauses = clauses
		self.vectorizer = TfidfVectorizer(
			ngram_range=(1, 2),
			min_df=1,
			max_df=0.9,
			stop_words="english",
		)
		self.doc_texts = [c["clause_text"] for c in clauses]
		self.tfidf = self.vectorizer.fit_transform(self.doc_texts)  # sparse matrix

	def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, str]]:
		q_vec = self.vectorizer.transform([query])
		# cosine similarity for sparse
		sims = (self.tfidf @ q_vec.T).toarray().ravel()
		idxs = np.argsort(-sims)[:top_k]
		results = []
		for i in idxs:
			item = dict(self.clauses[i])
			item["score"] = float(sims[i])
			results.append(item)
		return results


