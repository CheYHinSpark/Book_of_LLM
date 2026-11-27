# 书稿实验

2026-11-27 的 `review_checks.py` 核验 AᵀG、RMSNorm Jacobian 与 1/a 尺度关系、V-scale Jacobian 和仅反向算子的定义；保存 Python/NumPy 版本与 float64 数值误差。没有训练原论文模型。`integration_checks.py` 在八个原情境之外增加跨生效日两晚的 P1/P2 归属与 95000 分草稿，并保留 145000/154000 分的逐项/合并错误对照。所有槽位为明示构造，未作 LM 解析。

首次运行和结果边界见根目录 `COMPANION_README.txt`。Git 仓库已包含配套源码；若使用 2026-11-27 配套 ZIP，其 `manifest.json` 记录版本及文件哈希。仓库保留编译需要的结果 JSON，生成的 `.npz` 权重与检查点仅在本地保留并忽略，可按下列顺序重建。

全文整合脚本 `integration_checks.py` 使用 NumPy float64，输出 `integration_results.json`。精确核验校准反例、风险与覆盖、语义分组、共形秩、首次通过验证、两样本组基线梯度，并执行八种虚构档案情境及逐晚金额对照。没有 LM、检索器、NLI 或攻击防御模型；固定程序断言不作为真实 Agent 成功率。

可解释性章使用独立脚本 `interpretability_checks.py`，NumPy float64、固定种子 20261126，输出 `interpretability_results.json`。最小二乘探针读取已知结构中的未使用副本，随后核验坐标替换、OR 冗余消融、三方向叠加的八种二值组合、字典缩放与 RMS 归一化。没有训练语言模型或 SAE，不测量真实回路恢复能力。单副本干预离开观测支持的边界在正文说明。

实验提供基础篇的 CPU 数值参考与一个可训练的小 Decoder，不报告 GPU 吞吐或真实助理能力排名。

合成数据与蒸馏的独立脚本 `distillation_checks.py` 使用 NumPy float64，输出 `distillation_results.json`。它检查交叉熵及温度梯度、固定状态三分类拟合、冻结访问权重与完整目标的两步梯度，并精确传播二项计数的递归转移；不训练语言模型。尾部例为每代 20 样本、初始概率 0.05，原始材料对照保留含一次罕见事件的固定 20 样本，不是论文的大模型复现。

在项目根目录运行：

```powershell
python -m pip install -r experiments/requirements.txt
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

已有 NumPy 时可直接运行脚本。依赖范围见 `requirements.txt`；较早三个脚本的已有记录使用 Python 3.13.9、NumPy 2.1.3，精确依赖见 `requirements-lock.txt`。`moe_training.py`、`pretraining_walkthrough.py` 和 `systems_serving.py` 的记录使用 Python 3.12.14、NumPy 2.3.5，版本随各自结果保存。运行固定随机种子、使用 CPU，主要计算为 float64；低精度更新例显式使用 FP16/FP32。

`f02_attention.py` 独立比较矩阵与标量实现，并核验因果掩码、逐前缀计算、置换等变性和批量多头形状。移除掩码是反向对照。点积分数的方差实验采用独立标准正态输入，只检查缩放解释所用的简化假设，不将其外推为真实模型的训练结论。

`f02_results.json` 保留已运行实验的完整记录，应随代码变更重新生成。正文中的注意力代码从脚本标记区间读取，手算例子则在正文逐步展开；不再把核验误差表当作主要解释。

`mini_decoder.py` 实现单层 Pre-RMSNorm、双头 RoPE 注意力、SwiGLU、共享 embedding/输出矩阵及解析反向传播。六条循环字符序列、每条八个输入位置用于 200 步全批次 AdamW 教学训练。十一组参数各抽三个坐标做中心差分，阈值 `1e-7`；训练完成后检查分块缓存 logits，阈值 `1e-10`。生成 `decoder_results.json` 和 `mini_decoder.npz`，后者为后续核验使用的权重。

`pretraining_walkthrough.py` 复用 `MiniDecoder` 类，但独立建立14项字符词表和2832参数模型，不读取或覆盖循环字符权重。12条中文训练短句与4条验证短句在代码中完整列出；BOS/EOS 标记文档，允许片段内跨文档因果读取。68项训练流按长度8、起点间隔8切为9行，最后一行右侧补 PAD，合计67个有效目标。正文读取 `pretraining_results.json` 中的输入、标签、掩码、逐位置交叉熵和训练记录。

新实验对11组参数各抽3个坐标检查反向；把16和11个有效目标的两个微批次正确加权，与整批梯度比较，另保留错误均分的反向对照，并检查改变掩码位置的标签不影响损失。一次单独的 SGD 更新之后，持续训练另从相同初始化开始，使用微批量2、累积2次、400步 AdamW、10步预热与单周期余弦退火。第100步保存 `pretraining_checkpoint.npz`，包含权重、Adam 两份历史、取样器状态、更新数与有效 token 数；在同一代码与配置下恢复后运行12步，与不中断路径比较。语料、词表、调度与环境版本另随结果保存。

`foundations_checks.py` 必须在训练脚本之后运行，它读取相同权重核验 SFT 标签 mask，并独立核验 RoPE 相对旋转、MoE 分派、合成 scaling 系数恢复、在线 softmax、DPO 梯度与标量优化、推测采样分布、INT8 舍入界和 Pass@k 的枚举结果。DPO 梯度阈值为 `1e-9`，其余精确代数检查通常使用 `1e-12`。生成 `foundations_results.json`。

`moe_training.py` 独立生成二维合成回归数据，训练三个八维 tanh FFN 专家和 top-1 softmax 路由器，保留原门值。108 个参数在训练前逐坐标检查中心差分，误差阈值 `1e-7`；分派结果和辅助项中的硬频率按局部常数求导。两组从同一份初始参数出发，分别使用 0、0.05 的均衡系数，以 Adam 进行 1000 次全批次更新。512 个训练输入与 256 个独立验证输入来自相同分布，目标为 `sin(3*x[0]) + x[1]**2`。初始化有意偏向专家 1，用来观察后续路由调整。生成 `moe_training_results.json`，正文直接读取损失和分派数；这是一组固定种子的机制观察，不测量语言模型能力或 GPU 性能。

`systems_serving.py` 为第8、10章补充 CPU 机制核验，独立生成 `systems_serving_results.json`。分块矩阵乘法覆盖非整块边界，FFN 比较列切分及对应行切分；因果在线注意力覆盖整段提示、带前缀的块输入和单位置解码，块宽使用1、2、4、16，并显式跳过每行完全不可见的块。另以三候选条件分布精确枚举两位置推测采样的草稿、接受、残差与后续生成，和普通自回归的两位置分布比较。缓存核验独立初始化 MiniDecoder，强制在第二项草稿拒绝，裁剪到已接受前缀再输入修正token；保留全部草稿缓存作为错误对照。浮点例演示十次小更新分别写入FP16和FP32主参数的结果。代数和正确缓存差阈值为 `1e-12`，错误缓存对照要求差大于 `1e-5`。该脚本不读取或改写已有训练权重，不依赖 CUDA，也不报告 GPU 性能。

早期循环字符模型只在训练序列上评估。中文短句训练与 MoE 回归各有留出材料，但都只是固定种子的微型机制实验，不构成真实语言模型能力评测。其他检查使用人造矩阵或有限概率分布，只支持各章明示的性质。脚本失败时会抛出断言；请处理失败后再更新书稿中的结果。

## 上下文学习与测试时适应

`context_adaptation.py` 独立生成 `context_adaptation_results.json`，仅使用有限预测器与 NumPy float64。它核验两候选规则的 Bayes 更新与顺序不变性、固定单位投影下线性读取与一步梯度下降、岭回归、熵下降而正确概率降低的反例、只用已观察反馈的标量快权重、冲突任务的保留折中，以及更新投影后的缓存差。没有训练 Transformer 或运行真实 ICL/TTT；输出中的局部预测不当作模型能力成绩。

## 前沿篇的循环与扩散机制

`frontier_mechanisms.py` 独立生成 `frontier_results.json`。Python 3.13.2、NumPy 2.3.2、CPU、float64，固定随机种子；不读取已有训练权重。三轮共享核心是单头因果注意力、残差和 tanh FFN，宽度8，六个矩阵共384个可学习参数，embedding与输出头共80个参数固定。共享梯度与三份独立调用的梯度和比较；36个坐标中心差分误差阈值为1e-7，精确缓存误差阈值为1e-12。丢弃早轮梯度和跨轮复用第一轮缓存是错误对照。

扩散实验使用只含00、11的已知分布，条件概率精确计算，枚举1、2、4、8、16、32步的独立揭示反向转移。与数据的总变差距离为本例专属的1/(2K)，顺序揭示作为零误差对照。全部掩码组合与8点Gauss–Legendre积分检查带1/t和不带权重的不同目标；单独的双向注意力算例检查未改token的下一层键变化。两章直接读取结果，不把这些机制检查当成大型语言模型训练、质量评测或加速证据。

## 缓存的分块掩码与位置偏移

第四章正文集中解释缓存复用与存储代价，这里记录分块输入的实现细节。设缓存已有 `P` 个位置，新输入块有 `U` 个位置。从零计数时，新块第 `i` 行在完整序列中的位置是 `P+i`，注意力允许读取的键下标满足 `j <= P+i`。这既包括全部旧前缀，也包括新块中截至当前行的位置。

例如已有三个位置，再输入两个位置，掩码应有两行、五列。用 1 表示允许连接、0 表示禁止连接：

```text
1 1 1 1 0
1 1 1 1 1
```

新块第一行不能读取第二个新位置，但可以读取三个旧位置。直接使用二阶下三角矩阵会遗漏旧前缀。RoPE 的两个新位置编号也应为 3、4，不能在每次调用时从 0 开始。

固定同一组参数，把同一段文本一次完整输入，再分块输入并拼接各块 logits，两者应在数值误差内一致。`mini_decoder.py` 保留这项检查；比较 logits 可以发现尚未改变最终所选 token 的数值偏差。

## Agent 的脚本化环境与独立验收

`agent_environment.py` 使用 Python 标准库，不调用或训练语言模型。它在工作区 `tmp/agent-environment/` 下创建临时仓库，目录在退出时清理，固定源程序由新的 Python 子进程执行。控制脚本预先安排读取实现、读取测试、增加边界用例、复现、修复和复查六次工具调用；从新初始状态重放，比较完整事件和文件摘要。

独立验收器只接收候选实现，使用另一个临时环境和五项固定期望。正确候选本地 3/3、独立 5/5；常数候选在专设单例测试 1/1、独立 1/5；清空本地列表会触发弱验证器 0/0 的假通过，但原错误实现仍不能通过独立验收。另检查写入前摘要过期时拒绝编辑，并有限枚举四次独立尝试的“至少一次”与“全部成功”，核对组合估计和角色掩码。

结果写入 `agent_environment_results.json`，包含 Python 版本、实际行动/观察、验收分项、候选摘要与计算例子。没有模型自主选择、采样或学习，也不测量真实 Agent、容器集群和远端服务的质量或性能。
