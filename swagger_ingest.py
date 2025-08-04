import json
from openapi_spec_validator import validate_spec

def parse_swagger(swagger_path):
    """
    Parse Swagger/OpenAPI JSON and return a list of endpoint documents.
    Each document is a dict with 'id', 'text', and 'metadata'.
    """
    with open(swagger_path, 'r') as f:
        spec = json.load(f)
    validate_spec(spec)
    docs = []
    paths = spec.get('paths', {})
    n=0
    for path, methods in paths.items():
        for method, details in methods.items():
            summary = details.get('summary', '')
            description = details.get('description', '')
            params = details.get('parameters', [])
            param_str = ", ".join([f"{p.get('name')} ({p.get('in')})" for p in params])
            doc_text = f"Endpoint: {path}\nMethod: {method.upper()}\nSummary: {summary}\nDescription: {description}\nParameters: {param_str}"
            safe_path = path.replace("\\", "_").replace(" ", "_")

            # Construct the ID safely
            doc_id = f"{method.upper()}_{safe_path}"
            docs.append({
                'id': doc_id,
                'text': doc_text,
                'metadata': {'path': path, 'method': method.upper()}
            })
            n+=1
    return docs 