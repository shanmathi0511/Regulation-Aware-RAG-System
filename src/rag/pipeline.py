from typing import Dict, List

from .ingest import load_policy_documents
from .retriever import TfidfRetriever
from .governance import decide_governance


class RegulationAwareRAG:
	def __init__(self, policies_dir: str):
		self.clauses = load_policy_documents(policies_dir)
		self.retriever = TfidfRetriever(self.clauses)

	def evaluate_action(self, action: str, context: str, top_k: int = 6) -> Dict[str, object]:
		query = f"action: {action} context: {context}"
		retrieved = self.retriever.retrieve(query, top_k=top_k)
		decision = decide_governance(action, context, retrieved)
		return decision

from typing import Dict, List

from .ingest import load_policy_documents
from .retriever import TfidfRetriever
from .governance import decide_governance


class RegulationAwareRAG:
	def __init__(self, policies_dir: str):
		self.clauses = load_policy_documents(policies_dir)
		self.retriever = TfidfRetriever(self.clauses)

	def evaluate_action(self, action: str, context: str, top_k: int = 6) -> Dict[str, object]:
		query = f"action: {action} context: {context}"
		retrieved = self.retriever.retrieve(query, top_k=top_k)
		decision = decide_governance(action, context, retrieved)
		return decision


