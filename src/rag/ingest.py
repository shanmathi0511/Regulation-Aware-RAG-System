from typing import List, Dict
from pathlib import Path
import os
import csv
import ast
from .utils import split_into_clauses


def _extract_urls_from_csv(csv_path: Path) -> List[str]:
	urls: List[str] = []
	with csv_path.open(newline="", encoding="utf-8", errors="ignore") as f:
		reader = csv.DictReader(f)
		for row in reader:
			cell = row.get("Policy Sources") or ""
			try:
				objs = ast.literal_eval(cell)
				for o in objs if isinstance(objs, list) else []:
					if isinstance(o, dict):
						url = o.get("Final URL") or o.get("Original URL")
						if url:
							urls.append(str(url))
			except Exception:
				continue
	return urls


def _ensure_fetched_from_csv(base: Path, fetch_limit: int = 25) -> None:
	"""
	If there are CSV policy sources and no fetched txt files yet, fetch up to fetch_limit pages.
	"""
	fetched_dir = base / "fetched"
	existing_txts = list(base.glob("*.txt")) + list(base.glob("*.md")) + list(fetched_dir.glob("*.txt"))
	if existing_txts:
		return
	csv_files = list(base.glob("*.csv"))
	if not csv_files:
		return

	# Lazy import to avoid hard dependency if not needed
	import requests
	from bs4 import BeautifulSoup

	def fetch_text(url: str) -> str:
		try:
			resp = requests.get(url, timeout=15, headers={"User-Agent": "novintrix-rag-fetch/1.0"})
			if resp.status_code != 200:
				return ""
			soup = BeautifulSoup(resp.content, "lxml")
			for tag in soup(["script", "style", "noscript"]):
				tag.decompose()
			text = soup.get_text("\n")
			lines = [ln.strip() for ln in text.splitlines()]
			return "\n".join([ln for ln in lines if ln])
		except Exception:
			return ""

	# Aggregate URLs from CSVs
	all_urls: List[str] = []
	for csv_path in csv_files:
		all_urls.extend(_extract_urls_from_csv(csv_path))

	seen = set()
	fetched = 0
	fetched_dir.mkdir(parents=True, exist_ok=True)
	for url in all_urls:
		if url in seen:
			continue
		seen.add(url)
		content = fetch_text(url)
		if content:
			base_name = f"fetched_{abs(hash(url))}"
			(out_fp := fetched_dir / f"{base_name}.txt").write_text(content, encoding="utf-8", errors="ignore")
			fetched += 1
			if fetched >= fetch_limit:
				break


def load_policy_documents(policies_dir: str) -> List[Dict[str, str]]:
	"""
	Loads policy text:
	- If .txt/.md present, ingest them (recursively)
	- If .html present, extract visible text and ingest (recursively)
	- Else, if a CSV exists, auto-fetch up to RAG_FETCH_LIMIT pages into policies/fetched/ then ingest.
	Returns a list of clauses: {section_id, section_title, clause_text, reference, source_file}
	"""
	base = Path(policies_dir)
	if not base.exists():
		raise FileNotFoundError(f"Policies directory not found: {policies_dir}")

	# Auto-fetch if only CSVs are present
	fetch_limit = int(os.environ.get("RAG_FETCH_LIMIT", "25"))
	_ensure_fetched_from_csv(base, fetch_limit=fetch_limit)

	clauses: List[Dict[str, str]] = []
	# Recursively include txt/md/html
	candidate_files = list(base.rglob("*.txt")) + list(base.rglob("*.md")) + list(base.rglob("*.html")) + list(base.rglob("*.htm"))
	# Deterministic order, then allow capping via env for speed
	candidate_files = sorted(candidate_files, key=lambda p: str(p).lower())
	max_files_env = os.environ.get("RAG_MAX_FILES", "").strip()
	if max_files_env.isdigit():
		max_files = int(max_files_env)
		if max_files > 0 and len(candidate_files) > max_files:
			candidate_files = candidate_files[:max_files]

	parse_html = os.environ.get("RAG_PARSE_HTML", "1").strip() not in ("0", "false", "False")
	for fp in candidate_files:
		suffix = fp.suffix.lower()
		if suffix in (".html", ".htm"):
			if not parse_html:
				continue
			try:
				from bs4 import BeautifulSoup  # lazy import
				content = fp.read_bytes()
				soup = BeautifulSoup(content, "lxml")
				for tag in soup(["script", "style", "noscript"]):
					tag.decompose()
				text = soup.get_text("\n")
				lines = [ln.strip() for ln in text.splitlines()]
				text = "\n".join([ln for ln in lines if ln])
			except Exception:
				continue
		else:
			text = fp.read_text(encoding="utf-8", errors="ignore")
		for clause in split_into_clauses(text):
			clauses.append({**clause, "source_file": str(fp.name)})

	if not clauses:
		raise FileNotFoundError("No ingestible policy text found. Ensure .txt/.md present or a valid CSV with URLs.")

	return clauses
