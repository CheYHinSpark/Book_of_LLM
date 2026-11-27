# 书稿图源

审读修订新增 `r-multimodal-timetable.svg` 与 `r-gradient-sinks.svg`，运行 `python figures/build_review.py` 重建，均为本书原创示意。`build_frontiers.py` 将去噪图明确标为时间从 1 到 0；`build_foundations.py` 的 `latent_reordering()` 标明查询一次与逐历史位置的工作。图面对应纸面构造，不是模型感知或训练曲线。

全文整合新增 `book-reading-map.svg`（前言阅读关系）和 `r-system-evidence.svg`（规则档案到验收的数据流），运行 `python figures/build_integration.py` 重建。前言图仅表示问题关联，保持现有两篇和技术演进顺序；案例图不是真实模型轨迹。

可解释性章的原创图为 `r-interpretability-patching.svg`（同位置激活替换与后续重算）和 `r-interpretability-superposition.svg`（三方向叠加及共同激活碰撞），运行 `python figures/build_interpretability.py` 重建。图是教学结构与固定几何构造，不是大模型的实测归因图。

上下文学习章的原创图为 `r-context-adaptation.svg`（适应状态与生命周期）和 `r-context-induction.svg`（归纳头两阶段读取），运行 `python figures/build_context_adaptation.py` 重建。图不充当真实模型的注意力可视化或因果测量。

合成数据与蒸馏章的原创图为 `r-synthetic-pipeline.svg` 与 `r-distillation-prefix.svg`，运行 `python figures/build_distillation.py` 重建。分别说明数据筛选闭环和前缀来源与 KL 方向的区分，不复制论文图。

Agent 章新增两幅原创结构图：`r-agent-interaction.svg`（模型、执行框架与环境的交互）和 `r-agent-clean-grade.svg`（补丁进入干净环境重新验收）。运行 `python figures/build_agents.py` 重建，沿用标准库 SVG 绘图器。图表示教学流程，不是模型轨迹或论文原图。

前沿篇新增四幅原创结构图：`r-loop-unrolling.svg`（共享核心展开）、`r-loop-cache.svg`（分轮缓存）、`r-diffusion-process.svg`（破坏与去噪）、`r-diffusion-block-mask.svg`（块间因果与块内双向）。运行 `python figures/build_frontiers.py` 重建，使用下述基础篇绘图器，不依赖绘图软件。图中数值轨迹为教学示意，不是模型输出或论文原图。

第1至7章的17幅图由本书自行绘制，内容对应正文已有的定义、算例和实验配置。SVG 可缩放，文字、连线和节点保留为矢量对象。第3章整体结构图替换原来的四行路径示意，第5章标签图替换原来的双行输入/标签表，其余图插入对应解释附近。

| 章节 | 图源 |
| --- | --- |
| 第1章 | `f01-token-path.svg`：条件概率路径；`f01-recurrent-state.svg`：循环状态展开 |
| 第2章 | `f02-qkv-reading.svg`：Q/K/V 数据流；`f02-causal-visibility.svg`：因果可见范围；`f02-multiple-heads.svg`：完整输入到多头投影与合并 |
| 第3章 | `f03-swiglu.svg`：门控两分支；`f03-rotary-positions.svg`：单坐标对旋转；`f03-decoder-block.svg`：残差旁路与层堆叠 |
| 第4章 | `f04-cache-growth.svg`：缓存增长时序；`f04-shared-kv-heads.svg`：MHA/GQA/MQA 共享关系；`f04-latent-reordering.svg`：潜在内容计算的投影重排 |
| 第5章 | `f05-labels-and-predictions.svg`：输入、预测和标签；`f05-training-loop.svg`：前向、反向与参数更新 |
| 第6章 | `f06-gradient-accumulation.svg`：按有效目标加权的累积；`f06-learning-rate.svg`：预热与余弦调度 |
| 第7章 | `f07-moe-routing.svg`：top-2 路由与加权；`f07-expert-dispatch.svg`：按专家重排和按原索引返回 |

## 重建

从项目根目录执行：

```powershell
python figures/build_foundations.py
New-Item -ItemType Directory -Force output/pdf | Out-Null
typst compile book.typ output/pdf/book.pdf
```

结构图生成使用 Python 标准库；学习率图使用 ReportLab 4.4.9 的 `LinePlot`，本次采用 Codex 自带 Python 运行环境。正常编译书稿只读取已有 SVG，不要求安装绘图库。图中文字优先使用项目正文同款的 Source Han Serif SC，缺少时回退到 SimSun；学习率图的坐标标签使用 Times。

学习率曲线直接读取 `experiments/pretraining_results.json` 的优化器配置，按正文公式计算第1至400步；右侧放大第1至10步，不在第0步添加虚构的训练记录。该图为调度函数，不是损失或硬件性能测量。

图中标注和图注共同限定示意范围：RNN 的当前状态预测下一项；注意力头各自读取完整输入；RoPE 图只展示一个坐标对；MLA 重排图暂不加入旋转位置分支；梯度累积期间参数保持不变；MoE 两幅图分别采用 top-2 与 top-1。修改图时需同时核对对应正文。
