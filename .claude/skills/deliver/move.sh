#!/usr/bin/env bash
# Moves the card of a ticket or pull request on the TALA Health board: move.sh <number> <column>
set -euo pipefail
[[ $# -eq 2 && $1 =~ ^[0-9]+$ ]] || { echo "Usage: move.sh <ticket number> <column>" >&2; exit 2; }

card=$(gh api graphql -F number="$1" -f query='query($number: Int!) {
  organization(login: "A-team-software") { projectV2(number: 2) { id field(name: "Status") {
    ... on ProjectV2SingleSelectField { id options { id name } } } } }
  repository(owner: "A-team-software", name: "tala-health") { issueOrPullRequest(number: $number) {
    ... on Issue { projectItems(first: 20) { nodes { id project { id } fieldValueByName(name: "Status") {
      ... on ProjectV2ItemFieldSingleSelectValue { name } } } } }
    ... on PullRequest { projectItems(first: 20) { nodes { id project { id } fieldValueByName(name: "Status") {
      ... on ProjectV2ItemFieldSingleSelectValue { name } } } } } } } }' \
  --jq '.data.organization.projectV2 as $board
    | (.data.repository.issueOrPullRequest.projectItems.nodes[]? | select(.project.id == $board.id)) as $item
    | [$board.id, $board.field.id, $item.id, ($item.fieldValueByName.name // "no column"),
       ($board.field.options | map(.name + "=" + .id) | join(";"))] | join("|")')
[[ -n $card ]] || { echo "#$1 has no card on the board" >&2; exit 1; }

IFS='|' read -r board field item before columns <<<"$card"
column=$(tr ';' '\n' <<<"$columns" | awk -F= -v name="$2" '$1 == name { print $2 }')
[[ -n $column ]] || { echo "No column \"$2\". There are: $(tr ';' '\n' <<<"$columns" | cut -d= -f1 | paste -sd, -)" >&2; exit 1; }

after=$(gh api graphql -f board="$board" -f item="$item" -f field="$field" -f column="$column" -f query='
  mutation($board: ID!, $item: ID!, $field: ID!, $column: String!) { updateProjectV2ItemFieldValue(input: {
    projectId: $board, itemId: $item, fieldId: $field, value: { singleSelectOptionId: $column } }) {
    projectV2Item { fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } } } } }' \
  --jq .data.updateProjectV2ItemFieldValue.projectV2Item.fieldValueByName.name)
echo "#$1: $before -> $after"
