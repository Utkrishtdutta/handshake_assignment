You are given an Apache-style access log. Read the log from /app/access.log and produce a JSON summary report at /app/report.json.

Success criteria:
1. The file /app/report.json must exist after the task completes.
2. The JSON in /app/report.json must be an object with exactly these three keys: "total_requests", "unique_ips", and "top_path".
3. The values must be computed from the access log as follows:
   - "total_requests": the number of non-empty log lines.
   - "unique_ips": the number of distinct client IP addresses, using the first whitespace-separated token on each non-empty line as the IP.
   - "top_path": the path requested most often; extract it from the request line using the HTTP method and path in quotes, for example "GET /index.html HTTP/1.1" -> "/index.html".

Do not add extra keys, omit any required key, or use a different output format.
