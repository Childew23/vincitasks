import ast
from pathlib import Path


def test_search_sql_injection(client):
    """Une payload d'injection SQL ne doit renvoyer aucune tâche."""
    client.post("/tasks", json={"title": "Tâche confidentielle"})
    resp = client.get("/tasks/search", query_string={"q": "' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_import_yaml_deserialization_rce(client):
    """Un document YAML contenant un tag Python dangereux doit être refusé (400)."""
    malicious_yaml = "- !!python/object/apply:os.system ['echo pwned']"
    resp = client.post(
        "/tasks/import",
        data=malicious_yaml,
        content_type="application/x-yaml",
    )
    assert resp.status_code == 400
    assert client.get("/tasks").get_json() == []


def test_wsgi_no_debug_and_no_bind_all_interfaces():
    """wsgi.py ne doit ni activer debug=True ni écouter sur 0.0.0.0."""
    wsgi_path = Path(__file__).resolve().parent.parent / "wsgi.py"
    tree = ast.parse(wsgi_path.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg == "debug":
                    assert not (
                        isinstance(kw.value, ast.Constant) and kw.value.value is True
                    ), "debug=True détecté dans wsgi.py"
                if kw.arg == "host":
                    assert not (
                        isinstance(kw.value, ast.Constant)
                        and kw.value.value == "0.0.0.0"
                    ), "host='0.0.0.0' détecté dans wsgi.py"
