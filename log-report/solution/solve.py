import json
import re
from collections import Counter
from pathlib import Path


def find_access_log() -> Path:
    candidates = [
        Path("/app/access.log"),
        Path("/app/environment/access.log"),
        Path.cwd() / "access.log",
        Path.cwd() / "log-report" / "environment" / "access.log",
        Path(__file__).resolve().parent.parent / "environment" / "access.log",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Could not find access.log in expected locations")


def write_report(payload: dict, output_paths: list[Path]) -> None:
    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as out:
            json.dump(payload, out)


paths, ips, total = Counter(), set(), 0
with find_access_log().open(encoding="utf-8") as handle:
    for line in handle:
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
        if m:
            paths[m.group(1)] += 1

report = {
    "total_requests": total,
    "unique_ips": len(ips),
    "top_path": paths.most_common(1)[0][0] if paths else "/",
}

output_paths = [
    Path("/app/report.json"),
    Path.cwd() / "report.json",
    Path(__file__).resolve().parent.parent / "report.json",
]
write_report(report, output_paths)
print("wrote report.json")
