# Tome adaptation provenance

Design reference: [Tome](https://github.com/chicken-noodle-chris/tome/tree/bfbfa745e24d2aa4cbef10d2e45fd4c96ec768a8),
pinned commit `bfbfa745e24d2aa4cbef10d2e45fd4c96ec768a8`.

Prompt Maker adopts selective source-first ingestion, index-first retrieval,
lexical BM25 ranking, exact-byte hashes, overlap and contradiction review, and
bounded maintenance ideas. Its helper is a small original implementation for
Prompt Maker's existing storage and approval contracts. Tome itself is not
installed, imported, or bundled. No Tome frontend dependencies are included.

The full runtime was not transferred: Tome's flat frontmatter, closed types,
wikilink graph, Claude hooks, backlog commands, automatic query logs, and Git
pull/commit/push behavior conflict with this OKF wiki and its approvals. Tome's
prose immutability convention also lacks source receipt verification. Prompt
Maker adds explicit retained source/transcript identity and checks.

Relevant source locations are `src/tome_cli/search.py`, `src/tome_cli/lib.py`,
`src/tome_cli/lint.py`, `src/tome_cli/cli.py`, and the `ingest`, `query`, and
`retrospect` skills. This provenance records inspiration, not evidence that
Tome or Prompt Maker validates source truth or task completeness automatically.

Tome's MIT notice is retained below for transparent attribution:

MIT License

Copyright (c) 2026 chicken-noodle-chris

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
