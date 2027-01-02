# SymCat — symmetricfunctions.com

A static catalog of symmetric functions and related mathematical topics, built
with a custom LaTeX → HTML pipeline. Live at
[symmetricfunctions.com](https://www.symmetricfunctions.com).

## Build pipeline

```
bibliography.bib
  → Pandoc + bib_math_filter.lua → temp/bibliography.json
  → bibtex_extract.lua           → temp/bibtex-entries.json

tex-source/*.tex
  → preprocess.lua          normalize TeX before Pandoc
  → Pandoc + gather.lua     extract metadata, produce temp/*.json
  → merge_meta.lua          aggregate labels, todos, polydata, sitemap,
                             relation graph
  → render.lua              .json + template.htm → www/*.htm
  → copy assets             www/ (deployed with make deploy)
  → pagefind                build search index (www/_pagefind/)

svg-tex/src/*.tex
  → tex_to_svg.lua          TikZ → SVG assets under assets/
```

The CSL-JSON bibliography build converts BibLaTeX `eprint` fields holding
arXiv identifiers to arXiv URLs. When a reference has both a DOI and an
arXiv identifier, the title links to the published article and a separate
arXiv link opens the preprint. The inline BibTeX copy and download controls
use the source entries in `temp/bibtex-entries.json`. Citation labels follow
BibTeX alpha style. A page that cites two references with the same label
shows them as, for example, `MT25a` and `MT25b`.

```bash
make              # full build (8 parallel jobs)
make Q=1          # quiet full build: only errors and warnings
make FILE=foo.tex # rebuild one page against existing metadata (no merge or search)
make bib          # regenerate bibliography JSON and raw BibTeX JSON
make svg          # rebuild changed TikZ-sourced SVG assets and copy assets
make svg FORCE=1  # rebuild every SVG asset
make search       # rebuild the Pagefind search index (pinned version)
make deploy       # build, run make check, then rsync www/ to the server
make ship         # clean, then deploy
make clean        # rm temp/ www/
make unittest     # render tests/*.tex only under temp/test-www/
make lint-html    # scan generated HTML for leaked TeX/table artifacts
make lint-katex   # parse every typeset formula with the pinned KaTeX
make katex-deps   # install that KaTeX once, outside the repository
make check        # run unit regressions and audit generated HTML and math
```

`make lint-katex` mirrors the browser renderer: the KaTeX release pinned in
`template.htm`, the macros of `tex-init.js`, auto-render's delimiters and
skipped tags (`code`, `pre`, `script`, ...), plus the relation-graph node
labels. It also checks each symbol in `site-polydata.json`, including those
of families with no relations, and invokes every macro with dummy arguments.
Errors give the page and line, the formula, the KaTeX message and the source
line when available.
KaTeX is installed by `npm` into `~/.cache/symmetricfunctions/katex-<version>`
(override with `KATEX_DIR=`; it must be outside the repository).

## Checking printed examples

`make check-examples` reads the built HTML and compares the values with
reviewed fixtures in `tests/examples/`. It also runs mutation tests. The
ordinary `make check` includes this offline step. It needs Python 3 and
the usual website tools. It does not start a Wolfram kernel or build Rust.

For an independent check, give the runner a built site, local checkouts of
the Rust combinatorics workspace and Mathematica packages, and an external
scratch directory. The kernel must have a working license and Cargo needs
the dependencies in its offline cache. Set `CARGO_TARGET_DIR` to an external
cache if required by the workspace.

```bash
python3 -B tests/check_examples.py --www "$WWW_DIR" --regenerate \
  --rust "$RUST_WORKSPACE" --packages "$MATHEMATICA_PACKAGES" \
  --scratch "$SCRATCH" --suite dyck
```

Use `--suite schur` for the tableaux of shape $(4,2,1)$, the Heaton–Shankar
normalization factors, the five specializations at $(4,4,1)$, both
degree-four Schur transition matrices and the Petrie examples. These check
both expansions of $G(4,8)$, the coefficient of $s_{2221}$ in $G(3,4)p_3$
and the modular Schur determinants for $(3,2,1)$ and $(4,4)$.
Use `--suite tableaux` for
promotion, evacuation and RSK. The `--suite deformations` option compares
the same shape in the Hall–Littlewood, Jack and two Macdonald articles.
It also distinguishes the two Hall–Littlewood normalizations at $(2,1)$
and the monic and integral Macdonald forms at $(1)$. For the pair
$(3,2,1)$ and $(1)$, it checks the Schur cumulant and a coefficient
of the modified Macdonald cumulant before and after normalization.
Use `--suite posets` for the graded counterexample and the failure of
ultra-log-concavity in the actual degree, as well as products for disjoint
unions and ordinal sums. Use `--suite ssyt` for principal specializations,
descent polynomials and a skew Ehrhart numerator. For the three-by-four
grid, Rust counts both descent statistics on the 462 tableaux. Mathematica
uses hook-content and MacMahon's formula for plane partitions. For promotion
on a three-by-three square, the two drivers check an orbit, the fixed-point
counts and the Kostka–Foulkes polynomial for the sorted content.
They also verify the horizontal strips, both signed contributions and
the polynomial in the Bryan–Jing recurrence for $(4,3)$ and $(1^7)$.
The same suite compares the three pairs of tableaux in the swap proof
and the first five stretched Kostka counts for shape $(2,2,2)$ and
content $(1^6)$, including the numerator $1+t^2$ and the two
tableaux at stretch two whose patterns are not sums. For the standard tableaux
of shape $(4,4)$ it checks major-index residues modulo four and the
resulting orbit counts.
Use `--suite rows` for the recurrence in Research stories, the Stirling permutation table and the
linear Ehrhart coefficient of the comb at $n=20$. This suite also checks
how the row of a two-step path changes when a weight depends on the
starting column of a rise instead of its height. Use `--suite statistics`
for big descents, long cycles, matchings and acyclic orientations.
Use `--suite coefficients` for the Jack Pieri rules, the shifted Jack
download, the base-14 simplex and the missing plethysm monomial.
Use `--suite nonsymmetric` for the lock and slide comparison, the key
and Lascoux polynomials of index $(1,2)$, and the two Cauchy identities.
Both engines sum all six terms for $n=3$. Rust quantizes elementary
generators and Mathematica takes divided differences in the second alphabet.
For both basements of $(1,0)$ and $(2,1)$, Rust enumerates fillings and
Mathematica computes the same rational functions by operators.
For the key of index $(1,0,2)$ we check the two Kogan faces and their
intersection, both skyline descriptions and the fundamental slide expansion.
For the same two faces, we count set-valued tableaux by extra entries and
compare the full weight sum with the Lascoux operator formula.
We also compute the coefficient of the key of index $(3,4,1,2)$ in
$x_2^2x_3^3x_4^5$ by converting the monomial to the key basis.
For $(0,2,1)$ we count the Lascoux fillings by the number of extra entries.
Use `--suite chromatic` to compare proper and unrestricted colorings of
a path, the effect of relabeling, four Schur expansions of unicellular
LLT polynomials and the normalized elementary coefficients of a triangle
with a pendant edge. The specialization at $q=1$ also checks the
path example in the Stanley–Stembridge proof.
For the weighted-bond counterexample on a star
with 78 leaves, compare the Schur expansion in Rust with a two-variable
specialization in Mathematica. Use `--suite boundaries` to check the domino LLT
weights, Larson’s Whitney numbers, the one-box lower flag, the multiplicity
bound in Almkvist’s conjecture and the Schur support of $(4,2,1)/(1)$.
The same suite counts lattice points for the parking polytope with
increments $(3,2,2)$ and checks the negative second magic coefficients
in dimension 14 using Chan’s general formula and specialized quadratic.
Use `--suite proofcases` for the two positroid examples, the triangle
with three leaves, the signed path on seven vertices, the forgotten
coefficients of two stars and the balanced arrays with three columns
and row sums at most two. Both drivers check all minor conditions for
balancedness. These checks cover the finite examples only.
Omit `--suite` to check all examples.

The optional `--cargo`, `--rustc` and `--kernel` arguments select executables.
The default kernel command is `math`. The two drivers run in sequence in a
new scratch directory. The runner compares every pair of outputs, including
the printed and reviewed values, and saves the engine results and versions
for inspection. A missing tool, partial output or nonzero exit fails the
run. No command updates the accepted answers.

When results disagree, start with the reported case, page link and field.
Read the formula and its indexing conventions. For example, on a rank-two
matroid we can count the rank-one flats by hand to check the coefficient
of the linear term in the Z-polynomial. Reduce the input and decide which
of the page, extractor, fixture or libraries needs a correction. See the
[fixture conventions](docs/CONVENTIONS.md#computed-examples) for adding cases.

## Reviewing families and statements

After `make all`, export tab-separated tables to an external directory.
Use the same build directories for the export and the build.

```bash
python3 -B tests/review_inventory.py families --temp "$TEMP_DIR" > "$SCRATCH/families.tsv"
for table in pages blocks prose; do
  python3 -B tests/review_inventory.py "$table" --www "$WWW_DIR" > "$SCRATCH/$table.tsv"
done
```

Import the columns as text to preserve TeX and dates. Sort the family
table by page and family ID. Blank optional fields and explicit question
marks have different meanings. See the [metadata conventions](docs/CONVENTIONS.md).

The page counts include articles with no results. The `labelled` count
covers the seven preceding types with at least one label in the block.
The block table includes other environments such as examples, remarks
and proofs. The prose table collects nonempty paragraphs and list items
outside environments, grouping paragraphs in one list item together.
Look in both tables for counterexamples. A link leads to the first label
in a block or to the enclosing heading or page. Positions refer to the
current build only. Record the source revision, fragment and the claim
when reporting a check. A citation in a row means it occurs in the text.
Checking the source and its hypotheses is a separate step.

## Local configuration

Machine-specific settings are kept out of the repository, in
`../symmetricfunctions.com-local/config.mk` (override with `LOCAL_CONFIG=`).
The file is optional and is read by `config.mk`:

```make
DEPLOY_DEST := user@host:path/to/public_html   # rsync destination for make deploy
DEPLOY_SSH  := ssh -p 22                       # remote shell for rsync
TIKZ_MACROS_DIR := /path/to/tikz-macros        # extra TEXINPUTS for make svg
KATEX_DIR_EXCLUDE := /path/to/synced/folder    # places the KaTeX cache must avoid
```

## Directory structure

```
tex-source/         LaTeX source files (one .tex per topic page)
assets/             CSS, JS, icons (copied verbatim to www/)
  style.css         CSS with layers: reset, base, layout, components
  site.js           KaTeX, sidebar, TOC, copy buttons, BibTeX controls, tables
  tex-init.js       184+ KaTeX macro definitions
  nav-images/       Topic-card SVGs
  svg-images/       Inline figure SVGs
svg-tex/            TikZ sources and shared local definitions for SVG assets
temp/               Generated intermediates (gitignored)
  *.pre.tex         preprocessed TeX
  *.json            Pandoc AST + metadata
  bibliography.json CSL-JSON bibliography
  bibtex-entries.json raw BibTeX entries for reference copy/download controls
  site-labels.json  cross-reference labels (id → href, title, page)
  site-polydata.json structured metadata per polynomial family
  site-todo.json    extracted \todo{...} items
  test-www/         isolated HTML output for tests (never deployed/indexed)
www/                Final HTML output (gitignored)
untracked/          Notes, drafts, assets not in git
template.htm        Shared HTML shell (header/nav/footer)
docs/               LICENCE, CONTRIBUTING, CONVENTIONS, POSETS
bibliography.bib    BibLaTeX references (2,300+ entries)
```

## Prerequisites

`lua`, `pandoc`, `jq`, `npx pagefind`, `python3`, `node` and `npm` (for
`make check`), `rsync` (for deploy).

## Key Lua files

| File | Role |
|------|------|
| `preprocess.lua` | Text-level TeX normalization before Pandoc sees it |
| `gather.lua` | Pandoc Lua filter: traverses AST, extracts labels/citations/polydata/todos |
| `merge_meta.lua` | Aggregates all .json → site-wide indexes |
| `render.lua` | Pure Lua renderer: .json → HTML using template |
| `bibtex_extract.lua` | Extracts source BibTeX entries to JSON for copy/download controls |
| `bibhandler.lua` | CSL-JSON + raw BibTeX → formatted HTML bibliography entries |
| `figure_to_html.lua` | LaTeX tables (ytableau, tabular, array) → HTML/CSS Grid |
| `polydata_to_html.lua` | Renders the symmetric function family index table |
| `relation_graph.lua` | Builds relation graph data and HTML from `polydata` |
| `relation_registry.lua` | Defines supported relation metadata and directions |
| `tex_to_svg.lua` | Standalone: TeX → PDF → SVG (TikZ figures) |
| `utils.lua` | Shared: slugify, html_escape, ascii_fold, print_color |
| `file_reading.lua` | JSON I/O abstraction (detects available library) |
| `bib_math_filter.lua` | Pandoc filter: preserves math in bibliography entries |

## Conventions

Page, metadata, bibliography and code conventions, together with the content
editing checklist, are in [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md).

## Deployment

`make deploy` builds the site, runs `make check` and rsyncs `www/` to
`DEPLOY_DEST` from the local configuration; it requires host SSH access. Files removed from `www/` are
not deleted on the server. `make ship` does the same from a clean tree.
Agents follow the deployment procedure in `AGENTS.md`.

## Related projects

[arXiv++](https://arxiv.symmetricfunctions.com) tags new arXiv papers with
SymCat keywords. Each build collects the `\defin{...}` terms, with the anchor
of an immediately following `\label{...}`, into the public feed
`www/site-keywords.json` (`{phrase, href, title}` records). After a deploy,
the **Fetch latest SymCat keywords** button on the arXiv++ admin Retag page
imports new terms from the live feed.

## GitHub

Repository:
https://github.com/PerAlexandersson/symmetricfunctions.com
