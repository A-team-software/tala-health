#!/usr/bin/env bash
# Checks the syntax of the Mermaid blocks of Markdown files: check.sh <file.md> ...
# Ends with 1 when a diagram is wrong, 2 when the check could not run.
set -euo pipefail
[[ $# -gt 0 ]] || { echo "Usage: check.sh <file.md> ..." >&2; exit 2; }

node=
for candidate in "$(command -v node || true)" "$HOME"/.nvm/versions/node/*/bin/node; do
  [[ -x $candidate ]] && (( $("$candidate" -p 'process.versions.node.split(".")[0]') >= 20 )) && { node=$candidate; break; }
done
[[ -n $node ]] || { echo "Not run: needs Node.js 20 or later" >&2; exit 2; }
export PATH="$(dirname "$node"):$PATH"

tools=${TMPDIR:-/tmp}/tala-diagrams-$(id -u)
mkdir -p -m 700 "$tools"
[[ -O $tools && ! -L $tools ]] || { echo "Not run: $tools belongs to someone else" >&2; exit 2; }
if [[ ! -f $tools/ready ]]; then
  echo "Downloading Mermaid into $tools" >&2
  npm install --prefix "$tools" --no-audit --no-fund --ignore-scripts --loglevel=error mermaid@11.17.2 jsdom@26.1.0 >&2 \
    || { echo "Not run: Mermaid could not be downloaded" >&2; exit 2; }
  touch "$tools/ready"
fi

cat >"$tools/check.mjs" <<'JS'
import { readFileSync } from 'node:fs'
import { JSDOM } from 'jsdom'

const { window } = new JSDOM('')
Object.assign(globalThis, { window, document: window.document })
const mermaid = (await import('mermaid')).default

let wrong = 0
for (const file of process.argv.slice(2)) {
  const text = readFileSync(file, 'utf8').replaceAll('\r\n', '\n')
  const blocks = [...text.matchAll(/^( *)``` *mermaid[^\n]*\n([\s\S]*?)^ *```/gm)]
  const opened = [...text.matchAll(/^ *``` *mermaid/gm)].length
  if (opened > blocks.length) {
    wrong++
    console.log(`${file}: WRONG, a diagram has no closing \`\`\``)
  }
  if (!opened) console.log(`${file}: no diagram`)
  for (const block of blocks) {
    const line = text.slice(0, block.index).split('\n').length
    try {
      console.log(`${file}:${line}: ${(await mermaid.parse(block[2])).diagramType}, correct`)
    } catch (error) {
      wrong++
      console.log(`${file}:${line}: WRONG\n${error.message}`)
    }
  }
}
process.exit(wrong ? 1 : 0)
JS
"$node" "$tools/check.mjs" "$@"
