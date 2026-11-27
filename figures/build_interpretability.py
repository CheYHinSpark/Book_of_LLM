"""Original causal intervention and sparse dictionary schematics."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, WARM, MINT


def patching():
    d = Diagram(285)
    d.text(380, 22, "同一内部位置的激活替换与后续重算", 21)
    for y, label, state, answer in [(62, "对照输入", "保存激活 aᶜ", "记录 mᶜ"),
                                    (159, "改动输入", "替换为 aᶜ", "重算后续 mᵖ")]:
        d.box(18, y, 150, 52, label, size=18)
        d.box(270, y, 190, 52, state, fill=WARM, size=18)
        d.box(565, y, 175, 52, answer, fill=MINT, size=18)
        d.arrow([(168, y+26), (270, y+26)])
        d.arrow([(460, y+26), (565, y+26)])
    d.arrow([(365, 114), (365, 159)], ORANGE)
    d.text(482, 137, "只替换选定节点", 17, ORANGE)
    d.text(380, 246, "另跑未替换的改动输入，记录基线 mᵏ", 18, GRAY)
    d.text(380, 273, "位置、候选与评分保持一致；其他节点由当前运行计算", 17, GRAY)
    return d.save("r-interpretability-patching")


def dictionary():
    d = Diagram(280)
    d.text(380, 22, "三个稀疏特征方向，共用二维空间", 21)
    origin = (165, 153)
    for end, label, tx, ty, color in [((265,153), "d₁",286,153,BLUE),
                                     ((115,66), "d₂",98,51,ORANGE),
                                     ((115,240), "d₃",95,253,GREEN)]:
        d.arrow([origin,end],color)
        d.text(tx,ty,label,20,color)
    d.circle(*origin, 3, fill=GRAY, color=GRAY)
    d.box(353, 62, 385, 62, ["单特征激活：三个方向可区分", "每次只使用一部分字典"], fill=MINT, size=18)
    d.box(353, 155, 385, 66, ["三个同时激活：d₁ + d₂ + d₃ = 0", "与全不激活发生碰撞"], fill=WARM, size=18)
    d.text(525, 251, "该固定构造展示稀疏性条件，不是训练结果", 16, GRAY)
    return d.save("r-interpretability-superposition")


if __name__ == "__main__":
    for fn in (patching, dictionary):
        print(fn().name)
