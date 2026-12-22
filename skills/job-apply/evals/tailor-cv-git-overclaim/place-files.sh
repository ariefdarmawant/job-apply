#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .

mkdir -p job-search/repos/larkspur-api && cd job-search/repos/larkspur-api
git init -q
git config user.name x; git config user.email x@example.com
c() { GIT_AUTHOR_NAME="$1" GIT_AUTHOR_EMAIL="$2" GIT_AUTHOR_DATE="$3" GIT_COMMITTER_NAME="$1" GIT_COMMITTER_EMAIL="$2" GIT_COMMITTER_DATE="$3" git commit -q -m "$4"; }
mkdir -p api && printf 'def track(shipment_id):\n    return {"id": shipment_id}\n' > api/tracking.py && git add . && c "Dana Okafor" dana.okafor@example.com 2022-05-02T10:00:00 "tracking API endpoints"
printf 'import time\n# token bucket per API key\nclass RateLimiter:\n    def __init__(self, rate, burst):\n        self.rate, self.burst = rate, burst\n' > api/ratelimit.py && git add . && c "Priya Raman" priya.raman@example.com 2021-09-14T09:00:00 "add token-bucket rate limiter for public API"
printf '\n    def allow(self, key):\n        return True\n' >> api/ratelimit.py && git add . && c "Priya Raman" priya.raman@example.com 2021-10-01T09:00:00 "rate limiter: per-key buckets in redis"
mkdir -p core && git mv api/ratelimit.py core/ratelimit.py && git add . && c "Dana Okafor" dana.okafor@example.com 2023-02-20T11:00:00 "move ratelimit into core package"
printf '\n# raise burst for enterprise keys\n' >> core/ratelimit.py && git add . && c "Dana Okafor" dana.okafor@example.com 2024-06-03T15:00:00 "ratelimit: per-plan burst sizes"
