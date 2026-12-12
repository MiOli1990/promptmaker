# Optional Quartz view

Quartz is an optional static visualization of a Prompt Maker Markdown wiki. It
is not the wiki, a source archive, or part of the governed document lifecycle.
The Markdown wiki remains authoritative and can be opened directly in
Obsidian. A Quartz site is disposable generated output.

## Current verification status

The reviewed upstream checkout is
[Quartz v5](https://github.com/jackyzha0/quartz/tree/f1fba3fc55cbf60a60a5d09c95a49c042cdab63a),
pinned at commit `f1fba3fc55cbf60a60a5d09c95a49c042cdab63a`.
It requires Node.js 22 or later and npm 10.9.2 or later. The local review
checkout was clean at that commit, but its dependencies were not installed, no
private configuration was created, and no Quartz build or preview was run.
Quartz must therefore remain unavailable unless a separately verified local
runtime and build bridge are supplied. Do not describe Quartz as installed or
working on the strength of the checkout alone.

## Compatibility contract

A future Quartz bridge may expose **build only** and must meet all of these
conditions:

1. The caller selects an explicit wiki root or an existing named wiki from the
   Prompt Maker registry. Existing workflow source-scope authorization may be
   used; Quartz does not introduce a second approval gate.
2. The bridge rejects symlinks and Windows reparse points and rejects every
   ancestor, descendant, or identical-path overlap among the wiki, Quartz
   runtime, plugin installation, staging directory, and generated site.
3. Each build uses a new dedicated staging directory. It copies only the
   Markdown notes intended for display, records relative paths, byte counts,
   and SHA-256 digests, and verifies that every staged note is byte-identical
   to its source before and after the build. It never writes into the wiki.
4. Retained source objects, receipts, and transcripts stay in Prompt Maker's
   source-preservation store. A preserved transcript is sufficient for an
   audio or video source; Quartz must not require a duplicate original media
   file. A rendered page or summary is never a substitute for the retained
   source or transcript.
5. The runtime is a separate, caller-selected checkout at the pinned commit.
   Dependency installation is an explicit setup action, never part of an
   ordinary `show` or build. Use the upstream lockfile and reviewed npm
   packages; reject Git or URL plugin sources and unexpected lockfile changes.
6. Use a private configuration with `analytics: null`, local fonts,
   `cdnCaching: false`, no remote font or CDN resource, sitemap and RSS disabled
   for the local view, and note properties configured to show the OKF source
   and traceability fields. Search and graph may be enabled only when their
   browser dependencies are bundled locally and the generated site is verified
   to contain both features without fetching remote code.
7. The bridge chooses the output path inside the new staging directory. It
   never forwards a caller-controlled Quartz `-o` path: Quartz recursively
   deletes its output before building (`quartz/build.ts`, lines 77-84 at the
   pinned commit).
8. Invoke only the reviewed build entry point. Never invoke Quartz `create`,
   `sync`, `restore`, `upgrade`/`update`, plugin installation, the TUI, or
   `build --serve`. The upstream CLI exposes those mutating commands
   (`quartz/bootstrap-cli.mjs`, lines 75-119), and its preview listens without
   a loopback host restriction (`quartz/cli/handlers.js`, lines 565-566).
9. Preview the completed static site with a separate read-only server bound to
   `127.0.0.1`, with a restrictive Content Security Policy. Do not use Quartz's
   integrated preview server.
10. Treat the build as failed unless the staged-note hashes still match, the
    expected HTML and content index exist, graph and search are actually
    present when requested, and generated HTML, CSS, and JavaScript contain no
    active remote analytics, font, script, stylesheet, image, frame, or CDN
    dependency.

These requirements deliberately override unsafe upstream defaults. The pinned
default enables Plausible analytics and Google Fonts
(`quartz.config.default.yaml`, lines 7-17), limits displayed note properties
(`quartz.config.default.yaml`, lines 225-241), and emits a cdnjs preconnect
(`quartz/components/Head.tsx`, line 60). Copying the default configuration is
not an acceptable private local setup.

## License and attribution

Quartz is MIT licensed. Preserve this notice with any distributed copy or
substantial portion of Quartz. Community plugins and locally bundled graph
dependencies retain their own notices in the external Quartz runtime; they are
not bundled into the Prompt Maker plugin.

MIT License

Copyright (c) 2021 jackyzha0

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
