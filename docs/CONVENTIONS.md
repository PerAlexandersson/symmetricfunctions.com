# Conventions

Conventions for editing symmetricfunctions.com pages, metadata and build
code. See [`README.md`](../README.md) for building and [`AGENTS.md`](../AGENTS.md) for
agent-specific rules.

## TeX file conventions

Every `.tex` file starts with:
```tex
\metatitle{Page Title}
\metadescription{Brief description for SEO}
```

### Sections and labels

All sections must have a label in brackets:
`\section[labelId]{Display Title}`. Labels use **camelCase** (e.g.,
`stanleyMonotonicity`, `ehrhartMacdonaldReciprocity`). Kebab-case labels exist
in some older files (e.g., `parking-functions`) but camelCase is preferred.

### Text and definitions

- Write accented letters directly in UTF-8 (Schröder, Erdős, Pólya), also in
  `bibliography.bib`; do not use TeX accent escapes such as `\"o` or `{\'e}`.
- Define a term with `\defin{...}\label{...}` on one canonical page only. Other
  pages link to it with `\hyperref[label]{...}`; a page that needs a local anchor
  may keep its own `\label` next to the link.
- Link the first mention of a defined term on a page (or in a long section),
  but not generic one-word terms such as "lattice" or "tableau".

### Key macros

| Macro | Purpose |
|-------|---------|
| `\defin{term}` | Mark a term being defined (renders styled) |
| `\name{Full Name}` | Mathematician name (auto-links to Google Scholar) |
| `\cite{Key}` | Bibliography citation (looks up in bibliography.bib) |
| `\hyperref[label]{text}` | Cross-page link (resolves via site-labels.json) |
| `\todo{message}` | Note for future work (excluded from HTML output, printed to stderr during build) |
| `\icon{name}` | Inline SVG icon |
| `\svgimg[width=0.8]{path}{alt}` | Scaled SVG image (`width=` a fraction of the text width, optionally followed by `\textwidth`) |
| `\specialblock{name}` | Generated block: `polynomialList` (family table) or `searchbox` (Pagefind search box) |

### Environments

Standard theorem-like environments: `definition`, `theorem`, `proposition`,
`lemma`, `conjecture`, `remark`, `example`, `proof`, and `proof*`
(unnumbered).

A `figuregallery` shows several figures one at a time, with previous/next
buttons, dots and a counter (all slides stay in the HTML):

```tex
\begin{figuregallery}[id=lrPuzzleGallery]
  \galleryitem{Puzzle $1$ of $6$}{\svgimg[width=0.8]{svg-images/a.svg}{alt text}}
  \galleryitem{Puzzle $2$ of $6$}{\svgimg[width=0.8]{svg-images/b.svg}{alt text}}
\end{figuregallery}
```

The `id` is required and becomes a label. A caption may be empty; the content
may be any block (an `\svgimg`, a `\ytableaushort`, ...). Give the slides of
one gallery the same view box so that the figure does not change size.

Galleries with the same `sync` option, e.g. `[id=lrTableaux, sync=lrExample]`,
show the same object number: moving in one moves the others. Use it only when
the galleries list their objects in the order of an explicit bijection, and
with the same number of slides.

A `modeltabs` block shows several panels one at a time, one per model, with a
row of tab buttons (without JavaScript all panels are shown with their titles):

```tex
\begin{modeltabs}[id=lrExample]
\modeltab{LR tableaux}{\begin{figuregallery}[id=lrTableaux, sync=lrExample] ... \end{figuregallery}}
\modeltab{Puzzles}{Any blocks, usually one gallery.}
\end{modeltabs}
```

### Polynomial family metadata

```tex
\begin{polydata}{id}
  Name    & Display name \\
  Symbol  & $\schurS_\lambda$ \\
  Year    & 1900 \\
  PositiveIn  & schur | SomeBibKey \\
  Contains    & otherFamily \\
  Generalizes & schur \\
  Generalizes & hallLittlewoodP | SomeBibKey \\
  ...
\end{polydata}
```

Relation targets are other `polydata` ids. Preferred relation rows use:

```tex
RelationKey & target | BibKey[,BibKey...] | attr=value; attr=value \\
```

The allowed family fields are `Name`, `Symbol`, `Space`, `Basis`, `Rating`,
`Bib`, `Year`, `Category` and `Keywords`; any other key must be a relation.
Each field appears once, and every relation cites at least one bibliography
key. Attribute values may contain `|` (for instance inside math).

The older forms `target | BibKey` and `target [BibKey]` are still supported.
Multiple relation rows with the same key are allowed. Multiple targets can also
be separated by semicolons, but rows with attributes should use one target per
row.

The relation types, attributes, direction convention and open work are listed
in [`POSETS.md`](POSETS.md).

## Content editing checklist

- Ignore content inside `\todo{...}` during prose, citation, and name cleanup.
- Replace raw arXiv or journal `\href{...}` links with `\cite{key}` when the
  source is already in `bibliography.bib`. Do not invent citation keys.
- Wrap plain-text mathematician names in `\name{...}` outside citations and
  theorem labels.
- Use `\defin{...}` or `\hyperref[label]{...}` for important technical terms
  when it improves navigation or clarity.
- Math is rendered client-side by KaTeX 0.16 with the macros in
  `assets/tex-init.js`; `make lint-katex` (part of `make check`) reports
  any formula that KaTeX cannot parse. KaTeX has no `\label` in math, and a
  new command must be added to `tex-init.js` before use. Brace macro scripts (`V^{\imath}`, not `V^\imath`):
  KaTeX defines some symbols as argument-taking macros that cannot be
  unbraced super- or subscripts.

## Code conventions

- Naming: kebab-case for HTML/CSS; snake_case for Lua variables.
- Lua modules use the `M` export pattern and `(result, error)` tuples for
  error handling.
- Add or edit card and figure images through `svg-tex/src/*.tex`, then run
  `make svg`. Do not hand-edit generated SVGs unless there is a deliberate
  one-off fix.
- `assets/apple-touch-icon.png` is `svg-images/logo.svg` rendered at 152px
  centred on an opaque white 180×180 square; regenerate it if the logo changes.

## Bibliography

References go in `bibliography.bib` in BibLaTeX format; cite them with
`\cite{Key}` or `\cite[Thm.~3.1]{Key}`. Entries can be obtained from the
arXiv-id or DOI API, for example:
https://arxiv.symmetricfunctions.com/api/bibtex.json?id=2001.00092
https://arxiv.symmetricfunctions.com/api/bibtex.json?doi=10.1002/jgt.22704

## Common tasks

**Adding a new page**: Create `tex-source/newpage.tex` with `\metatitle` and
`\metadescription`. Add a `\topiccard{newpage}{Title}{Description}` to
`tex-source/index.tex`. Add or update the matching card source in
`svg-tex/src/` and run `make svg`; the generated card SVG belongs in
`assets/nav-images/`.

**Adding a reference**: Add a BibLaTeX entry to `bibliography.bib`, then use
`\cite{Key}` in `.tex` files.

**Cross-linking**: Use `\hyperref[label]{link text}` where `label` is any
section label on any page. The build resolves these across all pages.

**Renaming a label**: Grep for the old label across all `.tex` files to update
any `\hyperref` references.
