#import "book-style.typ": book, part, aside, flow-node, accent
#show: book.with(
  title: "大语言模型之书",
  bibliography-style: "book-reference.csl",
)

#[
#set page(header: none, footer: none)
#align(center)[
  #v(20mm)
  #line(length: 120mm, stroke: 1.5pt + accent)
  #v(5mm)
  #text(size: 22pt, fill: accent, tracking: 0.4pt)[The Book of Large Language Models]
  #v(5mm)
  #text(size: 48pt, weight: "bold")[大语言模型之书]
  #v(4mm)
  #text(size: 15pt, fill: accent)[从下一 token 预测到训练与推理]
  #v(5mm)
  #line(length: 120mm, stroke: 1.5pt + accent)
  #v(1fr)
  #text(size: 9pt, fill: luma(110))[审读修订稿 · 2026-11-27]
  #v(10mm)
]
#pagebreak()
#pagebreak()
]


// Front matter: lowercase Roman page numbers, starting at i.
#set page(numbering: "i")
#counter(page).update(1)
#include "chapters/preface.typ"
#include "chapters/contents.typ"

#{
  set text(size: 11pt)
  set par(first-line-indent: 0em, leading: 8pt, spacing: 8pt)
  outline(title: [目录], depth: 3)
}
#{
  // Finish the front matter before resetting the Arabic counter. A blank
  // verso inserted for the recto opening must not consume main-matter page 1.
  set page(header: none, footer: none)
  pagebreak(weak: true, to: "odd")
}

// Main matter: Arabic page numbers, starting at 1.
#set page(numbering: "1")
#counter(page).update(1)
#counter(heading).update(0)

#part("基础篇")[
  #include "chapters/foundations/f01-language-modeling.typ"
  #include "chapters/foundations/f02-transformer.typ"
  #include "chapters/foundations/f03-modern-decoder.typ"
  #include "chapters/foundations/f04-attention-cache.typ"
  #include "chapters/foundations/f05-pretraining.typ"
  #include "chapters/foundations/f06-optimization.typ"
  #include "chapters/foundations/f07-moe.typ"
  #include "chapters/foundations/f08-training-systems.typ"
  #include "chapters/foundations/f09-posttraining.typ"
  #include "chapters/foundations/f10-inference-serving.typ"
  #include "chapters/foundations/f11-evaluation.typ"
]
// 前沿专题按技术发展组织，章间依赖用稳定主题标签连接。
#part("前沿篇")[
  #include "chapters/frontiers/multimodal-language-models.typ"
  #include "chapters/frontiers/state-space-linear-attention.typ"
  #include "chapters/frontiers/looped-transformer.typ"
  #include "chapters/frontiers/diffusion-language-models.typ"
  #include "chapters/frontiers/reasoning-test-time-compute.typ"
  #include "chapters/frontiers/reinforcement-learning-for-reasoning.typ"
  #include "chapters/frontiers/long-context-retrieval-memory.typ"
  #include "chapters/frontiers/agents-tools-environments.typ"
  #include "chapters/frontiers/synthetic-data-distillation.typ"
  #include "chapters/frontiers/in-context-learning-adaptation.typ"
  #include "chapters/frontiers/model-internals-interpretability.typ"
  #include "chapters/frontiers/factuality-uncertainty-reliability.typ"
  #include "chapters/frontiers/end-to-end-system.typ"
]
#include "chapters/appendices/notation.typ"
#include "chapters/appendices/reading-conventions.typ"
#pagebreak()
#bibliography(("references/main.bib", "references/frontiers.bib"), title: [参考文献])
