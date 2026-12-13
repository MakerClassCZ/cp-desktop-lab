#!/bin/sh
# What a merge of upstream would meet, without merging: the files changed both here and there since
# the last merge with upstream's commits on each, and the port's changes outside ports/desktop that
# DEVELOPMENT.md's table does not list. Fails when one is not listed.
# Usage: ports/desktop/tools/upstream-overlap.sh [UPSTREAM]   (default upstream/main, fetched before)
UPSTREAM=${1:-upstream/main}
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 2
BASE=$(git merge-base HEAD "$UPSTREAM") || exit 2
DOC=ports/desktop/DEVELOPMENT.md
echo "here      $(git log -1 --format='%h %cs %s' HEAD)"
echo "upstream  $(git log -1 --format='%h %cs %s' "$UPSTREAM")"
echo "base      $(git log -1 --format='%h %cs' "$BASE"), upstream $(git rev-list --count "$BASE..$UPSTREAM") commits ahead"
ours=$(git diff --name-only "$BASE" HEAD -- . ':!ports/desktop')
theirs=$(git diff --name-only "$BASE" "$UPSTREAM")
echo
echo "changed on both sides:"
for f in $ours; do
    if echo "$theirs" | grep -qxF "$f"; then
        echo "  $f"
        git log --format='      %h %cs %s' "$BASE..$UPSTREAM" -- "$f"
    fi
done
# Listed: the file's path or a directory above it (with its slash) is in the document.
unlisted=""
for f in $ours; do
    p=$f
    while [ "$p" != . ]; do
        grep -qF "\`$p\`" "$DOC" && continue 2
        p=$(dirname "$p")
        grep -qF "\`$p/\`" "$DOC" && continue 2
    done
    unlisted="$unlisted $f"
done
if [ -n "$unlisted" ]; then
    echo
    echo "changed outside the port, not in $DOC:"
    printf '  %s\n' $unlisted
    exit 1
fi
