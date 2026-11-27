"""Original diagrams for context learning and adaptation."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, WARM, MINT


def adaptation_paths():
    d=Diagram(290)
    d.text(380,22,"适应发生在哪里，状态保留到什么时候",21)
    for y,label,middle,right in [
        (65,"上下文学习","示例 → 激活与 KV","基础参数固定"),
        (140,"测试时训练","可用反馈 → 更新 φ","逐任务重置或持续"),
        (215,"持续学习","任务流 → 保留更新","检查旧能力与迁移")]:
        d.box(12,y,155,48,label,size=18)
        d.box(245,y,250,48,middle,fill=WARM,size=18)
        d.box(570,y,175,48,right,fill=MINT,size=17)
        d.arrow([(167,y+24),(245,y+24)])
        d.arrow([(495,y+24),(570,y+24)])
    d.text(380,283,"外部记忆另存信息；需说明何时检索、何时失效",17,GRAY)
    return d.save("r-context-adaptation")


def induction():
    d=Diagram(265)
    d.text(380,23,"归纳头的两阶段读取示意",21)
    tokens=[("A",40),("B",190),("…",340),("A",490),("?",640)]
    for token,x in tokens:d.box(x,110,80,48,token,size=24)
    d.arrow([(80,110),(80,70),(230,70),(230,110)],ORANGE)
    d.text(155,47,"先将前项 A 的特征带到 B 位置",17,ORANGE)
    d.arrow([(530,158),(530,207),(230,207),(230,158)],BLUE)
    d.text(380,232,"后一个 A 匹配 B 位置中的 A 特征，再读出 B",18,BLUE)
    d.arrow([(570,134),(640,134)],GREEN)
    return d.save("r-context-induction")


if __name__=="__main__":
    for fn in (adaptation_paths,induction):print(fn().name)
