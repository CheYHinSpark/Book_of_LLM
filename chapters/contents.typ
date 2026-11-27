#import "../book-style.typ": unnumbered-chapter

#unnumbered-chapter[章名总览]
#set text(size: 10pt)
#set par(first-line-indent: 0em, spacing: 3pt, leading: 3pt)
#let entry(target) = context {
  let h = query(target).first()
  block(above: 0pt, below: 3pt)[
    #grid(columns: (22pt, 1fr, 28pt), column-gutter: 5pt,
      ref(target, supplement: none), link(target, h.body),
      align(right, ref(target, form: "page", supplement: none)))
  ]
}
#let group(title, targets) = {
  block(above: 9pt, below: 5pt)[#text(weight: "bold", fill: rgb("#02468a"))[#title]]
  for target in targets { entry(target) }
}
#group([基础篇：从概率到可运行的模型],
  (<f01>, <f02>, <f03>, <f04>, <f05>, <f06>, <f07>, <f08>, <f09>, <f10>, <f11>))
#group([前沿篇：表示与架构],
  (<r-multimodal>, <r-sequence-state>, <r-loop>, <r-diffusion>))
#group([前沿篇：推理、记忆与交互],
  (<r-reasoning-compute>, <r-reasoning-rl>, <r-long-context-memory>, <r-agent>))
#group([前沿篇：学习、解释与可靠性],
  (<r-synthetic-distillation>, <r-context-adaptation>, <r-interpretability>, <r-reliability>))
#group([综合案例], (<r-system-case>,))
#v(5pt)
#text(size: 9pt, fill: luma(100))[以上分组仅用于导航。各章保持原有顺序；下一页的细目录和 PDF 书签用于查节。]
#pagebreak()
