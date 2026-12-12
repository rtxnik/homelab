#!/usr/bin/env bash
# The step "Repository checks" of `gates` (.github/workflows/gates.yml) runs scripts/check.sh, most
# of a run's minutes. This script finds an earlier run of `gates` that passed that step on what this
# run checks: it prints that run and exits 0, and the step takes its result. Otherwise it exits 1,
# and the step runs scripts/check.sh (ADR 0022 of ai-agents-infra, revision of 2026-12-10).
# Only GitHub's record of the step counts, never what a run wrote:
#   - on a pull request, an earlier attempt of this run, which checked this very merge (the rerun
#     after the owner's approval); and, when the head already has the main this run merged, any run
#     for the same head (the run after an edit of the description): main only moves forward (its
#     ruleset blocks force pushes), so each of them merged an older main, which the head has too,
#     and checked the head's own tree, as this run does;
#   - anywhere else (a push to main, the release job on stable), a push run on main whose commit has
#     this commit's tree: it ran this tree's own gates.yml and check.sh, as a run here would. A
#     pull request's run never counts there, so the release still rests on a run on main.
#   GITHUB_REPOSITORY  GITHUB_EVENT_NAME  GITHUB_RUN_ID  PR_HEAD (pull requests), and gh with a
#   token that reads actions
set -euo pipefail

: "${GITHUB_REPOSITORY:?}" "${GITHUB_EVENT_NAME:?}" "${GITHUB_RUN_ID:?}"
api() { gh api "repos/$GITHUB_REPOSITORY/$1" --jq "$2"; }

if [[ "$GITHUB_EVENT_NAME" == pull_request ]]; then
  # A pull request's run checks GitHub's merge of the head into main: HEAD^1 is that main.
  runs="$GITHUB_RUN_ID"
  if [[ "$(git rev-parse -q --verify 'HEAD^2' 2>/dev/null)" == "${PR_HEAD:?}" ]] &&
     git merge-base --is-ancestor 'HEAD^1' "$PR_HEAD" 2>/dev/null; then
    runs="$(api "actions/workflows/gates.yml/runs?event=pull_request&head_sha=$PR_HEAD&per_page=30" '.workflow_runs[].id')"
  fi
else
  tree="$(git rev-parse 'HEAD^{tree}')"
  runs="$(api 'actions/workflows/gates.yml/runs?event=push&branch=main&per_page=30' '.workflow_runs[] | "\(.id) \(.head_sha)"' |
    while read -r id sha; do
      [[ "$(git rev-parse -q --verify "$sha^{tree}" 2>/dev/null)" != "$tree" ]] || echo "$id"
    done)"
fi

for id in $runs; do
  [[ "$id" =~ ^[0-9]+$ ]] || continue
  n="$(api "actions/runs/$id/jobs?filter=all&per_page=100" \
    '[.jobs[] | select(.name == "gates") | .steps[] | select(.name == "Repository checks" and .conclusion == "success")] | length')" || continue
  if [[ "$n" =~ ^[1-9] ]]; then
    echo "https://github.com/$GITHUB_REPOSITORY/actions/runs/$id"
    exit 0
  fi
done
exit 1
