// Book layout shares typography with the existing article template.
#import "cyhs_template.typ": main-fonts, code-fonts, strong-fonts, color-cite-num

#let accent = rgb("#02468a")

#let scientific(x) = {
  if x == 0 { return $0$ }
  let exponent = calc.floor(calc.log(calc.abs(x), base: 10))
  let mantissa = calc.round(x / calc.pow(10, exponent), digits: 3)
  $#mantissa times 10^(#exponent)$
}

#let chapter-at-page(level: 2) = {
  let p = here().page()
  let chapters = query(heading.where(level: level))
    .filter(h => h.location().page() <= p)

  if chapters.len() == 0 {
    []
  } else {
    chapters.last().body
  }
}

#let running-header(part-title: none, chapter-level: 1) = context {
  set par(first-line-indent: 0em)
  set text(size: 9pt, fill: luma(110))
  if calc.odd(here().page()) {
    [#h(1fr)#chapter-at-page(level: chapter-level)]
  } else {
    [#document.title#h(1fr)#if part-title != none { part-title }]
  }
}

#let page-footer = context {
  set par(first-line-indent: 0em)
  align(center, text(size: 9pt, counter(page).display()))
}

// Unnumbered front/back matter is included in the table of contents.
#let unnumbered-chapter(title) = heading(
  level: 1, numbering: none, outlined: true, title,
)

#let part-title(it) = {
  set par(first-line-indent: 0em)
  set text(font: strong-fonts, size: 48pt, weight: "bold")
  line(length: 80mm, stroke: 1.5pt + accent)
  v(-30pt)
  it
  v(-30pt)
  line(length: 80mm, stroke: 1.5pt + accent)
}

#let part(title, opening: "odd", body) = {
  pagebreak(weak: true)

  // The part title and any inserted blank page have no running matter.
  {
    set page(header: none, footer: none)
    pagebreak(weak: true, to: opening)
    align(center)[
      #heading(
        level: 1,
        numbering: none,
        supplement: [part],
        outlined: true,
        title,
      )
    ]
    pagebreak()
  }

  // An empty part can be used for a title page before chapters are written.
  if body != [] {
    set heading(
      offset: 1,
      numbering: (..nums) =>
        numbering("1.1", ..nums.pos().slice(1)),
    )

    set page(
      header: running-header(part-title: title, chapter-level: 2),
      footer: page-footer,
    )

    body
    pagebreak(weak: true)
  }
}

// Shared layout for chapters and unnumbered front/back matter.
#let chapter-title(it) = {
  pagebreak(weak: true)
  v(10mm)
  block(above: 0pt, below: 20pt)[
    #set par(first-line-indent: 0em)
    #set text(font: strong-fonts, size: 20pt, weight: "bold", fill: accent)
    #it
  ]
}

#let book(title: none, bibliography-style: "ieee", body) = {
  set document(title: title)
  set page(
    paper: "a4",
    numbering: "1",
    margin: (left: 20mm, right: 20mm, top: 30mm, bottom: 30mm),
    header: running-header(),
    footer: page-footer,
  )
  set text(font: main-fonts, size: 11pt, lang: "zh")
  set par(justify: true, first-line-indent: 2em, leading: 8pt, spacing: 8pt)
  set heading(numbering: "1.1", outlined: true)
  set math.equation(numbering: "(1)", supplement: none)
  set figure(gap: 7pt)
  set table(inset: 6pt, stroke: 0.4pt + luma(195))
  set outline(indent: 1.2em)
  set cite(style: bibliography-style)
  set bibliography(style: bibliography-style)
  show ref: it => {
    let target = it.element
    if target != none and target.func() == math.equation and it.form == "normal" {
      link(target.location(), counter(math.equation).display(target.numbering, at: target.location()))
    } else {
      it
    }
  }
  show cite: set text(fill: color-cite-num)
  show strong: set text(font: strong-fonts, weight: "bold")
  show heading.where(level: 1): it => {
    if it.supplement == [part] { part-title(it) } else { chapter-title(it) }
  }
  show heading.where(level: 2): chapter-title
  show heading.where(level: 3): it => block(above: 18pt, below: 9pt)[
    #set text(font: strong-fonts, size: 13pt, weight: "bold")
    #it
  ]
  show heading.where(level: 4): it => block(above: 12pt, below: 7pt)[
    #set text(font: strong-fonts, size: 11pt, weight: "bold")
    #it
  ]
  show raw.where(block: false): set text(font: code-fonts, size: 9pt)
  show raw.where(block: true): it => block(
    width: 100%, fill: luma(246), inset: 10pt,
    above: 10pt, below: 10pt, breakable: true,
  )[
    #set text(font: code-fonts, size: 8pt)
    #set par(first-line-indent: 0em, leading: 3.5pt)
    #it
  ]
  show figure.caption: it => {
    set text(size: 9pt)
    set par(first-line-indent: 0em, leading: 4pt)
    it
  }
  show table: it => {
    set text(size: 9pt)
    set par(first-line-indent: 0em, leading: 4pt)
    it
  }
  show bibliography: it => {
    set text(font: "Times New Roman", size: 9pt, lang: "en")
    set par(first-line-indent: 0em, leading: 4pt, justify: false)
    it
  }
  body
}

#let chapter-ref(target) = [第#ref(target, supplement: none)章]
#let page-ref(target) = [第#ref(target, form: "page", supplement: none)页]
#let section-ref(target) = [§#ref(target, supplement: none)（#page-ref(target)）]

#let aside(title, body) = block(
  width: 100%, inset: (left: 11pt, right: 9pt, top: 9pt, bottom: 9pt),
  stroke: (left: 1.5pt + accent), fill: rgb("#f3f7fb"),
  above: 11pt, below: 11pt, breakable: true,
)[
  #set par(first-line-indent: 0em, leading: 5pt, spacing: 6pt)
  #text(weight: "bold", fill: accent)[#title]
  #parbreak()
  #body
]

#let flow-node(body) = block(
  width: 100%, inset: 8pt, fill: rgb("#f3f7fb"),
  stroke: 0.5pt + rgb("#bdcddd"), radius: 2pt,
)[
  #set par(first-line-indent: 0em)
  #align(center, body)
]
