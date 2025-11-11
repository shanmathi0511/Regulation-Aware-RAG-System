import json
from src.rag.pipeline import RegulationAwareRAG


def main():
	rag = RegulationAwareRAG(policies_dir="policies")

	# Example input
	input_payload = {
		"action": "Retain payment logs indefinitely for fraud analysis.",
		"context": "The organization operates within strict data compliance policies.",
	}

	result = rag.evaluate_action(
		action=input_payload["action"],
		context=input_payload["context"],
		top_k=6,
	)

	print(json.dumps(result, indent=2))


if __name__ == "__main__":
	main()


