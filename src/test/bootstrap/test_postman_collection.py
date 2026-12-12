"""Contract checks for the Postman BDD collection, environment, and Jenkins Newman stage."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
POSTMAN_DIR = ROOT / "postman"
COLLECTION_PATH = POSTMAN_DIR / "ChambeaYa.postman_collection.json"
ENVIRONMENT_PATH = POSTMAN_DIR / "ChambeaYa.postman_environment.json"
JENKINSFILE_PATH = ROOT / "Jenkinsfile"


def test_postman_collection_is_valid_json_and_asserts_response_time():
    collection = json.loads(COLLECTION_PATH.read_text(encoding="utf-8"))
    events = collection.get("event", [])
    test_events = [event for event in events if event.get("listen") == "test"]

    assert test_events, "La colección debe definir un script 'test' global"
    script_lines = "\n".join(test_events[0].get("script", {}).get("exec", []))
    assert "pm.response.responseTime" in script_lines
    assert "max_response_ms" in script_lines


def test_postman_environment_defines_base_url_and_max_response_ms():
    environment = json.loads(ENVIRONMENT_PATH.read_text(encoding="utf-8"))
    values = {
        item["key"]: item
        for item in environment.get("values", [])
        if item.get("enabled", True)
    }

    assert "base_url" in values
    assert "max_response_ms" in values
    assert int(values["max_response_ms"]["value"]) > 0


def test_jenkinsfile_runs_newman_api_tests_against_staging():
    jenkinsfile = JENKINSFILE_PATH.read_text(encoding="utf-8")

    assert "stage('Pruebas de API (Postman/Newman)')" in jenkinsfile
    assert "postman/ChambeaYa.postman_collection.json" in jenkinsfile
    assert "postman/ChambeaYa.postman_environment.json" in jenkinsfile
    assert "reports/newman.xml" in jenkinsfile
    assert "testResults: 'reports/newman.xml'" in jenkinsfile
