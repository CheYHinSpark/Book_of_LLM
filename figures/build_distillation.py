"""Rebuild original synthetic-data and distillation diagrams."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, WARM, MINT


def data_pipeline():
    d=Diagram(230)
    d.text(380,24,"训练数据由生成与筛选共同决定",21)
    for x,label in [(10,["任务与来源","种子、规则、文档"]),(205,["候选生成","教师、程序或学生"]),
                    (400,["验证与去重","质量、覆盖与难度"]),(595,["学生训练","独立留出评测"])]:
        d.box(x,80,155,65,label,size=17)
        if x>10:d.arrow([(x-40,112),(x,112)])
    d.arrow([(672,145),(672,185),(282,185),(282,145)],ORANGE)
    d.text(475,211,"评测反馈指导下一轮采样；保留来源与版本",17,ORANGE)
    return d.save("r-synthetic-pipeline")


def prefixes():
    d=Diagram(265)
    d.text(380,23,"谁生成前缀与怎样匹配分布是两个选择",21)
    d.box(15,75,170,60,["教师前缀","教师到达的状态"],size=18)
    d.box(15,165,170,60,["学生前缀","学生到达的状态"],size=18)
    d.box(300,115,180,65,["同一可见前缀","教师 q 与学生 p"],WARM,ORANGE,size=18)
    d.arrow([(185,105),(240,105),(240,137),(300,137)])
    d.arrow([(185,195),(240,195),(240,160),(300,160)])
    d.box(580,115,165,65,["匹配目标","正向 KL / 反向 KL"],MINT,GREEN,size=17)
    d.arrow([(480,147),(580,147)])
    d.text(380,248,"教师在学生状态上给反馈，不等于把学生的错误当正确答案",18,GRAY)
    return d.save("r-distillation-prefix")


if __name__=="__main__":
    for fn in (data_pipeline,prefixes): print(fn().name)
