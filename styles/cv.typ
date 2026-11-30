#let accent = rgb("#176b70")
#let ink = rgb("#202828")
#let muted = rgb("#657579")

#set page(
  paper: "a4",
  margin: (x: 18mm, y: 17mm),
  footer: context {
    set text(size: 8pt, fill: muted)
    grid(
      columns: (1fr, auto, 1fr),
      align: (left, center, right),
      [Camilo Escobar-Sierra],
      [#counter(page).display("1")],
      [Compiled #datetime.today().display("[month repr:long] [year]")],
    )
  }
)

#set text(font: "Libertinus Serif", size: 10.5pt, fill: ink, hyphenate: false)
#set par(spacing: 0.68em, leading: 0.65em, justify: false)
#set list(tight: false, spacing: 0.4em)
#set enum(tight: false, spacing: 0.65em)

#show heading.where(level: 1): it => block(
  above: 0pt, below: 9pt, sticky: true,
  text(size: 22pt, weight: "bold", fill: rgb("#173a3d"), it.body)
)
#show heading.where(level: 2): it => block(
  above: 14pt, below: 6pt, sticky: true,
  text(size: 13pt, weight: "bold", fill: accent, it.body)
)
#show heading.where(level: 3): it => block(
  above: 9pt, below: 4pt, sticky: true,
  text(size: 11pt, weight: "bold", fill: ink, it.body)
)
#show link: set text(fill: accent)
