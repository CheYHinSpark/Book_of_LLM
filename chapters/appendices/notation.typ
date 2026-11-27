#import "../../book-style.typ": unnumbered-chapter

#unnumbered-chapter[符号与实验索引]

各章另行定义特殊记号；下表记录常用约定。常规实现使用行向量，RoPE 与局部回归推导另行说明列向量约定。

#table(
  inset: (x: 6pt, y: 4pt),
  columns: (auto, 1fr),
  table.header([记号], [含义]),
  [$B,T,d$], [batch 大小、序列长度、模型表示宽度],
  [$L,H,H_("kv")$], [层数、查询头数、键值头数],
  [$d_k,d_v,d_h$], [单头键、值维度；同宽头的维度],
  [$d_("ff"),m$], [普通或门控前馈网络的内部宽度，按章定义],
  [$V_0,E$], [词表大小、embedding 矩阵],
  [$N,D,C$], [指定口径的参数量、处理的训练 token、训练计算预算],
  [$theta,phi$], [模型、策略、奖励或局部适应参数，按章定义],
  [$pi_theta,pi_("ref")$], [训练策略、参考策略],
  [$s_t,o_t,a_t,h_t,c_t$], [Agent 章节的环境状态、观察、行动、交互历史与实际上下文],
  [$kappa_t$], [Agent 的单步开销；与上下文 $c_t$ 区分],
  [$beta$], [按章定义的幂律指数或 KL 正则系数],
  [$s$], [缓存字节或量化尺度，按所在章节定义],
)

配套材料为与 2026-11-27 审读修订稿对应的 `BookOfLLMs-companion-2026-11-27.zip`，与本书 PDF 放在同一目录时可#link("BookOfLLMs-companion-2026-11-27.zip")[打开配套包]。解压后以目录根部为工作路径，先读 `COMPANION_README.txt`；`manifest.json` 记录版本、文件哈希与运行条件。

首次运行需 Python 3.10 或更高版本及 NumPy，可先执行：

```powershell
python -m pip install -r experiments/requirements.txt
python experiments/review_checks.py
```

预期看到 `Passed value aggregation, RMSNorm Jacobian, inverse scale and V-scale local checks.`，并生成 `experiments/review_results.json`。重编书稿需 Typst 0.15；中文字体使用思源宋体或书籍样式列出的回退字体。材料包带正文、图源、脚本与已有结果，未附论文中的大模型权重。

以下十三个脚本构成 CPU 实验路径。数值部分主要使用 NumPy float64，低精度例另指定 FP16/FP32。小 Decoder 先生成权重，后续基础核验再读取；专项实验独立运行。

```powershell
python experiments/f02_attention.py
python experiments/mini_decoder.py
python experiments/pretraining_walkthrough.py
python experiments/foundations_checks.py
python experiments/moe_training.py
python experiments/systems_serving.py
python experiments/frontier_mechanisms.py
python experiments/agent_environment.py
python experiments/distillation_checks.py
python experiments/context_adaptation.py
python experiments/interpretability_checks.py
python experiments/integration_checks.py
python experiments/review_checks.py
typst compile book.typ output/pdf/book.pdf
```

前五项依次核验注意力；训练小 Decoder 并检查缓存；演示中文预训练与恢复；核验位置、优化、采样等基础机制；联合训练小型 MoE。配置、数据和结果保存在各自 JSON 中，正文读取相应数值。

第六项核验分块计算、在线注意力、推测采样、缓存回滚和低精度更新；第七项核验循环共享梯度、分轮缓存，以及扩散分布、目标权重和双向缓存失效。

第八项执行脚本化修复与独立验收；第九项核验蒸馏梯度、KL 与递归抽样；第十项比较贝叶斯任务推断、线性读取、局部更新、熵目标反例及遗忘。第十一项核验探针与使用的区别、激活替换、冗余、叠加碰撞及归一化。第十二项核验校准、语义熵、共形秩、验证流程、组梯度及虚构规则档案。第十三项核验归一化与 V-scale 的局部 Jacobian。这六项不调用语言模型。

上述实验不测量 GPU 或分布式性能，不评估真实助理或 Agent 的自主能力。微型留出误差只用于观察相应训练过程；大型模型结果据原始文献陈述。完整配置与证据范围见实验目录的说明。
