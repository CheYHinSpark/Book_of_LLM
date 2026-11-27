# 前沿篇的资料与推导记录

## 审读修订：反向路径与交付样张（2026-11-27）

[Attention Sinks Induce Gradient Sinks v3](https://arxiv.org/abs/2603.17771v3)，2026-10-19 修订，作者 Yihong Chen、Zhouchen Lin、Quanming Yao。核对了第 4、5 节的值路径反传、RMSNorm、V-scale 和 stop-gradient 对照，以及图 7、8 的实验范围。正文重构问题—预测—干预过程：0.3B 对照包含 backward-only，1B 另有完整方法，未给 backward-only 编造数值。RMSNorm 取单位增益、epsilon=0 的推导与脚本均为局部教学核验，不据此声称整网尺度不变或复现训练。

循环模型细节保留原 2026-11-24 核对日，除 Dory 外移至 `looped-model-details.typ`；本次未将旧核对冒充最新模型状态。跨规则草稿的自然语言槽位明确标作示意，脚本只从这些字段开始逐晚执行，结果分别为 45000、50000 分，合计 95000 分。

## 全文整合与可靠性补章（2026-11-26）

新增十项原始资料，可靠性标签 r-reliability；收束案例标签 r-system-case。TruthfulQA（2109.07958）限定原研究模型；FActScore（2305.14251）用于原子事实支持率；Kadavath 等（2207.05221）用于自评与跨任务校准；Guo 等（1706.04599）用于固定分类温度校准；SelfCheckGPT（2303.08896）与 Farquhar 等 Nature 2024（10.1038/s41586-024-07421-0）用于一致性和语义不确定性，不声称稳定答案必然真实。

Conformal Language Modeling（2306.10193）与本书有限分类共形算例分别表述；保证要求可交换性和冻结评分规则，为边际覆盖而非每题真实。Why Language Models Hallucinate（2509.04664）用于猜测激励的统计解释，不写成所有错误的唯一成因。Instruction Hierarchy（2404.13208）用于指令来源区分，配合已有 AgentDojo；Commit-Abstain Circuit（2609.32964）用于截至本日的机制进展，限定原模型、任务与干预。原文题名、作者和摘要通过 arXiv 与期刊核验。

扩充 R01–R03 沿用已核验文献，新增部分为基础推导、预算算例与工程责任分解。组均值基线的 (G-1)/G 缩放仅用于独立同题样本、未标准化、未按长度或比率裁剪的估计；不能当作真实 GRPO 的完整无偏性证明。端到端案例为虚构档案、结构化字段和确定程序，未运行真实模型、RAG 或注入防御。

另修复十个正文文件共 41 处数学下标与函数括号的解析边界；不修改引用论文的训练数值。来源时间仍按各专题记录，不将本次整合误作所有技术报告的新一轮完整复现。

## 模型内部机制与可解释性（2026-11-26）

新增十六项原始资料，稳定标签 r-interpretability。接在上下文学习与测试时适应之后；不将探针解码、激活相关、因果作用和完整算法解释混为一谈。

| 原始资料 | 使用范围与边界 |
| --- | --- |
| [Hewitt 与 Liang](https://arxiv.org/abs/1909.03368)、[Tuned Lens](https://arxiv.org/abs/2303.08112) | 探针容量与控制任务；中间预测的仿射读取。可解码不能单独证明原模型使用。 |
| [Activation Patching](https://arxiv.org/abs/2309.16042)、[ROME](https://arxiv.org/abs/2202.05262) | 评分与破坏方式影响定位；事实关联的追踪和权重编辑。改写成功不证明唯一存储位置。 |
| [Toy Models](https://transformer-circuits.pub/2022/toy_model/index.html) | 稀疏合成数据上的叠加机制。本书三方向构造固定未训练，不复现论文训练。 |
| [Towards Monosemanticity](https://transformer-circuits.pub/2023/monosemantic-features)、[Scaling Monosemanticity](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html) | 单层模型到 Claude 3 Sonnet 的字典学习。2023 原始 index 直读体积超限，用同站搜索索引及 2024 原文的回顾交叉核验；不使用转载解释作为论断依据。 |
| [IOI](https://arxiv.org/abs/2211.00593)、[Transcoders](https://arxiv.org/abs/2406.11944)、[Circuit Tracing](https://transformer-circuits.pub/2025/attribution-graphs/methods.html) | 特定任务回路、MLP 输入输出近似、跨层替代模型。说明注意力与归一化冻结、误差及剪枝，归因图仍需原模型干预。 |
| [Weight-sparse Transformers](https://arxiv.org/abs/2511.13653)、[Neuron Basis v2](https://arxiv.org/abs/2601.22594v2)、[CircuitLasso v2](https://arxiv.org/abs/2606.16939v2) | 2025–2026 年不同解释单位、训练约束与搜索成本。特定任务的有效神经元回路不等于所有神经元单义；回归边不自动构成全局因果边。 |
| [NLA](https://transformer-circuits.pub/2026/nla/index.html) | 2026-05-07 激活到文本再重建的双模块 RL；审计用途与独立核验。自然语言瓶颈不自动保证忠实性，解释器可额外推断。 |
| [SAEBench](https://arxiv.org/abs/2503.09532)、[2026 指标审计](https://arxiv.org/abs/2605.18229) | 多维度评测与代理指标局限；后者的批评限定于所审计指标与默认配置，不写成所有 SAE 指标无效。 |

`experiments/interpretability_checks.py` 使用已知结构方程、最小二乘探针、有限字典枚举和归一化算例。未训练 LM/SAE；不把留出探针满分视作因果证据。输入副本单独翻转离开观测支持，正文明确这一干预边界。存储与字典参数算例分别按十进制 TB/GB 核算，不是硬件实测。新增两幅可重建 SVG；所有章号按标签引用。

## 上下文学习与测试时适应（2026-11-26）

新增十七项原始文献，标签 r-context-adaptation。以 ICL 为主体，区分现象、机制假说、显式更新和状态寿命，不将它们合称为一种算法。

| 原始资料 | 使用范围与边界 |
| --- | --- |
| [GPT-3](https://arxiv.org/abs/2005.14165)、[Min 等](https://arxiv.org/abs/2202.12837)、[Wei 等](https://arxiv.org/abs/2303.03846) | 少样本条件、示例组成、标签语义与新映射。随机标签结论限定于具体分类/选择设置。 |
| [Chan 等](https://arxiv.org/abs/2205.05055)、[Garg 等](https://arxiv.org/abs/2208.01066) | 数据分布干预与受控函数族训练，不外推成自然语言 ICL 的通用充分必要条件。 |
| [Xie 等 v6](https://arxiv.org/html/2111.02080v6)、[von Oswald 等 v2](https://arxiv.org/html/2212.07677v2) | 潜在概念/HMM 条件的贝叶斯解释；线性注意力与优化构造。正文有限预测器和一步读取为本书算例，没有训练 Transformer。 |
| [Induction Heads](https://arxiv.org/abs/2209.11895) | 小型 attention-only 的因果证据与大型带 MLP 的相关证据分开；序列损失度量与任务示例泛化分开。 |
| [Many-Shot ICL v3](https://arxiv.org/abs/2404.11018) | 数百/数千示例及生成材料。没有将特定区间的成本观察视为任意长度全注意力的线性复杂度。 |
| [TTT](https://arxiv.org/abs/1909.13231)、[Tent](https://arxiv.org/abs/2006.10726)、[TTT layers](https://arxiv.org/abs/2407.04620) | 视觉自监督适应、归一化与熵适应、快权重序列状态分别陈述。年份采用预印本首发；TTT 为 ICML 2020，Tent 为 ICLR 2021。 |
| [TTRL v3](https://arxiv.org/html/2504.16084v3)、[TTT-Discover v2](https://arxiv.org/html/2601.16175v2) | 前者为无显式答案时的多数估计奖励；后者突出当前问题的一份优质解，不写成所有新题平均能力提升。 |
| [TTT-NTP v1](https://arxiv.org/html/2606.21803v1) | 局部隐藏状态写入目标及外层 CPT。LongBench-v2 的 25.6/29.3/31.2 对应 Llama 基础/CPT/完整方法，中等子集、32K 预算。未把完整增益全部归给无外层训练的测试时开关。 |
| [S-TTT v1](https://arxiv.org/html/2607.09415v1) | 选择片段、查询投影 LoRA、每实例十六步；最终回答读取完整上下文，未写成只用选中片段回答。 |
| [EWC](https://arxiv.org/abs/1612.00796) | 重要参数惩罚的代表性方法，正文标量冲突不是 EWC 大模型复现。预印本 2016、会议外正式论文 PNAS 2017。 |

独立脚本 context_adaptation.py 不调用模型。贝叶斯例只含两假设，顺序不变来自独立可交换似然；线性读取与一步梯度恒等不证明语言模型学到了该算法。熵反例的正确概率从 .2 降到约 .0393；标量局部更新仅使用两个已观察输出，查询目标不参与更新。保留折中和缓存差均是明示的局部教学例，不支持通用能力与加速结论。两幅 SVG 原创，不复制论文图。未复现 ICL、TTT、RL 或持续学习的真实模型性能。

## 合成数据与知识蒸馏（2026-11-26）

新增十二项原始资料，章节标签 r-synthetic-distillation，接在 Agent 之后。大型模型成绩仅转述原报告。

| 资料 | 使用范围与证据边界 |
| --- | --- |
| [Hinton 等](https://arxiv.org/abs/1503.02531) 与 [Sequence-Level KD](https://arxiv.org/abs/1606.07947) | 软目标、温度和整段监督的历史；序列抽样与搜索近似分开。 |
| [Self-Instruct](https://arxiv.org/abs/2212.10560)、[STaR](https://arxiv.org/abs/2203.14465)、[Textbooks](https://arxiv.org/abs/2306.11644) | 指令生成、答案辅助的推理自训练、教材组织；生成数量与形式不当作正确性保证。 |
| [GKD v3](https://arxiv.org/html/2306.13649v3) 与 [MiniLLM](https://arxiv.org/abs/2306.08543) | GKD 明确停止对采样过程的梯度；MiniLLM 采用反向 KL，访问版本为 2026-01 修订 v6。状态来源与目标方向分开。 |
| [模型坍塌](https://www.nature.com/articles/s41586-024-07566-y) 与 [累计数据](https://arxiv.org/abs/2404.01413) | 递归替换与保留条件。本书固定原始样本加当前批的对照，不是后者的完整累计设置。 |
| [Self-Verified Distillation](https://arxiv.org/abs/2605.26132) | Qwen3-4B 数学留出聚合 +16.7 个百分点为作者报告；自评一致性不等同于独立证明。 |
| [Thinking Machines OPD](https://thinkingmachines.ai/blog/on-policy-distillation/) | 2025 发布说明；学生轨迹和密集教师反馈，不采用通用成本倍数。 |
| [Skills / Knowledge v1](https://arxiv.org/html/2610.09639v1) | 10.95% 至 54.10% 是 Qwen3-4B 合成事实条件中改 KL 的对照。论文标题不当作禁止任何事实迁移的定理。 |
| [R1 v1](https://arxiv.org/html/2501.12948v1)、[Qwen3 v1](https://arxiv.org/html/2505.09388v1)、已有 Nemotron 3 Ultra 条目 | 复用既有文献，区分教师序列 SFT、在策略反馈、多教师与 RL 组合，不把学生视为重做完整教师训练。 |

本书独立算例为 Bayes 筛选精度、温度梯度、受限二候选 KL、两步三 logit 梯度、二十代二项转移，结果见 distillation_results.json。递归替换二十代消失概率约 0.89426，平均频率仍为 0.05；固定锚点拟合下界为 0.025，不外推任意混合比例或语言模型。程序仅拟合无容量约束的三分类分布，不调用语言模型或 GPU。4.58 GiB 与收支平衡式是教学预算。两幅 SVG 为本书原创，未复现真实蒸馏、合成文本质量或服务性能。

## Agent：工具使用、环境交互与长期任务（2026-11-24）

新增专题接在长上下文、检索与记忆之后，稳定标签为 `r-agent`。正文按工具增强、交互式执行、长轨迹训练、环境生成与近期验收进展展开；不改变现有两个篇。新增十七项原始论文或官方资料。

| 原始资料 | 使用范围与证据边界 |
| --- | --- |
| [ReAct v3](https://arxiv.org/html/2210.03629v3) | 推理、行动与观察交替。按 2022 年预印本首发计，会议为 ICLR 2023。不把流程设计视为必然更新权重。 |
| [Toolformer v1](https://arxiv.org/html/2302.04761v1) | 候选调用、执行、后续预测损失过滤与微调；该过滤目标不等于任意长任务的最终成功率。 |
| [SWE-agent v3](https://arxiv.org/html/2405.15793v3) | Agent-computer interface、搜索与编辑反馈及接口消融。不把原文早期成绩当作当前最优成绩。 |
| [WebArena](https://arxiv.org/abs/2307.13854) 与 [OSWorld](https://arxiv.org/abs/2404.07972) | 可交互网页、桌面及功能验收；正文只介绍任务范围与状态反馈，不报告过时基线为现状。 |
| [tau-bench v1](https://arxiv.org/html/2406.12045v1) 与 [tau2-bench](https://arxiv.org/abs/2506.07982) | 前者的 pass^k / pass@k 组合估计，后者的用户和 Agent 双控制环境。明确重置、独立抽样与按题平均，不以全体平均概率直接作幂。 |
| [OpenHands SDK 官方事件文档](https://github.com/OpenHands/docs/blob/main/sdk/arch/events.mdx) | 带类型、只追加事件及模型消息转换。核对时的 main 文档；没有声称会话恢复会自动恢复外部环境。 |
| [SWE-RL](https://arxiv.org/abs/2502.18449) | 软件演化数据和补丁相似度等规则反馈；与多轮执行环境中的终点验收分开。 |
| [R2E-Gym v1](https://arxiv.org/html/2504.07164v1) 与 [官方实现](https://github.com/R2E-Gym/R2E-Gym) | 从提交生成环境、测试和任务描述，执行/非执行验证器的互补。各版本公开任务数有变化，正文不依赖该数量作推断。 |
| [DeepSWE-Preview 官方模型卡](https://huggingface.co/agentica-org/DeepSWE-Preview) | 32B，R2E-Gym、64K 上下文、最多 100 环境步；42.2% 是单次口径、十六轮评测平均，59% 来自 Hybrid Best@16。二者不得混作同成本单次提升。 |
| [Agent Lightning v1.0](https://arxiv.org/html/2608.17528v1) | 实际 harness 内训练、精确 token 前缀条件、重分词与样本合并、调用/轨迹权重。报告 Qwen3.5-9B 从 41.8% 至 56.4%；约 6K 是报告的训练样本规模，不等于总 rollout 量。 |
| [ToolSpace v1](https://arxiv.org/html/2611.05036v1) | 2026-11-03 预印本；真实工具依赖与初始状态回放检查。部分工具采用记录回放，不写成完整真实服务模拟。23.0 / 41.0 / 43.2 为其七项平均及相应训练阶段，不构造跨协议排名。 |
| [Towards a Science of Scaling Agent Systems v3](https://arxiv.org/abs/2512.08296v3) | 首发 2025，v3 修订 2026-04。只采用任务可分解性、协调开销和顺序依赖的定性结论，不混用 v1 的 180 配置与 v3 的 260 配置统计。 |
| [SWE-bench](https://arxiv.org/abs/2310.06770) 与 [SWE-Bench Pro V2](https://arxiv.org/html/2610.24206v1) | 前者首发 2023、会议 2024。后者的任务审计和干净容器重评，以及 731 中 480 修订或淘汰的维护规模。不同版本和子集不拼成能力增长曲线。 |
| [AgentDojo](https://arxiv.org/abs/2406.13352) | 工具内容中的提示注入、正常任务可用性和攻击行为联合评测；拒绝率不直接视为稳健性。 |

状态/观察/历史/提示记号、策略梯度的简化推导和前缀输入求和为本书教学表述。20 个必要步骤的乘积与一次检测恢复仅在明示假设下成立。伪代码表示常见串行控制流程，未伪装成某个框架的原始实现。

`experiments/agent_environment.py` 只使用标准库，在工作区临时目录启动固定程序的 Python 子进程，不下载或调用语言模型。行动预先指定；正确补丁本地 3/3、独立 5/5，常数答案在特设单个可见测试 1/1、独立 1/5；清空测试的弱验证器为 0/0 假通过，原程序的独立验收仍失败。两个新环境执行同一固定轨迹得到相同行动、观察和文件摘要；另验证旧摘要写入拒绝、角色掩码和有限重复试验概率。结果保存在 `agent_environment_results.json`，不支持自主规划、训练收益或真实任务能力结论。

两幅 SVG 为本书原创，源文件由 `figures/build_agents.py` 重建。没有复现 DeepSWE、Agent Lightning 或 ToolSpace 的模型训练、benchmark、真实浏览器/桌面控制、吞吐或成本。

## 推理时计算、推理强化学习、长上下文与记忆（2026-11-16）

| 主题 | 原始资料与使用范围 |
| --- | --- |
| 推理时计算 | [CoT](https://arxiv.org/abs/2201.11903)、[自一致性](https://arxiv.org/abs/2203.11171)、[过程验证](https://arxiv.org/abs/2305.20050) 与 [Tree of Thoughts](https://arxiv.org/abs/2305.10601) 给出提示、候选聚合与前缀搜索的源流。[Snell 等](https://arxiv.org/abs/2408.03314) 与 [Hariri 等](https://arxiv.org/abs/2608.04001v2) 用于预算与协议比较。 |
| 推理行为 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948v2) 与 [Qwen3](https://arxiv.org/abs/2505.09388) 用于训练和接口的公开实例。[Turpin 等](https://arxiv.org/abs/2305.04388) 与 [Wang 等](https://arxiv.org/abs/2602.01017) 用于区分语言轨迹和因果作用。 |
| 推理强化学习 | [DeepSeekMath](https://arxiv.org/abs/2402.03300v2) 的 GRPO 终点奖励作为简化推导，[DAPO](https://arxiv.org/html/2503.14476v2) 对应裁剪、动态采样及 token 聚合，[AReaL](https://arxiv.org/html/2505.24298v5) 对应异步训练与滞后。对照 [Yue 等](https://arxiv.org/abs/2504.13837v5) 和 [ProRL](https://arxiv.org/abs/2505.24864) 的评测范围，使用 [Nemotron 3 Ultra](https://arxiv.org/abs/2606.15007) 说明在策略蒸馏的组合。 |
| 长上下文 | [位置插值](https://arxiv.org/abs/2306.15595)、[Lost in the Middle](https://arxiv.org/abs/2307.03172)、[RULER](https://arxiv.org/abs/2404.06654) 对应位置与有效长度。[DeepSeek-V3.2](https://arxiv.org/abs/2512.02556)、[V4](https://arxiv.org/html/2606.19348) 和 [V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) 用于介绍披露的稀疏、压缩与共享设计。 |
| 检索与记忆 | [DPR](https://arxiv.org/abs/2004.04906)、[RAG](https://arxiv.org/abs/2005.11401)、[LongMemEval](https://arxiv.org/abs/2410.10813) 与 [EvalMem](https://arxiv.org/abs/2609.22231v2) 对应检索、生成、时效与分阶段诊断。 |

票价验证器、GRPO 优势、归一化权重、证据召回和缓存预算均为按明示假设构造的教学算例。大模型的训练、评测与性能仅据各自报告陈述。

## SSM、线性注意力与混合架构（2026-11-16）

| 原始资料 | 本轮使用范围 |
| --- | --- |
| [S4](https://arxiv.org/abs/2111.00396) 与 [Mamba](https://arxiv.org/abs/2312.00752) | 零阶保持和时不变卷积，输入相关的选择性更新和扫描。 |
| [Linear Transformer](https://arxiv.org/abs/2006.16236) 与 [Performer](https://arxiv.org/abs/2009.14794) | 可分核的前缀状态与 softmax 核的随机特征近似。 |
| [DeltaNet](https://arxiv.org/abs/2406.06484) 与 [Gated DeltaNet](https://arxiv.org/html/2412.06464v3) | 用误差修正关联记忆，门控后再作定向写入。 |
| [Mamba-2](https://arxiv.org/abs/2405.21060) 与 [Mamba-3](https://arxiv.org/abs/2603.15569) | 半可分结构下的块内和块间计算，离散化、复数状态及多输入多输出。 |
| [Repeat After Me](https://arxiv.org/abs/2402.01032) | 固定有限状态的复制限制与实验。正文用二进制串的精确索引查询作简化论证。 |
| [Jamba](https://arxiv.org/html/2403.19887v2)、[Qwen3.5 模型卡](https://huggingface.co/Qwen/Qwen3.5-35B-A3B) 与 [Nemotron 3 Ultra](https://arxiv.org/abs/2606.15007) | 已披露的层布局、消融及规模。模型卡配置对应 35B-A3B 这一变体。 |

本章的卷积、线性注意力和缓存容量为教学算例。状态和 KV 的容量随头数、张量形状、数据类型和服务布局改变。未复现大模型训练、质量或吞吐。Jamba 的层比例依据报告的对照实验，而非跨模型比较。

## 多模态语言模型（2026-11-16）

| 原始资料 | 本轮使用范围 |
| --- | --- |
| [ViT](https://arxiv.org/abs/2010.11929) 与 [CLIP](https://arxiv.org/abs/2103.00020) | 图像分块、位置表示、对称图文匹配损失。 |
| [Flamingo](https://arxiv.org/abs/2204.14198)、[BLIP-2](https://arxiv.org/abs/2301.12597) 与 [LLaVA](https://arxiv.org/abs/2304.08485) | 交叉注意力、查询式汇聚、视觉前缀与视觉指令微调。 |
| [Chameleon](https://arxiv.org/abs/2405.09818) 与 [Janus-Pro](https://arxiv.org/abs/2501.17811) | 混合模态序列及理解与生成使用不同视觉表示的设计。 |
| [Qwen2.5-VL](https://arxiv.org/abs/2502.13923) 与 [Qwen3-VL](https://arxiv.org/html/2511.21631) | 动态分辨率、多模态位置处理、多层特征注入及视频时序。 |
| [Whisper](https://arxiv.org/abs/2212.04356)、[EnCodec](https://arxiv.org/abs/2210.13438) 与 [Qwen3-Omni](https://arxiv.org/abs/2509.17765) | 音频转写、残差量化与多码本流式合成。 |
| [MMMU](https://arxiv.org/abs/2311.16502) | 多学科图文评测例。2023 年预印本首发，正文文献按 2024 年会议版本计。 |
| [Gemma 4](https://arxiv.org/html/2607.02770v2) | 第 2.3 节描述的 12B 变体及其图像、音频的直接投影。 |

分块与缓存示例使用教学配置，空间平均的反例假定两张输入图等概率。时刻表评测是用来区分感知、定位与推理的实验设计。未运行公开模型权重或测量 GPU 性能。

## 循环 Transformer 的近期开放成果（2026-11-24）

本轮更新循环模型专题，资料核对至 2026-11-24；扩散专题的资料日期沿用原记录。新增九项原始资料。下面分别标记权重配置、训练对照和发布状态，避免将不同证据混在一起。

| 原始资料 | 使用范围与证据边界 |
| --- | --- |
| [Nanbeige4.2-3B 模型卡](https://huggingface.co/Nanbeige/Nanbeige4.2-3B) 与 [配置](https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/config.json) | 3B 非 embedding / 约 4B 总参数、22 层两轮；最终成绩含后训练。模型文件对后续结构的支持不等于 4.2 权重已经启用，模型卡将 LoopSplit 等新特性归于仍在训练的 4.5。配置访问时页面显示提交 91ed2c3，正式条目保留 main 链接和核对日期。 |
| [Dory 模型卡](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16) | 2026-10-16 发布、4B、6T 主预训练 token，以及同一权重 1/2/4 轮的任务成绩。未使用含 Elo 归一化的混合平均分替代分项结果。 |
| [Dory1.0-4B 报告 v1](https://arxiv.org/html/2611.03998v1) | §6.1 区分旧位置的末轮历史和本步位置的当前轮表示；四轮的逐轮/末轮缓存质量对照。该策略改变读取规则，无需重训能用不等于数值等价。报告中的层/子层计数与模型卡表述有差别，正文不以该计数计算实际模型 FLOPs。输出长度减少不直接视为端到端加速。 |
| [ARLoop v1](https://arxiv.org/html/2611.05234v1) 与 [官方权重](https://huggingface.co/osunlp/ARLoop-1.2B) | 深度注意力窗口沿残差深度而非 token 位置。重点采用 0.6B、180B token、三轮的同配方残差对照；双方本身均为循环模型。1.2B / 500B 为另一规模，不能归因成仅改残差的收益。论文链接公开训练代码、数据处理和中间检查点。 |
| [SenseNova-Loop-9B 模型卡](https://huggingface.co/sensenova/SenseNova-Loop-9B) 与 [官方代码](https://github.com/OpenSenseNova/SenseNova-Loop) | 正式版 2026-11-17；32 层、中间 24 层两轮、3:1 线性/全注意力、双流 mHC、512K。Preview 到正式版分数不充当循环消融。轮数实验的检查点训练关系披露不足，不作为同一双轮权重外推的证据。正文不转述量化显存数据为循环本身的收益。 |
| [Inkling 发布说明](https://thinkingmachines.ai/news/inkling-2-mini/) 与 [模型卡](https://thinkingmachines.ai/model-card/inkling-2-mini/) | 2026-11-20 开放；26.4B 总参数、3.4B 常规单次激活口径、重复执行后约 5.4B 参数使用量；24/48 层。入口重注入、跨轮消息、门控与注意力残差。未裁剪同系列消融与最终模型分开陈述，可变轮数研究变体与三轮正式版分开。未把按显存带宽推算的解码上限写为实测速率。 |
| [GLM-5.4 官方公告](https://z.ai/blog/glm-5.4) | 2026-11-23 披露：750B 级、28 层两轮、全局共享加独立局部 KV、复用稀疏索引。核对时仅承诺后续开放权重，因此单列为规模化披露。逐 token 更新门不等于动态退出。未采用“2T–3T 智能”等宣传口径，也未把线上 TPS 作为架构同条件对照。 |

本轮没有下载或运行上述权重，没有复现训练、benchmark 或 GPU 延迟。新增的生成长度阈值为本书按固定每 token 成本推导的教学算例，明确省略 Prefill、注意力长度变化和工具耗时。各模型结果按原始协议转述，不构造跨协议排名。全文末尾同步更新规模判断，保留逐 token 动态深度、同预算对照和实际调度收益的待验证问题。

## 循环 Transformer 与扩散语言模型（2026-11-10）

核对日期：2026-11-10。正文状态：Draft / Provisional。选题按作者当前学习兴趣先行写作，全书分篇未调整。正式条目独立保存在 `frontiers.bib`，与 `main.bib` 在书末统一编号。

| 原始资料 | 本轮使用范围与证据边界 |
| --- | --- |
| [Universal Transformers](https://arxiv.org/abs/1807.03819) | 深度循环、自适应计算的历史；首发 2018，后有 2019 会议版本。 |
| [Reasoning with Latent Thoughts: On the Power of Looped Transformers](https://arxiv.org/abs/2502.17416) | 表达能力及迭代任务；不将模拟 CoT 的构造等同于训练或效率保证。 |
| [Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach](https://arxiv.org/abs/2502.05171) | 重点核对 v1 §3–4：入口/核心/出口、随机轮数、最后八轮反传、3.5B/800B。 |
| [Scaling Latent Reasoning via Looped Language Models](https://arxiv.org/abs/2510.25741) | 重点核对 v1 §3–5（机制）；另核对 v6 摘要及版本元数据。门目标、7.7T、缓存和 Thinking 版本不混同。 |
| [Mixture-of-Recursions: Learning Dynamic Recursive Depths for Adaptive Token-Level Computation](https://arxiv.org/abs/2507.10524) | v3 摘要与公开架构说明；135M–1.7B、token 深度路由。未复现性能。 |
| [Closing the Loop: Practical Training Recipes for Looped Language Models](https://arxiv.org/abs/2610.00673) | 近期预印本；310B 配方与同数据对照。未把 token 数比值写成 FLOPs 加速。 |
| [Enabling Dynamic Computation in Looped LMs](https://arxiv.org/abs/2610.09013) | 近期预印本；逐轮缓存缺口、动态退出与正则方式。未复现报告的收益。 |
| [LatentLoop: Scaling Looped MoE Models with Asymmetric Compute Allocation](https://arxiv.org/abs/2610.19975) | v1 摘要与全文结构；1.3B–7B 配置、共享 MoE 与分开的注意力参数。正文未引用拟合节约百分比。 |
| [What Sets the Serving Speed of Looped Language Models? Measurements and Optimizations Graded by Exactness](https://arxiv.org/abs/2611.05150) | 2026-11-03 新预印本；只转述其特定引擎的瓶颈观察，不外推通用速度。 |
| [Structured Denoising Diffusion Models in Discrete State-Spaces](https://arxiv.org/abs/2107.03006) | 离散转移、均匀替换及吸收态的源流。 |
| [Diffusion-LM Improves Controllable Text Generation](https://arxiv.org/abs/2205.14217) | 连续向量去噪路线，避免把所有扩散都写成掩码模型。 |
| [Discrete Diffusion Modeling by Estimating the Ratios of the Data Distribution](https://arxiv.org/abs/2310.16834) | 离散分布比率路线；预印本首发 2023，ICML 2024 论文。 |
| [Simple and Effective Masked Diffusion Language Models](https://arxiv.org/abs/2406.07524) | v2 §3–4 及附录：吸收式参数化、加权掩码目标、似然界和采样。 |
| [Your Absorbing Discrete Diffusion Secretly Models the Conditional Distributions of Clean Data](https://arxiv.org/abs/2406.03736) | 吸收式分布比率与干净条件分布联系；首发 2024，所访问页面为 2026 修订 v4。 |
| [Scaling up Masked Diffusion Models on Text](https://arxiv.org/abs/2410.18514) | 首发 2024 / ICLR 2025；到 1.1B 的规模研究。没有把早期成本倍数当常数。 |
| [Large Language Diffusion Models](https://arxiv.org/abs/2502.09992) | v1 §2 和训练配置；1/t 损失、2.3T/8B、可见内容与掩码计分。 |
| [Block Diffusion: Interpolating Between Autoregressive and Diffusion Language Models](https://arxiv.org/abs/2503.09573) | v1 §3–5；块间分解、可见性、干净历史缓存、目标泄露和方差问题。 |
| [Dream 7B: Diffusion Large Language Models](https://arxiv.org/abs/2508.15487) | 论文首发 2025-08，早期项目发布另有时间；正文只记论文年份。AR 初始化路线。 |
| [LLaDA2.0: Scaling Up Diffusion Language Models to 100B](https://arxiv.org/abs/2512.15745) | v2；16B/100B 总参数 MoE、AR 转换及块长训练阶段；没有视为从头训练千亿稠密模型。 |
| [LLaDA2.1: Speeding Up Text Diffusion via Token Editing](https://arxiv.org/abs/2602.08676) | v3；M2T/T2T、概率比近似、块间编辑及基础设施；未直接采用其 TPS 作对照。 |
| [Improved Large Language Diffusion Models](https://arxiv.org/abs/2606.25331) | 原论文摘要配置；8B、12T token、从头全双向训练。未复现任务分数。 |
| [Diffusion Beats Autoregressive in Data-Constrained Settings](https://arxiv.org/abs/2507.15857) | v7；有限数据重复使用且计算较充足的条件，未外推无限数据环境。 |
| [Scaling Beyond Masked Diffusion Language Models](https://arxiv.org/abs/2602.15014) | 噪声家族比较及 1.7B 实证；不把掩码扩散作为唯一候选。 |
| [Revisiting the 16x Pretraining Compute Gap between Diffusion and Autoregressive Language Models](https://arxiv.org/abs/2610.17590) | v2（2026-11-03）；全文方法与摘要。评价口径、块长和架构共同影响成本比，不转写固定倍数结论。 |
| [Looped Diffusion Language Models](https://arxiv.org/abs/2605.26106) | 选择性循环去噪网络的研究实例；不把摘要中的将来公开声明写成代码已经可复现。 |
| [ALoDLM: Adaptively Looped Diffusion Language Models](https://arxiv.org/abs/2610.04198) | 1.7B/8B 自适应循环实例；近期预印本，未复现综合分数。 |
| [LLaDA 官方采样实现](https://github.com/ML-GSAI/LLaDA/blob/main/generate.py) | 核对访问时 main 的候选、低置信度选择和写入条件；没有固定提交哈希，后续重读需重新核对。 |
| [Mercury 3 官方披露](https://www.inceptionlabs.ai/blog/introducing-mercury-3) | 只作为核对日期的商业产品存在证据。未从产品宣传推断噪声、参数量或训练方案，未转录不具同条件比较基础的速度成绩。 |

## 本书自己的计算

- 循环模型的独立参数、重复矩阵成本和逐轮 KV 容量均为明示假设下的代数核算。768 MiB 算例不对应特定发布模型。
- 共享梯度公式采用展平状态后的 Jacobian 约定；有限差分检查 36 个共享核心坐标。逐轮缓存同时与整段前向比较，跨轮共用第一轮缓存为错误对照。
- 标量仿射迭代只解释收敛、发散和任务目标的差别，不是语言模型能力实验。
- 扩散目标先解释一般 Jensen 轨迹界，再采用线性吸收过程的 1/t 掩码交叉熵。固定长度归一化和随机掩码数归一化没有混同。
- 数据分布仅含 00/11，各占一半。条件预测器由已知联合分布精确计算，不通过神经网络训练。有限步反向采用独立揭示与独立条件候选；TV=1/(2K) 仅对此分布及采样器成立。顺序揭示的 TV=0 是对照，不代表一般训练模型没有误差。
- 目标数值积分对全部掩码组合求和，使用 8 点 Gauss–Legendre；本例积分函数在消去 1/t 后为低阶多项式。
- 双向缓存例用一个上下文注意力输出构造下一层键，检查未改 token 的深层键随其他位置改变。它不是完整扩散网络的速度实验。
- 四幅 SVG 为本书原创结构图。图源 `figures/build_frontiers.py`，不复制论文图。

## 未完成的研究范围

本轮没有下载或运行 Huginn、Ouro、LLaDA、Dream 等大模型权重，没有复现其预训练、后训练、benchmark 或 GPU 服务。近期论文以作者报告呈现，前景部分明确为本书判断。没有用 CPU 机制核验支持大规模性能结论。后续可进一步用真实开放权重测量逐轮质量、不同采样预算、缓存近似与同硬件延迟。

