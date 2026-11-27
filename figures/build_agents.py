"""Original agent diagrams; no paper figures or measured model trajectories."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, PALE, WARM, MINT


def interaction_loop():
    d = Diagram(300)
    d.text(380, 24, "一次任务由多次模型决策和环境反馈组成", 21)
    d.box(15, 85, 190, 78, ["模型", "从可见上下文选择行动"], size=17)
    d.box(285, 85, 190, 78, ["执行框架", "校验、派发与记录"], WARM, ORANGE, size=17)
    d.box(555, 85, 190, 78, ["环境", "文件、进程或远端状态"], MINT, GREEN, size=17)
    d.arrow([(205, 110), (285, 110)])
    d.text(245, 84, "调用", 17, BLUE)
    d.arrow([(475, 110), (555, 110)], ORANGE)
    d.text(515, 84, "执行", 17, ORANGE)
    d.arrow([(555, 145), (475, 145)], GREEN)
    d.arrow([(285, 145), (205, 145)], GREEN)
    d.text(515, 180, "返回结果与状态", 17, GREEN)
    d.text(245, 180, "构造下一轮上下文", 17, GREEN)
    d.box(190, 223, 380, 48, "任务验收读取最终状态与交付物", size=18)
    d.arrow([(650, 163), (650, 247), (570, 247)], GRAY)
    d.text(380, 295, "模型声称完成、工具返回成功和任务验收通过分别记录", 17, GRAY)
    return d.save("r-agent-interaction")


def clean_regrade():
    d = Diagram(270)
    d.text(380, 24, "只搬运交付物，在干净环境中独立验收", 21)
    d.box(15, 85, 190, 90, ["工作环境", "代码、测试、临时状态"], size=18)
    d.box(285, 100, 190, 60, ["候选补丁", "只含允许交付的修改"], WARM, ORANGE, size=17)
    d.box(555, 85, 190, 90, ["干净的初始环境", "应用补丁与独立测试"], MINT, GREEN, size=17)
    d.arrow([(205, 130), (285, 130)])
    d.arrow([(475, 130), (555, 130)], ORANGE)
    d.text(380, 204, "工作环境中的依赖修改和测试输出不会随补丁自动迁移", 18, GRAY)
    d.text(380, 244, "重新验收限制可钻的空子；测试覆盖仍需另行检查", 18, GRAY)
    return d.save("r-agent-clean-grade")


if __name__ == "__main__":
    for build in (interaction_loop, clean_regrade):
        print(build().name)
