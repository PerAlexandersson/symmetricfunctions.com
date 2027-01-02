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

The site title is the page's H1. The metadata title does not create a
visible article heading. Both `\section` (H2) and `\subsection` (H3) appear
in the contents. Use `\subsubsection` (H4) for a local detail that needs a
permalink. Keep existing labels when changing a heading's text or level.

### Family introductions and outlines

In the opening paragraph, tell the reader what the family counts or how
it changes a familiar construction. Identify the indexing objects and
explain the choice of variables or normalization where it matters. Link
to the related definition. Keep the attribution close to the definition
and put a worked example nearby, before a long survey of results.

- **One family** — Use its name as the section heading. Give substantial
  topics descriptive subsections, such as “Differentiation and standard
  tableaux” in [schurSS.tex](../tex-source/schurSS.tex).
- **Shared definition** — Introduce the variants together and explain
  where their rules differ. Keep distinct family records and links under
  the common heading, as in [schurKP.tex](../tex-source/schurKP.tex).
- **Several independent families** — Compare the constructions briefly
  before the first section, as in [schurMisc.tex](../tex-source/schurMisc.tex),
  or in a linked overview, as in
  [schubertVariations.tex](../tex-source/schubertVariations.tex).
  Give peer families equal heading levels. Put their principal rules
  and formulas in the contents.

Check the outline in the rendered page. Follow the family index link to
each definition. A secondary construction can have its own record and
a subsection within the main discussion.

### Text and definitions

- Write accented letters directly in UTF-8 (Schröder, Erdős, Pólya), also in
  `bibliography.bib`; do not use TeX accent escapes such as `\"o` or `{\'e}`.
- Define a term with `\defin{...}\label{...}` on one canonical page only. Other
  pages link to it with `\hyperref[label]{...}`; a page that needs a local anchor
  may keep its own `\label` next to the link.
- Link the first mention of a defined term on a page (or in a long section),
  but not generic one-word terms such as "lattice" or "tableau".

### Notation across articles

Keep an author's convention when reproducing a formula. At the first
point where a different convention affects the result, give the conversion
and link to the relevant definition.

- The monic Macdonald $P$ becomes the integral form $J$ after multiplication
  by $c_\lambda$. The modified function also changes the alphabet, inverts
  $t$ and multiplies by $t^{n(\lambda)}$. See `macdonaldPUniqueDefinition`,
  `integralFormMacdonaldPolynomial` and `macdonaldHDefinitionViaMacdonaldJ`.
- For Hall–Littlewood functions distinguish $Q=b_\lambda P$, the transformed
  $Q'_\lambda[X;t]=Q_\lambda[X/(1-t);t]$ and its coefficient reversal
  $t^{n(\lambda)}Q'_\lambda[X;t^{-1}]$. Link `hallLittlewoodT` for the
  transform and `hallLittlewoodH` for the reversal. A source may use $H$
  for either one. In $k$-Schur expansions, $H_\lambda[X;q,t]$ at
  `transformedMacdonaldPolynomial` uses the basis at $t$. Reversing
  the grading changes the basis parameter to $t^{-1}$ as well as the
  coefficients. See `kSchurMacdonaldTwoBoxes`.
- For Jack functions $J=H_\lambda P$. The lower hook product $H_\lambda$
  uses $a\cdot\mathrm{arm}+\mathrm{leg}+1$. The upper hook product
  $H'_\lambda$ uses $a\cdot\mathrm{arm}+\mathrm{leg}+a$. Both appear in
  the squared norm. Link `jackJHookProducts`.
- The part $\alpha_i$ of a weak composition goes with variable $x_i$.
  When comparing skyline diagrams, specify where row one lies. Distinguish
  reversing the diagram index from reversing the variables. Use `\slideF`
  for fundamental slides and `\lock` for locks.
- Permutations compose from right to left. Right multiplication by $s_i$
  swaps positions. In the Schubert splitting formula the second index
  for the longest permutation is $\omega\omega_0$. See `schubertCauchy231`
  for the sign change in the quantum convention.
- In label words, compare adjacent letters only. When the source counts
  a final descent, give the shift and the convention for the empty word.
  For posets use `pEulerianPolynomial` for $W$ and `posetSeriesParallelEulerian`
  for the surjection polynomial $E$. Use `orderPolynomials` for the
  change of numerator when the series starts in degree one.

### New proofs

Open with the problem or result and link the terms to their catalogue
definitions. Use the same notation as the linked article. For instance,
use `\GT(\lambda,\sigma)` for the union of Kogan faces in both the
key and Lascoux proofs. Introduce a new quantity at its first use, as in
`$\defin{n}\coloneqq\abs{V(G)}$`. State the hypotheses before using
the notation in a formula.

Use a subject heading to identify the result and give the attribution
and citation in the surrounding prose. Keep theorem and lemma headings
plain. For longer arguments, explain the main step before the details.
A worked instance of the step can often use the same example as the
catalogue page. Preserve the status of any computational check or
formalization and its assumptions when shortening an argument.

### Key macros

| Macro | Purpose |
|-------|---------|
| `\defin{term}` | In prose, defined words are bold and blue. In math, defined symbols are blue and retain their original typeface and weight. |
| `\name{Full Name}` | Mathematician name (auto-links to Google Scholar) |
| `\cite{Key}` | Bibliography citation (looks up in bibliography.bib) |
| `\hyperref[label]{text}` | Cross-page link (resolves via site-labels.json) |
| `\todo{message}` | Note for future work (excluded from HTML output, printed to stderr during build) |
| `\icon{name}` | Inline SVG icon |
| `\svgimg[width=0.8]{path}{alt}` | Scaled SVG image (`width=` a fraction of the text width, optionally followed by `\textwidth`) |
| `\specialblock{name}` | Generated block: `polynomialList` (family table) or `searchbox` (Pagefind search box) |

### Environments

Standard theorem-like environments: `definition`, `theorem`, `proposition`,
`lemma`, `conjecture`, `remark`, `example` and `proof`. Use a starred
environment such as `proof*` or `example*` for an expandable proof or
calculation. Keep the main result visible when the reader closes it.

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
\begin{polydata}{schurKP}
  Name     & K-theoretic Schur P-functions \\
  Space    & Sym \\
  Basis    & True \\
  Rating   & 1 \\
  Bib      & IkedaNaruse2013 \\
  Year     & 2013 \\
  Symbol   & $\schurKP_{\lambda}(\xvec)$ \\
  Category & Schur \\
  Keywords & jacobi-trudi,tableaux,pieri,littlewood-richardson \\
  KTheoreticAnalogueOf & schurP | IkedaNaruse2013 \\
\end{polydata}
```

Keep each record near the corresponding definition. Preserve the family
ID used by the index and relation graph, even if the page or section has
a different ID. Use the field order above for new records, with relations
last. Check the symbol, ambient space and basis claim against the definition
in the stated normalization.

- The merger requires `Name`, `Space`, `Rating` (a number from 0 to 10)
  and `Year`. Use a documented formulation of the family in the stated
  convention. A public preprint or the corresponding publication can
  supply the year. Keep valid dates and use `?` when the dating remains
  uncertain. Attribute a formula, a name and a later generalization
  separately when their histories differ.
- In the index, `Sym` includes families in its degree completion. Say
  explicitly in the definition when unbounded degrees are allowed. For
  bases, give the coefficient field or ring and the indexing set in the
  article. A symbol for a basis should use the basis index, even when
  the page also defines skew versions. The space is a broad category.
  Use a positive basis flag for a basis of a specified ring, module or
  quotient, and name it next to the definition. For instance, Schur
  $P$ and $Q$ each give a basis of the odd-power-sum subring over the
  rationals. A basis of an unspecified linear span is insufficient.
- Use `Basis` with `True`, `False` or `?`. The forms `yes`, `no`, `1`, `0`
  and `unknown` are also accepted, ignoring case. The family index emits
  `data-basis` as `true`, `false` or `unknown`. An omitted basis is unknown.
- The optional `Bib` field takes one or more comma-separated keys from
  `bibliography.bib`. The merger checks every key. Cite the source in the
  prose as well. Each relation needs its own reference.
- Use existing categories and keywords for comparable families. Leave
  optional fields out when there is no supported value.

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

### Display width

Write a short equation on one line. For a long sum or identity, put
each part in braces and add `\allowbreak` where the equation may wrap.
For example,

```tex
\[
 {P_{n+1}(t)=(1+nt)P_n(t)}
 \allowbreak{{}+t(1-t)P'_n(t).}
\]
```

The empty group before the plus sign preserves its spacing. The stylesheet
keeps as many parts together as fit in the reading column. Check the result
at laptop and tablet widths first. Keep natural units together, even if a
very narrow screen needs horizontal scrolling. Use `aligned` for systems,
comparisons and derivations whose lines have distinct roles. Refer to a
term by its meaning or its position in the sum.

## Computed examples

Start with the exact displayed formula or table cell and give the example
a stable anchor. Follow the [runner instructions](../README.md#checking-printed-examples)
to compare the two calculations. Keep the mathematical explanation on the
page. Include a short source comment pointing to the relevant library routine
where that helps someone reproduce the result.

The version 1 fixture in [dyck.json](../tests/examples/dyck.json) records
the page, default anchor, any case-specific anchors, normalization, variable
order and source revisions. Each case has a unique string `id`, its ordered
`input` and named `values`. Use integer arrays for partitions, pairs of
coprime integers with positive denominator for rational numbers, and
ascending coefficient arrays for univariate polynomials. Include low and
internal zeros. An absent value never stands for zero.

- Read the values from the rendered article, including expandable examples.
  Reject duplicate rows and verify column labels before interpreting cells.
- For a new suite, register the reader in `tests/check_examples.py`. Add
  a Rust driver and an independent Wolfram Language driver with the same
  case identifiers. Keep the computations small and use exact arithmetic.
- Run both drivers, review the output against the definition and add the
  approved fixture. Add a test in `tests/test_examples.py` which changes a
  printed value and checks that the comparison fails for the right reason.

For the Dyck tables we use one-based graph labels and inclusive clique
intervals. Subtract one from both endpoints for the Rust lattice path
matroid. Read the cliques in reverse order for the rows of the skew shape,
retaining zero lengths. At area sequence 0000 the shape is empty. The
empty tableau and empty rook placement each contribute the constant 1.

For promotion and evacuation we compose maps from right to left. On a
standard tableau the alphabet size equals the number of cells. In a biword
we specify the alphabet separately. For instance, reversing and complementing
11223 on the alphabet 1, 2, 3 gives 12233. In the tableau fixture we list
rows from top to bottom and give the insertion tableau before the recording
tableau. The Rust calculation predicts the dual pair by transposition and
evacuation. The Wolfram calculation uses dual insertion. We also test the
reverse-complement identity on permutations of sizes one through six.

When a suite spans pages, list the additional filenames in `related` in
reader argument order. Use `page.htm#fragment` for an anchor on a related
page and a bare fragment on the primary page.

For shape $(4,2,1)$ the monic Macdonald, Jack and Hall–Littlewood
examples use the coefficient of $m_{322}$ in the same alphabet. The Rust
driver computes the arm and leg pairs in both strip weights, cancels
common factors and checks the Jack limit after clearing denominators.
The Wolfram driver compares the sum of those products with the ordinary
Macdonald coefficient. Both drivers use the modified Macdonald functions
for the Schur coefficient at $(6,1)$. Each inner array holds a polynomial
in $q$ and the outer index is the exponent of $t$. The seven single-2
fillings are in French notation, starting at the bottom left.

The nonsymmetric examples use exponent vectors in the order of the
variables on the page. Put the deformation parameter last. For the Cauchy
summands the order is $x_1,x_2,y_1,y_2,q_1$. Both drivers compare the sum
of all six products with the longest-element polynomial.

For the tableau series in `ssyt`, $r$ is the alphabet size and $n$ is
the stretch factor. In the first series use $r=m+1$ and exponent $m$.
In the second fix $r=3$ and start with the empty shape at $n=0$.
Rust enumerates flagged fillings and takes differences. Mathematica
specializes the skew Schur function and uses Jacobi–Trudi for stretching.
Check the repeated $h^*$-polynomial in `conjSkewSchurHStar` as well.

For posets the exponent in $W$ counts internal descents. Divide
the Mathematica package's `PEulerianPolynomial` by its variable before
comparing values. For ordinal sums and disjoint unions the Rust check
computes the coefficients of $E$ by taking successive forward differences
of the order polynomial at zero. The Wolfram check counts surjections.
For large posets the two drivers avoid listing linear
extensions. Rust counts strict order-preserving maps in both cases.
Mathematica counts weak maps for the graded poset and divides extensions
into three subwords for the unweighted example. We compare all coefficients
during regeneration. The offline test reads the printed inequalities and
the three counts in the expandable proof. Large integers in this fixture
are decimal strings to preserve every digit.

For Research stories, Rust iterates the recurrence and Mathematica expands
the rational generating function. We compare these with both tables. This
tests internal consistency only, since the graph family is unspecified.
For Stirling permutations we count internal descents in both libraries.
Adding the final descent multiplies the generating polynomial by $t$.
The table gives the coefficients of $P_n(t)/t$, starting at degree zero.
The Wolfram driver also recovers $P_n(t)$ from the differential recurrence.
At $n=20$ compare the linear coefficient of the unshifted Ehrhart
polynomial. Rust counts lattice points for all dilations from 0 to 40
and extracts the coefficient by differences. Mathematica checks the
Bernoulli sum with $B_1=1/2$ against the Ehrhart numerator.

For the long-cycle rows we use one-line notation, count descents at
$i<n$ and test excedances against the position $i$. With minimum cycle
length three, the rows for $n=0,1,2$ are `[1]`, `[0]`, `[0]` respectively.
The zero polynomial has one zero coefficient. Keep initial zeros in all
coefficient arrays. The big-descent tests compare pattern avoidance
with generating functions for the single patterns. For the excluded pair
we also construct avoiders by choosing one of the two largest remaining
letters at each step. The graph tests count matchings by edges and sinks
in acyclic orientations of ladders by vertices. A ladder with $n$ rungs
has $2n$ vertices.

The coefficient examples distinguish finite tests from symbolic identities.
For Jack polynomials, Rust checks the sixteen values $a=1,\ldots,16$.
It projects onto the two orthogonal components in degree two and uses
triangular interpolation for the shifted product. Mathematica checks
the Pieri example by scalar products and the shifted formula by recursion
with symbolic $a$. The reader compares the named entry of the downloaded
data file as text. It never evaluates the download. The simplex check
counts all $14^5$ heights. The plethysm check counts the two endpoints
and their midpoint on the exposed face, in increasing order of the
first part. The computation checks monomial coefficients only.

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

**Adding a new page**

Create `tex-source/newpage.tex` with `\metatitle` and `\metadescription`.
For a reference article, add a `\topiccard{newpage}{Title}{Description}`
to `tex-source/index.tex`. Add or update the matching card source in
`svg-tex/src/` and run `make svg`. The generated card SVG belongs in
`assets/nav-images/`.

**Listing a proof**

The homepage links to the New proofs collection.
Put individual proof cards only in `tex-source/newProofs.tex`. Use
`\topiccard[YYYY-MM-DD]{pageId}{Title}{Description}` in the relevant
`topicgrid` environment. Give each subject a labelled `\subsection` and
list its proofs newest first. Use the date the proof page first reached
`master`. For an existing page, take the date portion of the earliest
timestamp from the following command.

```bash
git log --first-parent --diff-filter=A --format=%cI master -- tex-source/pageId.tex
```

Keep the original date when revising a proof or moving its card. The date
is optional for topic cards elsewhere. Builds use the dates in the source
and work without Git history.

**Adding a reference**: Add a BibLaTeX entry to `bibliography.bib`, then use
`\cite{Key}` in `.tex` files.

**Cross-linking**: Use `\hyperref[label]{link text}` where `label` is any
section label on any page. The build resolves these across all pages.

**Renaming a label**: Grep for the old label across all `.tex` files to update
any `\hyperref` references.
