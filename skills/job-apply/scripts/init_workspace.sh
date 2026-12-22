#!/bin/sh
# Create the private job-search workspace from the skill's templates. Never overwrites a file.
# Usage: init_workspace.sh [workspace]   (default: $JOB_APPLY_HOME or ~/Documents/job-applications)
# Your data lives here, outside the skill folder, so updating or sharing the skill never touches it.
set -eu
ws=${1:-${JOB_APPLY_HOME:-$HOME/Documents/job-applications}}
skill=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$ws/profile/cv-bases"

place() { # place <src> <dest>
  if [ -e "$2" ]; then echo "kept    $2"; else cp "$1" "$2"; echo "created $2"; fi
}
place "$skill/references/facts.template.md"          "$ws/profile/facts.md"
place "$skill/references/answers.template.md"        "$ws/profile/answers.md"
place "$skill/references/config.template.json"       "$ws/profile/config.json"
place "$skill/references/claims_blocklist.template.txt" "$ws/profile/claims_blocklist.txt"
place "$skill/references/ats_companies.txt"          "$ws/profile/ats_companies.txt"
if [ -e "$ws/tracker.csv" ]; then echo "kept    $ws/tracker.csv"; else
  echo "date,company,role,link,channel,track,fit,cv_file,status,next_step,notes" > "$ws/tracker.csv"
  echo "created $ws/tracker.csv"
fi
