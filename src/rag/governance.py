from typing import List, Dict, Tuple
import re


NEGATION_MARKERS = [
	"prohibited",
	"not allowed",
	"may not",
	"must not",
	"is prohibited",
	"are prohibited",
	"no unapproved",
]

CONDITIONAL_ALLOW_MARKERS = [
	"unless",
	"if",
	"only if",
	"provided that",
	"subject to",
]

CONTROL_HINTS = [
	("encrypt", "Encrypt data at rest and in transit."),
	("encryption", "Encrypt data at rest and in transit."),
	("consent", "Obtain explicit consent for data processing."),
	("processor", "Use a verified and approved data processor with a signed DPA."),
	("access", "Restrict access based on least privilege and review regularly."),
	("purpose", "Limit processing strictly to the specified, legitimate purposes."),
	("transfer", "Ensure lawful safeguards for cross-border data transfers (e.g., SCCs)."),
]

TOPIC_SUGGESTIONS = [
	("external analytics", ["Use a verified data processor.", "Encrypt data at rest and in transit.", "Obtain explicit consent for data processing."]),
	("external storage", ["Use a verified data processor.", "Encrypt data at rest and in transit.", "Restrict access based on least privilege."]),
	("cross-border", ["Implement appropriate transfer safeguards (e.g., SCCs).", "Limit data to regions meeting residency requirements."]),
]


def _contains_negation(text: str) -> bool:
	t = text.lower()
	return any(marker in t for marker in NEGATION_MARKERS)


def _contains_conditional(text: str) -> bool:
	t = text.lower()
	return any(marker in t for marker in CONDITIONAL_ALLOW_MARKERS)


def _extract_references(retrieved: List[Dict[str, str]]) -> List[str]:
	refs = []
	for r in retrieved:
		section = r.get("section_id", "")
		if section:
			refs.append(f"{r.get('source_file', 'Policy')} Section {section}")
		else:
			refs.append(r.get("source_file", "Policy"))
	seen = set()
	unique = []
	for ref in refs:
		if ref not in seen:
			unique.append(ref)
			seen.add(ref)
	return unique


def _suggest_controls_from_text(texts: List[str]) -> List[str]:
	found = []
	lower_blobs = " ".join(texts).lower()
	for key, suggestion in CONTROL_HINTS:
		if key in lower_blobs and suggestion not in found:
			found.append(suggestion)
	return found


def _suggest_topic_heuristics(action: str) -> List[str]:
	suggestions = []
	a = action.lower()
	for topic, suggs in TOPIC_SUGGESTIONS:
		if topic in a:
			for s in suggs:
				if s not in suggestions:
					suggestions.append(s)
	if any(k in a for k in ["external", "third party"]) and any(k in a for k in ["analytics", "server", "storage", "provider"]):
		for s in ["Use a verified data processor.", "Encrypt data at rest and in transit."]:
			if s not in suggestions:
				suggestions.append(s)
	return suggestions


def decide_governance(action: str, context: str, retrieved: List[Dict[str, str]]) -> Dict[str, object]:
	all_texts = [r["clause_text"] for r in retrieved]
	refs = _extract_references(retrieved)

	for r in retrieved:
		if _contains_negation(r["clause_text"]):
			reason = r["clause_text"]
			suggestions = _suggest_controls_from_text(all_texts)
			for s in _suggest_topic_heuristics(action):
				if s not in suggestions:
					suggestions.append(s)
			return {
				"decision": "Not Allowed",
				"reason": reason,
				"suggested_changes": suggestions,
				"references": refs,
			}

	conditional = any(_contains_conditional(t) for t in all_texts)
	if conditional:
		suggestions = _suggest_controls_from_text(all_texts)
		for s in _suggest_topic_heuristics(action):
			if s not in suggestions:
				suggestions.append(s)
		reason = "Allowed with conditions per referenced policy controls."
		return {
			"decision": "Needs Changes",
			"reason": reason,
			"suggested_changes": suggestions,
			"references": refs,
		}

	suggestions = _suggest_controls_from_text(all_texts)
	reason = "No explicit prohibition found in retrieved policy clauses."
	return {
		"decision": "Allowed",
		"reason": reason,
		"suggested_changes": suggestions,
		"references": refs,
	}

from typing import List, Dict, Tuple
import re


NEGATION_MARKERS = [
	"prohibited",
	"not allowed",
	"may not",
	"must not",
	"is prohibited",
	"are prohibited",
	"no unapproved",
]

CONDITIONAL_ALLOW_MARKERS = [
	"unless",
	"if",
	"only if",
	"provided that",
	"subject to",
]

CONTROL_HINTS = [
	("encrypt", "Encrypt data at rest and in transit."),
	("encryption", "Encrypt data at rest and in transit."),
	("consent", "Obtain explicit consent for data processing."),
	("processor", "Use a verified and approved data processor with a signed DPA."),
	("access", "Restrict access based on least privilege and review regularly."),
	("purpose", "Limit processing strictly to the specified, legitimate purposes."),
	("transfer", "Ensure lawful safeguards for cross-border data transfers (e.g., SCCs)."),
]

TOPIC_SUGGESTIONS = [
	("external analytics", ["Use a verified data processor.", "Encrypt data at rest and in transit.", "Obtain explicit consent for data processing."]),
	("external storage", ["Use a verified data processor.", "Encrypt data at rest and in transit.", "Restrict access based on least privilege."]),
	("cross-border", ["Implement appropriate transfer safeguards (e.g., SCCs).", "Limit data to regions meeting residency requirements."]),
]


def _contains_negation(text: str) -> bool:
	t = text.lower()
	return any(marker in t for marker in NEGATION_MARKERS)


def _contains_conditional(text: str) -> bool:
	t = text.lower()
	return any(marker in t for marker in CONDITIONAL_ALLOW_MARKERS)


def _extract_references(retrieved: List[Dict[str, str]]) -> List[str]:
	refs = []
	for r in retrieved:
		section = r.get("section_id", "")
		if section:
			refs.append(f"{r.get('source_file', 'Policy')} Section {section}")
		else:
			refs.append(r.get("source_file", "Policy"))
	# de-duplicate preserving order
	seen = set()
	unique = []
	for ref in refs:
		if ref not in seen:
			unique.append(ref)
			seen.add(ref)
	return unique


def _suggest_controls_from_text(texts: List[str]) -> List[str]:
	found = []
	lower_blobs = " ".join(texts).lower()
	for key, suggestion in CONTROL_HINTS:
		if key in lower_blobs and suggestion not in found:
			found.append(suggestion)
	return found


def _suggest_topic_heuristics(action: str) -> List[str]:
	suggestions = []
	a = action.lower()
	for topic, suggs in TOPIC_SUGGESTIONS:
		if topic in a:
			for s in suggs:
				if s not in suggestions:
					suggestions.append(s)
	# also generalize external + analytics/server keywords
	if any(k in a for k in ["external", "third party"]) and any(k in a for k in ["analytics", "server", "storage", "provider"]):
		for s in ["Use a verified data processor.", "Encrypt data at rest and in transit."]:
			if s not in suggestions:
				suggestions.append(s)
	return suggestions


def decide_governance(action: str, context: str, retrieved: List[Dict[str, str]]) -> Dict[str, object]:
	"""
	Makes a governance decision using retrieved clauses.
	- If any clause clearly prohibits, decision = Not Allowed.
	- Else if clauses indicate conditions, decision = Needs Changes, with suggestions.
	- Else decision = Allowed (by absence of prohibition).
	Returns: {decision, reason, suggested_changes, references}
	"""
	all_texts = [r["clause_text"] for r in retrieved]
	refs = _extract_references(retrieved)

	# Direct prohibition
	for r in retrieved:
		if _contains_negation(r["clause_text"]):
			reason = r["clause_text"]
			suggestions = _suggest_controls_from_text(all_texts)
			# heuristics based on action topic
			for s in _suggest_topic_heuristics(action):
				if s not in suggestions:
					suggestions.append(s)
			return {
				"decision": "Not Allowed",
				"reason": reason,
				"suggested_changes": suggestions,
				"references": refs,
			}

	# Conditional allowances
	conditional = any(_contains_conditional(t) for t in all_texts)
	if conditional:
		suggestions = _suggest_controls_from_text(all_texts)
		for s in _suggest_topic_heuristics(action):
			if s not in suggestions:
				suggestions.append(s)
		reason = "Allowed with conditions per referenced policy controls."
		return {
			"decision": "Needs Changes",
			"reason": reason,
			"suggested_changes": suggestions,
			"references": refs,
		}

	# Default allow (no explicit prohibition found)
	suggestions = _suggest_controls_from_text(all_texts)
	reason = "No explicit prohibition found in retrieved policy clauses."
	return {
		"decision": "Allowed",
		"reason": reason,
		"suggested_changes": suggestions,
		"references": refs,
	}


