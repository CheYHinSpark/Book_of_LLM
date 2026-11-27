大语言模型之书：2026-11-27 审读修订稿配套材料
================================================

本说明对应封面日期为 2026-11-27 的书稿。使用 Git 仓库时，直接在包含 book.typ 的
项目根目录运行；仓库本身已包含正文、图与实验结果，不需要另行下载配套 ZIP。
若使用该日期的配套 ZIP，解压后进入包含 book.typ 的根目录运行；包内 manifest.json
记录各文件的 SHA-256。Git 仓库不保存压缩包和生成清单，请保留结果 JSON 的运行环境记录。

一、先跑一个不需要模型权重的小例子

需要 Python 3.10+ 和 NumPy（requirements.txt：>=1.24,<3）。在项目根目录执行：

    python -m pip install -r experiments/requirements.txt
    python experiments/review_checks.py

预期输出：
    Passed value aggregation, RMSNorm Jacobian, inverse scale and V-scale local checks.

并生成 experiments/review_results.json。它核验局部数学关系，不训练论文模型。
本次新增记录使用 Python 3.13.2、NumPy 2.3.2、CPU float64；已有结果各自保留原环境。

二、检查书末完整草稿

    python experiments/integration_checks.py

integration_results.json 的 policy.cross_boundary.nights 应分别引用 P1、P2，
可报金额分别为 45000、50000 分，total_cents 为 95000，状态为 draft。
输入槽位是纸面示意，程序没有调用语言模型解析原话。八种原情境的断言继续保留。

三、重编书稿

需要 Typst 0.15 和可用的中文字体。建议安装 Source Han Serif SC（思源宋体）；
book-style.typ 与 cyhs_template.typ 另列 SimSun 等回退字体。字体不同可能改变分页，
文中页码由引用自动生成，不要手改。已有图与结果已经放在包中，直接编译无需训练。

Windows PowerShell：
    New-Item -ItemType Directory -Force output/pdf | Out-Null
    typst compile book.typ output/pdf/book.pdf

若重新生成矢量图，可运行 figures/build_review.py、build_frontiers.py、
build_integration.py；完整图源说明在 figures/README.md。既有学习率曲线的重建
另需 ReportLab，普通编译只读取已有图，不需要安装该绘图库。

四、其余实验与材料

十三项教学脚本及先后关系见 experiments/README.md 与书末索引。
mini_decoder.py 的六条循环字符训练与 pretraining_walkthrough.py 的中文短句训练
使用独立模型、词表和结果；重跑后请重新编译，正文会读取新的 JSON 数值。
循环模型的扩展资料在 references/looped-model-details.typ，保持原资料核对日期。
引用论文和研究源的使用边界见 references/frontiers-notes.md。

材料包含正文、样式、图源、教学脚本及已有结果，不含大模型权重、论文训练数据或 GPU 基准。
确定性程序上的通过比例不能作为真实 Agent 能力成绩。各算例的特殊假设仍以正文为准。
