from typing import List, Dict, Tuple
import re


SECTION_REGEX = re.compile(r"^\s*Section\s+(\d+(?:\.\d+)*)\s+(.*)$", re.IGNORECASE)


def split_into_clauses(text: str) -> List[Dict[str, str]]:
	"""
	Splits a policy document into clauses based on 'Section X[.Y] Title' headings.
	Returns a list of dicts with: {section_id, section_title, clause_text, reference}
	"""
	lines = text.splitlines()
	current_section_id = None
	current_section_title = None
	current_buffer: List[str] = []
	clauses: List[Dict[str, str]] = []

	def flush_buffer():
		nonlocal clauses, current_section_id, current_section_title, current_buffer
		body = "\n".join([ln for ln in current_buffer]).strip()
		if not body:
			return
		reference = f"{current_section_title or 'Unnamed'}"
		if current_section_id:
			reference = f"Section {current_section_id}"
			if current_section_title:
				reference = f"Section {current_section_id} {current_section_title}".strip()
		clauses.append(
			{
				"section_id": current_section_id or "",
				"section_title": current_section_title or "",
				"clause_text": body,
				"reference": reference,
			}
		)
		current_buffer = []

	for ln in lines:
		m = SECTION_REGEX.match(ln)
		if m:
			flush_buffer()
			current_section_id = m.group(1).strip()
			current_section_title = m.group(2).strip()
			continue
		current_buffer.append(ln)

	flush_buffer()

	result: List[Dict[str, str]] = []
	for c in clauses:
		sentences = sentence_split(c["clause_text"])
		for s in sentences:
			if not s.strip():
				continue
			result.append(
				{
					"section_id": c["section_id"],
					"section_title": c["section_title"],
					"clause_text": s.strip(),
					"reference": f"{c['section_title'] or 'Policy'}".strip()
					if not c["section_id"]
					else f"Section {c['section_id']}",
				}
			)
	return result


def sentence_split(text: str) -> List[str]:
	"""
	Simple sentence splitter that works well for policy prose, avoiding extra deps.
	"""
	chunks = re.split(r"(?<=[\.\?\!])\s+(?=[A-Z0-9])", text.strip())
	return [c.strip() for c in chunks if c.strip()]


def cosine_similarity(a, b) -> float:
	den = (float((a @ a) ** 0.5) * float((b @ b) ** 0.5)) or 1e-12
	return float(a @ b) / den

from typing import List, Dict, Tuple
import re


SECTION_REGEX = re.compile(r"^\s*Section\s+(\d+(?:\.\d+)*)\s+(.*)$", re.IGNORECASE)


def split_into_clauses(text: str) -> List[Dict[str, str]]:
	"""
	Splits a policy document into clauses based on 'Section X[.Y] Title' headings.
	Returns a list of dicts with: {section_id, section_title, clause_text, reference}
	"""
	lines = text.splitlines()
	current_section_id = None
	current_section_title = None
	current_buffer: List[str] = []
	clauses: List[Dict[str, str]] = []

	def flush_buffer():
		nonlocal clauses, current_section_id, current_section_title, current_buffer
		body = "\n".join([ln for ln in current_buffer]).strip()
		if not body:
			return
		reference = f"{current_section_title or 'Unnamed'}"
		if current_section_id:
			reference = f"Section {current_section_id}"
			if current_section_title:
				reference = f"Section {current_section_id} {current_section_title}".strip()
		clauses.append(
			{
				"section_id": current_section_id or "",
				"section_title": current_section_title or "",
				"clause_text": body,
				"reference": reference,
			}
		)
		current_buffer = []

	for ln in lines:
		m = SECTION_REGEX.match(ln)
		if m:
			# new section starts, flush previous
			flush_buffer()
			current_section_id = m.group(1).strip()
			current_section_title = m.group(2).strip()
			continue
		current_buffer.append(ln)

	# flush last buffer
	flush_buffer()

	# post-process: split long bodies into sentence-level clauses
	result: List[Dict[str, str]] = []
	for c in clauses:
		sentences = sentence_split(c["clause_text"])
		for s in sentences:
			if not s.strip():
				continue
			result.append(
				{
					"section_id": c["section_id"],
					"section_title": c["section_title"],
					"clause_text": s.strip(),
					"reference": f"{c['section_title'] or 'Policy'}".strip()
					if not c["section_id"]
					else f"Section {c['section_id']}",
				}
			)
	return result


def sentence_split(text: str) -> List[str]:
	"""
	Simple sentence splitter that works well for policy prose, avoiding extra deps.
	"""
	# split on period/question/exclamation followed by space or EOL, keep abbreviations basic
	chunks = re.split(r"(?<=[\.\?\!])\s+(?=[A-Z0-9])", text.strip())
	return [c.strip() for c in chunks if c.strip()]


def cosine_similarity(a, b) -> float:
	# expects numpy 1D arrays
	den = (float((a @ a) ** 0.5) * float((b @ b) ** 0.5)) or 1e-12
	return float(a @ b) / den


