"""Reading map and end-to-end evidence pipeline, original SVG schematics."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, WARM, MINT


def reading_map():
    d = Diagram(355)
    d.text(380, 20, '沿计算过程建立基础，沿技术演进追踪前沿', 21)
    xs = [10, 205, 400, 595]
    for x, text in zip(xs, [['概率与表示', 'Transformer'], ['语料与优化', 'MoE 与训练系统'],
                            ['后训练', '生成与服务'], ['评测', '复现与判断']]):
        d.box(x, 57, 155, 62, text, size=18)
    for x in xs[:-1]:d.arrow([(x+155,88),(x+195,88)])
    rows = [(164, '表示与架构', '多模态 · SSM · 循环 · 扩散'),
            (222, '推理与交互', '推理时计算 · 推理 RL · 检索记忆 · Agent'),
            (280, '学习与检验', '合成蒸馏 · ICL 与适应 · 机制解释 · 可靠性')]
    for y, title, text in rows:
        d.box(10,y,155,43,title,fill=WARM,size=18)
        d.box(205,y,545,43,text,fill=MINT,size=17)
        d.arrow([(165,y+21),(205,y+21)],ORANGE)
    d.text(380,344,'沿着相同的问题，在基础机制与前沿方法之间往返',16,GRAY)
    return d.save('book-reading-map')


def evidence_pipeline():
    d=Diagram(300)
    d.text(380,22,'从问题约束到可验收的交付物',21)
    for x,text in [(15,['问题','日期与城市']), (215,['来源','版本与适用范围']),
                   (415,['执行','规则与逐项计算']), (615,['交付','草稿或弃答'])]:
        d.box(x,65,130,65,text,size=17)
    for x in [145,345,545]:d.arrow([(x,98),(x+70,98)])
    d.box(215,185,330,55,['独立验收：版本、来源、金额与状态','逐项记录失败，保留可回查原文'],fill=MINT,size=17)
    d.arrow([(680,130),(680,212),(545,212)],ORANGE)
    d.text(380,278,'语言模型可参与解析与表达；工具、检索、权限和验收另有明确职责',17,GRAY)
    return d.save('r-system-evidence')


if __name__ == '__main__':
    for fn in (reading_map,evidence_pipeline):print(fn().name)
