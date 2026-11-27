#import "../../book-style.typ": unnumbered-chapter, chapter-ref, page-ref

#unnumbered-chapter[术语与研究证据口径]

同一个词在不同技术中可能对应不同对象。下表记录本书跨章比较时采用的口径；特殊记号仍以各章定义为准。

#table(
  columns: (1.1fr, 2.5fr, .65fr, .65fr), inset: (x: 6pt, y: 5pt),
  table.header([术语], [本文口径与需区分的对象], [首次定义], [关键算例]),
  [推理服务 / 推理能力], [inference 指执行模型得到输出；reasoning 指求解问题的计算行为。服务加速不自动提高求解质量。], [#page-ref(<s-decoding>)], [#page-ref(<r-reasoning-compute>)],
  [模型 / 系统], [模型主要指参数化网络；系统还包含提示、检索、工具、调度、选择与验收。比较时说明测量边界。], [#page-ref(<r-agent>)], [#page-ref(<r-system-case>)],
  [Token 与位置], [token 数依分词和媒体表示而定；同样位置数未必容纳同样原文，也未必消耗同样计算。], [#page-ref(<s-tokens>)], [#page-ref(<s-tokenization>)],
  [参数量与激活参数], [独立保存的参数、某次计算访问的参数、同参数重复调用的次数分别统计。循环执行不增加独立参数。], [#page-ref(<s-moe-capacity>)], [#page-ref(<eq-loop-cost>)],
  [FLOPs 与 FLOPs/s], [前者是运算量，后者是每秒运算吞吐；降低 FLOPs 不保证按相同比例减少延迟。一次乘加按两次 FLOPs 计。], [#page-ref(<s-layer-cost>)], [#page-ref(<s-roofline>)],
  [存储单位], [KB、MB、GB、TB 为十进制；KiB、MiB、GiB、TiB 为二进制。矩阵预算通常另行说明字节格式。], [#page-ref(<s-roofline>)], [#page-ref(<eq-loop-kv>)],
  [KV 与递推状态], [KV 通常按历史位置保存；递推状态在新 token 到来时更新，分支回滚需快照或重算。], [#page-ref(<s-kv-cache>)], [#page-ref(<r-sequence-state>)],
  [外部记忆与参数更新], [外部记录需要写入、版本、检索和删除规则；参数更新改变模型映射。前缀缓存不是持久知识库。], [#page-ref(<r-long-context-memory>)], [#page-ref(<s-adaptation-state>)],
  [在策略 / 离策略], [描述训练样本与目标策略的关系；数据版本、采样温度、截断和状态访问分布均可能产生差异。], [#page-ref(<s-policy-gradient>)], [#page-ref(<r-reasoning-rl>)],
  [监督、奖励与验收], [训练信号用于调整参数；最终验收定义交付成功。奖励高、评审器喜欢和实际完成需要分别测量。], [#page-ref(<s-sft>)], [#page-ref(<r-system-case>)],
  [候选覆盖与实际交付], [pass\@k 关心候选池是否有正确解；实际交付还取决于如何选择、验证和弃答。], [#page-ref(<s-pass-k>)], [#page-ref(<eq-reasoning-verifier>)],
  [置信度与正确性], [置信度必须对应明确事件，并在目标分布检查校准；高生成概率和低语义熵不单独证明真实。], [#page-ref(<s-calibration>)], [#page-ref(<s-reliability-calibration>)],
  [可解码与因果使用], [探针可预测某属性，说明指定读取器能解码；模型是否使用，还需匹配主张的干预。], [#page-ref(<s-probe>)], [#page-ref(<s-patching>)],
)

本书实验的证据分为三个层次：精确算例与数值一致性；在明确合成数据上的小模型训练；原始资料中的真实模型与系统实证。前两类不自动构成第三类的复现。固定输入上的脚本化环境，也不应被称为自主 Agent 成功率。

“开放”同样需要对象。可以开放权重而不公开全部数据，提供推理代码而不提供完整训练流程，或者只披露论文结果。本书据来源陈述可核验部分，不把未知环节补成确定事实。资料核对日期记录在资料笔记中；近期模型结果对应当时版本。

跨章阅读可以先用#chapter-ref(<f11>)确定比较协议，再用#chapter-ref(<r-reliability>)检查证据与交付事件，用#chapter-ref(<r-system-case>)将预算与组件放回整套系统。这些口径让看似相近的分数、成本和状态可以在同一问题下比较。
