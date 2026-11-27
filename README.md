# The Book of LLM

中文大语言模型技术书稿。以问题组织知识，以原理解释方法，以实验检验结论，以历史呈现发展。

正文使用 Typst；关键推导、数值例子和实验嵌入连续论述，不设常规课后习题。

## 阅读与编译

- `book.typ`：全书入口。
- `chapters/foundations/f01-language-modeling.typ`：序列建模的源流。
- `chapters/foundations/f02-transformer.typ`：Transformer。
- `chapters/foundations/f03-modern-decoder.typ`：现代大模型的组成。
- `chapters/foundations/f04-attention-cache.typ`：注意力与 KV Cache。
- `chapters/foundations/f05-pretraining.typ`：预训练样本、交叉熵、反向传播与参数更新。
- `chapters/foundations/f06-optimization.typ`：梯度累积、AdamW、余弦退火、训练记录与规模规律。
- `chapters/foundations/f07-moe.typ`：混合专家、路由与负载。
- `chapters/foundations/f08-training-systems.typ`：硬件基础与高效计算。
- `chapters/foundations/f09-posttraining.typ`：SFT、RLHF、PPO、DPO 与 LoRA。
- `chapters/foundations/f10-inference-serving.typ`：文本生成与推理服务。
- `chapters/foundations/f11-evaluation.typ`：评测、复现与研究判断。
- `chapters/frontiers/multimodal-language-models.typ`：视觉、音频与视频的表示、融合、训练、生成和评测。
- `chapters/frontiers/state-space-linear-attention.typ`：状态空间模型、线性注意力、历史检索与混合架构的预算。
- `chapters/frontiers/looped-transformer.typ`：循环 Transformer、共享梯度、深度外推、缓存与规模化；近期开放模型成果核对至 2026-11-24。
- `chapters/frontiers/diffusion-language-models.typ`：扩散语言模型、去噪目标、并行采样、分块与规模化。
- `chapters/frontiers/reasoning-test-time-compute.typ`：思维链、自一致性、验证、搜索与预算分配。
- `chapters/frontiers/reinforcement-learning-for-reasoning.typ`：可验证奖励、GRPO、长轨迹和异步训练。
- `chapters/frontiers/long-context-retrieval-memory.typ`：位置扩展、长输入计算、检索增强和跨会话记忆。
- `chapters/frontiers/agents-tools-environments.typ`：Agent、工具与执行框架、长期任务、交互训练和独立验收。
- `chapters/frontiers/synthetic-data-distillation.typ`：合成与验证、序列及分布蒸馏、在策略训练、递归数据与迁移边界。
- `chapters/frontiers/in-context-learning-adaptation.typ`：ICL、任务推断、隐式优化、归纳头、测试时训练与持续学习。
- `chapters/frontiers/model-internals-interpretability.typ`：表征探测、因果干预、叠加、稀疏自编码器、回路与规模化。
- `chapters/frontiers/factuality-uncertainty-reliability.typ`：事实支持、概率校准、语义不确定性、弃答与统计保证。
- `chapters/frontiers/end-to-end-system.typ`：带版本档案的端到端设计、预算和独立验收。
- `chapters/appendices/notation.typ`：符号与实验索引。
- `chapters/appendices/reading-conventions.typ`：术语、计算单位与研究证据口径。
- `plan.md`：总体范围、目录与写作规范。
- `experiments/`：可运行的机制核验及说明。
- `figures/`：可编辑的矢量示意图、学习率曲线与重建脚本。
- `references/main.bib`：原始文献。
- `references/frontiers.bib`：前沿篇的原始文献与官方资料，核对范围见 `references/frontiers-notes.md`。

已在 Typst 0.15.0 上编译。字体优先使用项目现有模板指定的 Source Han Serif SC 与 Times New Roman，代码使用 Consolas；缺少时会按模板列表回退。

在根目录创建输出目录并编译：

```powershell
New-Item -ItemType Directory -Force output/pdf | Out-Null
typst compile book.typ output/pdf/book.pdf
```

PDF 为便于阅读的生成文件，正文修改以 `.typ` 源文件为准。书籍样式与参考文献格式分别在 `book-style.typ`、`book-reference.csl`；原有文章模板保持独立。正文直接读取实验代码或结果 JSON，修改实验后请重新生成结果再编译，见实验目录说明。

## 版本管理与生成文件

源码、参考文献、SVG 图和实验结果 JSON 随仓库保存，保证拿到源码即可编译。PDF 预览只保留 `output/pdf/book.pdf`；旧的基础篇 PDF 已清理。

`tmp/`、Python 缓存、本地虚拟环境、实验权重及检查点（`experiments/*.npz`）由 `.gitignore` 排除。检查点可按实验目录说明重新生成；运行 `foundations_checks.py` 前需先运行 `mini_decoder.py`。

`output/` 中的审读报告、文件哈希清单和配套 ZIP 属于本地生成材料，不进入版本管理。从 Git 获取本项目时，仓库本身就是配套源码，使用方法见 `COMPANION_README.txt`。

## 当前边界

2026-11-27 依据《大语言模型之书_审读意见.md》修订：补作者序、三条入口和分组章名总览；更正概率停止、循环 Jacobian、Agent 成本记号和视觉位置说明；补梯度汇聚研究案例、时刻表裁剪图、950 元跨生效日草稿。循环章以缓存为中心，保留 Dory 同权重对照，其余细节见 `references/looped-model-details.typ`。术语表带动态定义与算例页码；实验索引给配套包和首次运行入口。本地审读记录为 `output/review-resolution.json`，该版配套包为 `output/pdf/BookOfLLMs-companion-2026-11-27.zip`；二者均为忽略的生成材料。

2026-11-26 完成首轮全文整合：新增《事实性、不确定性与可靠性》和收束案例《端到端系统的设计与验收》，扩充推理计算、推理 RL 与长上下文三章；统一公式中的函数下标边界、章间导航、术语与证据口径。前言新增阅读关系图，封面标记整合日期。配套 `experiments/integration_checks.py` 核验有限概率、组梯度与八种虚构档案情境，不调用模型。

2026-11-26 新增《模型内部机制与可解释性》，从探针与因果干预进入叠加、SAE、回路与近期研究，配套独立机制脚本 `experiments/interpretability_checks.py`、结果与两幅原创图。未训练 LM/SAE；图源用 `figures/build_interpretability.py` 重建。

2026-11-26 新增《上下文学习与测试时适应》，配套 `experiments/context_adaptation.py`、独立结果和两幅原创图。有限预测器不代表真实模型 ICL；图源用 `figures/build_context_adaptation.py` 重建。

2026-11-26 新增合成数据与知识蒸馏专题，配套 `experiments/distillation_checks.py` 和两幅原创 SVG。有限分布核验不调用语言模型；生成图源为 `figures/build_distillation.py`。

基础篇十一章处于解释性修订阶段。前沿篇已有十三章，覆盖多模态语言模型、SSM 与线性注意力、循环 Transformer、扩散语言模型、推理时计算、推理强化学习、长上下文与记忆、Agent、合成数据与知识蒸馏、上下文学习与测试时适应、模型内部机制与可解释性、事实性与可靠性，并以端到端系统案例收束。另含阅读说明、符号与实验索引。全书输出为 `output/pdf/book.pdf`。

前沿章从机制出发，分析公开研究及规模化困难。循环与扩散两章配有四幅可重建 SVG 和独立 CPU 实验 `python experiments/frontier_mechanisms.py`，覆盖共享梯度、逐轮缓存、掩码目标和有限步并行采样。多模态章用分块、压缩与缓存算例解释时空信息和成本。Typst 章间引用使用 `#chapter-ref(<标签>)`。

Agent 章从金额门槛修复进入环境、观察、行动与执行框架，展开多轮训练、状态恢复、可靠性和规模化。运行 `python experiments/agent_environment.py` 可重放脚本化修复、独立验收与错误对照，不调用语言模型。两幅结构图用 `python figures/build_agents.py` 重建。

第二轮按作者提供的叙述范例继续修改十一章。F01 全章重写，从自然语言、分词和逐项预测展开到概率学习、计数模型、循环状态、GRU 门控与早期注意力。其余各章继续展开概念来由、操作过程和因果联系，包括 Q/K/V 的分工、残差与归一化、数据处理、梯度累积、训练状态、偏好学习、采样服务和评测区间。本轮着重把原来压缩为结论的过程写进连续论述，保留公式和例子供跟算。

实验包括可训练的单层 NumPy Decoder（2704 个参数）、33 个参数坐标的中心差分、200 步合成字符训练、缓存一致性，以及 MoE、在线 softmax、DPO、推测分布和评测估计等机制检查。它们不复现真实文本预训练、助理后训练或 GPU 分布式性能。

2026-10-29 将第5至7章重排为预训练与规模规律、优化与训练稳定性、MoE。MoE 章按作者注释重写，新增独立的三专家合成回归训练（108 个参数、两组各 1000 步），记录路由与专家联合更新、负载及验证误差；结果由正文直接读取。编号迁移见 `CHANGELOG.md`。

2026-10-30 整体重写第5、6章：用同一份中文短句串联清洗与划分、token 流打包、标签错位、掩码交叉熵、反向传播与更新，再进入优化和规模比较。新增 `experiments/pretraining_walkthrough.py`，复用原 Decoder 类但独立建立14项字符词表，在2832参数模型上运行400步 AdamW，核验有效 token 加权的梯度累积和检查点恢复。结果、语料、词表与环境记录在 `pretraining_results.json`，未覆盖早期循环字符实验。

2026-11-02 联合重写第8、10章。第8章由 GPU 与存储层次进入成本、浮点表示、分块与 FlashAttention，再进入训练状态和分布式执行；第10章跟随生成请求展开采样、量化、缓存、调度、推测解码与多 GPU 服务。新增 `experiments/systems_serving.py`，核验分块乘法、FFN 切分、因果在线注意力、两位置推测分布和缓存回滚，不测量 GPU 性能。

同日为第1至7章绘制并嵌入17幅矢量图，其中重画 Decoder 残差结构，并以预测数据流替换双行标签表。图示覆盖概率路径、状态传递、注意力、位置旋转、缓存、训练和专家分派；学习率曲线读取现有调度配置。图源及重建方式见 `figures/README.md`，编译直接使用已有 SVG。
