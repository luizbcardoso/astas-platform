#!/bin/sh
# E2-11: renders every ```mermaid block of the Markdown docs with mermaid-cli; any syntax error fails.
set -eu
image="minlag/mermaid-cli:12.0.1"
files=$(grep -rl '```mermaid' --include='*.md' README.md docs)
count=0
for file in $files; do
  docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/data:ro "$image" -i "/data/$file" -o "/tmp/out.md" -q
  blocks=$(grep -c '```mermaid' "$file")
  count=$((count + blocks))
  echo "ok $file ($blocks)"
done
echo "mermaid: $count diagrams rendered without errors"
