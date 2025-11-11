import json
from pathlib import Path
import streamlit as st

from src.rag.pipeline import RegulationAwareRAG


@st.cache_resource
def get_rag():
	base_dir = Path(__file__).parent
	policies_dir = str(base_dir / "policies")
	return RegulationAwareRAG(policies_dir=policies_dir)


st.set_page_config(page_title="Regulation-Aware RAG Governance", layout="centered")
st.title("Regulation-Aware RAG with Governance Agent")
st.caption("Enter an intended action and optional context. The system retrieves relevant clauses and decides allow/deny with reasoning and suggestions.")

with st.form("governance_form", clear_on_submit=False):
	action = st.text_input("Action", value="Store user data on an external analytics server.")
	context = st.text_area("Context", value="The organization operates within strict data compliance policies.", height=120)
	top_k = st.slider("Top K Clauses", min_value=3, max_value=12, value=6, step=1)
	submit = st.form_submit_button("Evaluate")

if submit:
	rag = get_rag()

	# Evaluate
	result = rag.evaluate_action(action=action, context=context, top_k=top_k)

	st.subheader("Decision")
	col1, col2 = st.columns(2)
	with col1:
		st.metric("Decision", result.get("decision", "N/A"))
	with col2:
		st.write(result.get("reason", ""))

	if result.get("suggested_changes"):
		st.subheader("Suggested Changes")
		for s in result["suggested_changes"]:
			st.markdown(f"- {s}")

	if result.get("references"):
		st.subheader("References")
		for r in result["references"]:
			st.markdown(f"- {r}")

	# Show retrieved evidence
	with st.expander("Show retrieved clauses (evidence)"):
		query = f"action: {action} context: {context}"
		retrieved = rag.retriever.retrieve(query, top_k=top_k)
		for i, r in enumerate(retrieved, start=1):
			st.markdown(f"**{i}. {r.get('source_file','Policy')} — {r.get('reference','')} (score={r.get('score',0):.3f})**")
			st.write(r.get("clause_text", ""))
			st.divider()


