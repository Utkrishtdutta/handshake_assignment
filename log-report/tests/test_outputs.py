import json
import re
from collections import Counter
from pathlib import Path


def _find_access_log() -> Path:
    candidates = [
        Path("/app/access.log"),
        Path("/app/environment/access.log"),
        Path(__file__).resolve().parents[1] / "environment" / "access.log",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Could not find access.log in expected locations")


def _expected_report() -> dict:
    paths = Counter()
    total_requests = 0
    ips = set()
    with _find_access_log().open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            total_requests += 1
            ips.add(line.split()[0])
            match = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if match:
                paths[match.group(1)] += 1

    return {
        "total_requests": total_requests,
        "unique_ips": len(ips),
        "top_path": paths.most_common(1)[0][0] if paths else "/",
    }


def test_report_file_exists():
    """Criterion 1: /app/report.json must exist."""
    assert Path("/app/report.json").exists(), "report.json was not created"


def test_report_shape_and_keys():
    """Criterion 2: /app/report.json must be a JSON object with exactly total_requests, unique_ips, and top_path."""
    payload = json.loads(Path("/app/report.json").read_text(encoding="utf-8"))
    assert isinstance(payload, dict), "report.json must contain a JSON object"
    assert set(payload.keys()) == {"total_requests", "unique_ips", "top_path"}, "report.json keys do not match the required schema"


def test_report_values_match_the_access_log():
    """Criterion 3: /app/report.json values must match the access log exactly."""
    payload = json.loads(Path("/app/report.json").read_text(encoding="utf-8"))
    assert payload == _expected_report(), "report.json values do not match the computed access-log summary"
