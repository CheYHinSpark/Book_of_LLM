"""Editable SVG schematics and a ReportLab plot for chapters F01--F07.

Run from the project root with the bundled Python. Structural drawings use
only the standard library; the learning-rate plot uses ReportLab's LinePlot.
"""
from html import escape
import json
import math
from pathlib import Path

BLUE = "#02468a"
PALE = "#f3f7fb"
ORANGE = "#9c5719"
WARM = "#fff3e5"
GRAY = "#697580"
LIGHT = "#f2f4f6"
GREEN = "#28654f"
MINT = "#eef7f2"
RED = "#a64440"
ROOT = Path(__file__).resolve().parent


class Diagram:
    def __init__(self, height, width=760):
        self.width, self.height = width, height
        self.elements = []

    def rect(self, x, y, width, height, fill=PALE, stroke=BLUE, dash=False, radius=5):
        dashed = ' stroke-dasharray="6 5"' if dash else ""
        self.elements.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"{dashed}/>')

    def text(self, x, y, content, size=18, color="#202b33", anchor="middle"):
        lines = content if isinstance(content, (list, tuple)) else [content]
        for index, line in enumerate(lines):
            baseline = y + (index - (len(lines) - 1) / 2) * (size + 6)
            self.elements.append(
                f'<text x="{x}" y="{baseline}" font-size="{size}" fill="{color}" '
                f'text-anchor="{anchor}" dominant-baseline="middle">{escape(str(line))}</text>')

    def box(self, x, y, width, height, text, fill=PALE, stroke=BLUE, size=18, dash=False):
        self.rect(x, y, width, height, fill, stroke, dash)
        self.text(x + width / 2, y + height / 2, text, size)

    def line(self, points, color=GRAY, arrow=False, dash=False, width=1.8):
        marker = f' marker-end="url(#{color[1:]})"' if arrow else ""
        dashed = ' stroke-dasharray="6 4"' if dash else ""
        self.elements.append(
            '<polyline points="' + " ".join(f"{x},{y}" for x, y in points)
            + f'" fill="none" stroke="{color}" stroke-width="{width}" '
            + f'stroke-linejoin="round"{marker}{dashed}/>')

    def arrow(self, points, color=BLUE, dash=False):
        self.line(points, color, arrow=True, dash=dash)

    def circle(self, x, y, radius, text=None, color=BLUE, fill="white", size=18):
        self.elements.append(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" '
            f'stroke="{color}" stroke-width="1.6"/>')
        if text is not None:
            self.text(x, y, text, size, color)

    def save(self, name):
        colors = (BLUE, GRAY, ORANGE, GREEN, RED)
        definitions = "".join(
            f'<marker id="{color[1:]}" viewBox="0 0 8 8" refX="7" refY="4" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 8 4 L 0 8 Z" fill="{color}"/></marker>' for color in colors)
        height = self.height + 12
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
               f'height="{height}" viewBox="0 0 {self.width} {height}">'
               f'<defs>{definitions}</defs><g font-family="Source Han Serif SC, SimSun, serif">'
               + "\n".join(self.elements) + '</g></svg>\n')
        path = ROOT / f"{name}.svg"
        path.write_text(svg, encoding="utf-8")
        return path


def token_path():
    d = Diagram(142)
    nodes = [(15, "起始"), (215, "我"), (415, "我爱"), (615, "我爱猫")]
    for x, text in nodes:
        d.box(x, 20, 130, 44, text)
    for x, probability, remaining in [(145, "0.4", "0.6"), (345, "0.5", "0.5"), (545, "0.2", "0.8")]:
        d.arrow([(x, 42), (x + 70, 42)])
        d.text(x + 35, 10, probability, size=17, color=BLUE)
        d.arrow([(x - 65, 64), (x - 65, 99)], GRAY)
        d.box(x - 120, 100, 110, 33, "其他续写", LIGHT, GRAY, size=17)
        d.text(x - 24, 82, remaining, size=16, color=GRAY)
    return d.save("f01-token-path")


def recurrent_state():
    d = Diagram(180)
    d.box(15, 72, 90, 43, "初始 h0", LIGHT, GRAY, size=17)
    for index, x in enumerate([180, 380, 580], 1):
        d.box(x, 67, 145, 53, f"更新得到 h{index}")
        d.arrow([(105 if index == 1 else x - 55, 93.5), (x, 93.5)])
        d.box(x + 22, 146, 100, 32, f"输入 x{index}", LIGHT, GRAY, size=17)
        d.arrow([(x + 72, 146), (x + 72, 120)])
        d.box(x + 10, 10, 125, 32, f"预测 x{index + 1}", MINT, GREEN, size=17)
        d.arrow([(x + 72, 67), (x + 72, 42)], GREEN)
    return d.save("f01-recurrent-state")


def qkv_reading():
    d = Diagram(260)
    d.box(15, 100, 105, 65, ["输入 X", "T × d"])
    for y, name, shape in [(15, "Q = X WQ", "T × dk"), (100, "K = X WK", "T × dk"), (185, "V = X WV", "T × dv")]:
        d.box(220, y, 150, 62, [name, shape])
        d.arrow([(120, 132), (165, 132), (165, y + 31), (220, y + 31)])
    d.box(440, 30, 140, 55, ["Q Kᵀ / √dk", "匹配分数"], size=17)
    d.arrow([(370, 46), (440, 46)])
    d.arrow([(370, 131), (410, 131), (410, 72), (440, 72)])
    d.box(620, 30, 125, 55, ["逐行", "softmax"], size=17)
    d.arrow([(580, 57), (620, 57)])
    d.box(620, 185, 125, 62, ["A V → O", "T × dv"], MINT, GREEN, size=17)
    d.arrow([(682, 85), (682, 185)], GREEN)
    d.text(707, 135, "A", color=GREEN)
    d.arrow([(370, 216), (620, 216)], GREEN)
    d.text(490, 196, "被读取的内容", size=17, color=GREEN)
    return d.save("f02-qkv-reading")


def causal_visibility():
    d = Diagram(245)
    left, top, cell = 205, 43, 58
    tokens = ["BOS", "我", "爱"]
    d.text(292, 12, "被读取位置的输入", size=18)
    d.text(76, 130, ["发起查询", "的位置"], size=18)
    for column, token in enumerate(tokens):
        d.text(left + cell * (column + 0.5), 32, token, size=17)
    for row, token in enumerate(tokens):
        d.text(155, top + cell * (row + 0.5), token, size=18)
        for column in range(3):
            x, y = left + column * cell, top + row * cell
            fill = PALE if column <= row else LIGHT
            d.rect(x, y, cell, cell, fill, "#c6d1db", radius=0)
            if column <= row:
                d.circle(x + cell / 2, y + cell / 2, 6, color=BLUE, fill=BLUE)
            else:
                d.line([(x + 22, y + 22), (x + 36, y + 36)], GRAY)
                d.line([(x + 36, y + 22), (x + 22, y + 36)], GRAY)
    d.rect(left, top + cell, 3 * cell, cell, "none", ORANGE, radius=0)
    d.arrow([(438, 130), (left + 3 * cell + 4, 130)], ORANGE)
    d.text(595, 119, ["输入“我”的这一行预测“爱”", "能读 BOS、我，不能读下一列“爱”"], size=17, color=ORANGE)
    d.text(292, 234, "蓝点：允许读取    灰叉：屏蔽未来", size=16, color=GRAY)
    return d.save("f02-causal-visibility")


def multiple_heads():
    d = Diagram(235)
    d.box(15, 82, 120, 64, ["完整输入 X", "宽度 d = 8"], size=17)
    for y, index in [(15, 1), (150, 2)]:
        d.box(210, y, 180, 65, [f"头 {index}：Q/K/V", "各自投影 8 → 4", "独立注意力读取"], size=16)
        d.arrow([(135, 114), (170, 114), (170, y + 32), (210, y + 32)])
        d.box(435, y + 7, 95, 50, [f"输出 O{index}", "4 维"], size=17)
        d.arrow([(390, y + 32), (435, y + 32)])
        d.arrow([(530, y + 32), (553, y + 32), (553, 114), (590, 114)])
    d.box(590, 82, 155, 64, ["拼接，再乘 WO", "4 + 4 → 8 维"], MINT, GREEN, size=17)
    d.text(380, 233, "两个头都读取完整输入；各自重新组合特征", size=17, color=GRAY)
    return d.save("f02-multiple-heads")


def swiglu():
    d = Diagram(240)
    d.box(15, 90, 100, 55, ["输入 x", "d 维"], size=17)
    d.box(185, 15, 115, 52, ["乘 W1", "d → m"], size=17)
    d.box(350, 15, 115, 52, ["SiLU", "a · sigmoid(a)"], size=16)
    d.box(185, 175, 115, 52, ["乘 W3", "d → m"], size=17)
    for y in [41, 201]:
        d.arrow([(115, 117), (145, 117), (145, y), (185, y)])
    d.arrow([(300, 41), (350, 41)])
    d.arrow([(465, 41), (535, 41), (535, 95)])
    d.arrow([(300, 201), (535, 201), (535, 139)])
    d.circle(535, 117, 22, "×", fill=WARM, color=ORANGE, size=26)
    d.box(610, 90, 130, 55, ["乘 W2 → y", "m → d"], MINT, GREEN, size=17)
    d.arrow([(557, 117), (610, 117)], GREEN)
    d.text(535, 164, "逐坐标相乘", size=16, color=ORANGE)
    return d.save("f03-swiglu")


def rotary_positions():
    d = Diagram(255)
    for index, cx in enumerate([125, 380, 635]):
        cy, radius = 115, 63
        d.circle(cx, cy, radius, color="#cbd3db")
        d.line([(cx - 80, cy), (cx + 80, cy)], "#cbd3db", width=1)
        d.line([(cx, cy + 78), (cx, cy - 78)], "#cbd3db", width=1)
        d.line([(cx, cy), (cx + radius, cy)], BLUE, arrow=True, width=4)
        angle = index * math.pi / 2
        end = (cx + radius * math.cos(angle), cy - radius * math.sin(angle))
        d.arrow([(cx, cy), end], ORANGE)
        d.text(cx, 19, ["同一位置", "相隔一个位置", "相隔两个位置"][index], size=18)
        d.text(cx, 215, ["夹角 0，点积 1", "夹角 π/2，点积 0", "夹角 π，点积 -1"][index], size=17)
    d.text(380, 247, "蓝色：固定查询 q    橙色：按位置旋转后的键 k", size=17, color=GRAY)
    return d.save("f03-rotary-positions")


def decoder_block():
    d = Diagram(620)
    d.text(380, 16, "token 编号", size=18)
    d.box(250, 40, 260, 43, "Embedding")
    d.arrow([(380, 28), (380, 40)])
    d.rect(155, 96, 470, 379, "none", GRAY, dash=True)
    d.text(680, 283, ["重复", "L 层"], color=GRAY)
    d.box(260, 120, 240, 39, "RMSNorm 1")
    d.box(250, 185, 260, 57, ["因果注意力", "Q、K 应用 RoPE"], size=18)
    d.arrow([(380, 83), (380, 120)])
    d.arrow([(380, 159), (380, 185)])
    d.circle(380, 270, 17, "+", color=GREEN, fill=MINT, size=25)
    d.arrow([(380, 242), (380, 253)])
    d.arrow([(380, 105), (200, 105), (200, 270), (363, 270)], GREEN)
    d.text(215, 181, "X", color=GREEN)
    d.box(260, 305, 240, 39, "RMSNorm 2")
    d.box(260, 370, 240, 40, "SwiGLU")
    d.arrow([(380, 287), (380, 305)])
    d.arrow([(380, 344), (380, 370)])
    d.circle(380, 444, 17, "+", color=GREEN, fill=MINT, size=25)
    d.arrow([(380, 410), (380, 427)])
    d.arrow([(380, 295), (580, 295), (580, 444), (397, 444)], GREEN)
    d.text(565, 355, "U", color=GREEN)
    d.box(250, 497, 260, 40, "最终 RMSNorm")
    d.box(230, 565, 300, 43, "输出头 → logits → softmax", MINT, GREEN, size=18)
    d.arrow([(380, 461), (380, 497)])
    d.arrow([(380, 537), (380, 565)])
    return d.save("f03-decoder-block")


def cache_growth():
    d = Diagram(197)
    d.box(15, 25, 175, 48, ["Prefill 输入", "我、爱"], size=17)
    d.arrow([(190, 49), (245, 49)])
    d.box(245, 15, 260, 58, ["本层缓存：KV(我)、KV(爱)", "只有已处理的两个位置"], size=17)
    d.box(570, 25, 175, 48, ["末位置 logits", "选出“猫”"], MINT, GREEN, size=17)
    d.arrow([(505, 49), (570, 49)], GREEN)
    d.arrow([(657, 73), (657, 99), (102, 99), (102, 127)], GREEN)
    d.text(380, 88, "“猫”被选出以后，下一次才送进模型", size=17, color=GREEN)
    d.box(15, 127, 175, 60, ["Decode 输入“猫”", "计算 q猫、k猫、v猫"], size=17)
    d.box(245, 120, 260, 74, ["保留旧 KV，追加新 KV", "KV(我)、KV(爱)、KV(猫)", "Q 不作为历史缓存"], size=17)
    d.arrow([(190, 157), (245, 157)])
    d.box(570, 125, 175, 64, ["q猫 读取全部 KV", "预测下一项"], MINT, GREEN, size=17)
    d.arrow([(505, 157), (570, 157)], GREEN)
    return d.save("f04-cache-growth")


def shared_kv_heads():
    d = Diagram(166)
    for panel, (title, groups) in enumerate([("MHA：四组 KV", [0, 1, 2, 3]), ("GQA：两组 KV", [0, 0, 1, 1]), ("MQA：一组 KV", [0, 0, 0, 0])]):
        base = 7 + panel * 254
        d.rect(base, 8, 238, 153, "white", "#cbd3db")
        d.text(base + 119, 31, title, size=18)
        kv_centers = {group: base + 119 + (group - (max(groups) / 2)) * (54 if max(groups) == 3 else 112) for group in set(groups)}
        for group, center in kv_centers.items():
            width = 48 if len(kv_centers) == 4 else 88
            d.box(center - width / 2, 107, width, 40, f"KV{group + 1}", size=16)
        for head, group in enumerate(groups):
            center = base + 38 + head * 54
            d.line([(center, 87), (kv_centers[group], 107)], BLUE)
            d.circle(center, 70, 17, f"q{head + 1}", size=16)
    return d.save("f04-shared-kv-heads")


def latent_reordering():
    d = Diagram(306)
    rows = [
        (30, "键：先展开", ["潜在 c", "键上投影", "键 k", "与 q 点积", "分数 s"]),
        (86, "键：改写后", ["查询 q", "变换查询", "变换后 q", "与 c 点积", "同一 s"]),
        (154, "值：先展开", ["各位置 c", "值上投影", "各位置 v", "按 a 加权", "输出 o"]),
        (210, "值：改写后", ["各位置 c", "按 a 加权", "汇聚后的 c", "值上投影", "同一 o"]),
    ]
    d.rect(3, 2, 754, 116, "white", "#cbd3db")
    d.rect(3, 126, 754, 116, "white", "#cbd3db")
    for y, label, boxes in rows:
        d.text(73, y, label, size=17)
        for index, text in enumerate(boxes):
            x = 155 + index * 120
            d.box(x, y - 22, 105, 44, text, MINT if index == 4 else PALE, GREEN if index == 4 else BLUE, size=17)
            if index:
                d.arrow([(x - 15, y), (x, y)])
    d.text(380, 266, "改写后：变换查询每次只算一次；与旧 c 的点积逐位置计算", 16, ORANGE)
    d.text(380, 291, "值侧：逐位置加权累积 c；汇聚后的上投影每次只算一次", 16, ORANGE)
    return d.save("f04-latent-reordering")


def labels_and_predictions():
    d = Diagram(295)
    d.text(53, 34, "输入", size=18, color=BLUE)
    d.text(53, 154, "预测", size=18, color=BLUE)
    d.text(53, 270, "标签", size=18, color=ORANGE)
    positions = [205, 355, 505, 655]
    for index, (center, token, target_token) in enumerate(zip(positions, ["BOS", "我", "爱", "猫"], ["我", "爱", "猫", "EOS"]), 1):
        d.box(center - 46, 13, 92, 39, token)
        d.arrow([(center, 52), (center, 79)])
        d.text(center, 155, f"词表分布 p{index}", size=17)
        d.arrow([(center, 122), (center, 137)])
        d.box(center - 46, 198, 92, 35, f"损失 {index}", WARM, ORANGE, size=17)
        d.arrow([(center, 170), (center, 198)])
        d.box(center - 46, 251, 92, 37, target_token, WARM, ORANGE, size=18)
        d.arrow([(center, 251), (center, 233)], ORANGE)
    d.box(137, 79, 585, 43, "同一 Decoder：各位置遵守因果注意力", size=18)
    return d.save("f05-labels-and-predictions")


def training_loop():
    d = Diagram(260)
    upper = [(40, ["输入与参数", "X、θ(s-1)"]), (300, ["前向计算", "得到 logits"]), (560, ["交叉熵", "结合标签与 mask"])]
    lower = [(40, ["优化器更新", "得到 θ(s)"]), (300, ["参数梯度", "本批 g(s)"]), (560, ["反向传播", "按链式法则求导"])]
    for x, text in upper:
        d.box(x, 20, 170, 65, text, size=18)
    for x, text in lower:
        d.box(x, 175, 170, 65, text, WARM, ORANGE, size=18)
    d.arrow([(210, 52), (300, 52)])
    d.arrow([(470, 52), (560, 52)])
    d.arrow([(645, 85), (645, 175)], ORANGE)
    d.arrow([(560, 207), (470, 207)], ORANGE)
    d.arrow([(300, 207), (210, 207)], ORANGE)
    d.arrow([(40, 207), (15, 207), (15, 52), (40, 52)], GREEN)
    d.text(130, 133, "下一批", size=18, color=GREEN)
    d.text(415, 133, "反向完成以后，才修改参数", size=18, color=ORANGE)
    return d.save("f05-training-loop")


def gradient_accumulation():
    d = Diagram(250)
    d.text(380, 19, "两次计算都使用同一组参数 θ(s-1)", size=19, color=BLUE)
    for y, index, count in [(78, 1, 16), (181, 2, 11)]:
        d.box(15, y - 30, 175, 60, [f"微批 {index}：{count} 个目标", "前向，再反向"], size=17)
        d.box(255, y - 25, 160, 50, [f"局部平均梯度 g{index}", f"乘 {count}/27"], WARM, ORANGE, size=17)
        d.arrow([(190, y), (255, y)], ORANGE)
        d.arrow([(415, y), (445, y), (445, 129), (475, 129)], ORANGE)
    d.box(475, 100, 110, 58, ["加到一起", "整批梯度 g"], WARM, ORANGE, size=17)
    d.arrow([(585, 129), (630, 129)], ORANGE)
    d.box(630, 100, 115, 58, ["更新一次", "θ(s)"], MINT, GREEN, size=17)
    d.text(380, 236, "微批按顺序执行；激活可以释放，累计梯度继续保留", size=17, color=GRAY)
    return d.save("f06-gradient-accumulation")


def moe_routing():
    d = Diagram(265)
    d.box(15, 102, 100, 60, ["当前位置", "表示 x"], size=18)
    d.box(170, 102, 145, 60, ["路由器", "top-2 / 三选二"], size=17)
    d.arrow([(115, 132), (170, 132)])
    for y, index, weight in [(12, 1, "2/3"), (101, 2, "1/3"), (190, 3, None)]:
        d.box(405, y, 140, 60, [f"专家 F{index}", "不执行" if weight is None else f"输出乘 {weight}"], LIGHT if weight is None else PALE, GRAY if weight is None else BLUE, size=17)
        if weight is None:
            d.line([(357, 132), (357, y + 30), (405, y + 30)], GRAY, dash=True)
        else:
            d.arrow([(315, 132), (357, 132), (357, y + 30), (405, y + 30)])
            d.arrow([(545, y + 30), (590, y + 30), (590, 132), (635, 132)], GREEN)
    d.box(635, 102, 110, 60, ["加权相加", "输出 y"], MINT, GREEN, size=17)
    d.text(170, 244, "本例原概率：0.6、0.3、0.1", size=17, color=GRAY, anchor="start")
    return d.save("f07-moe-routing")


def expert_dispatch():
    d = Diagram(290)
    d.box(13, 90, 150, 95, ["原位置顺序", "x1 x2 x3", "x4 x5 x6"], size=18)
    d.box(220, 106, 115, 62, ["按专家分派", "保留原索引"], size=17)
    d.arrow([(163, 137), (220, 137)])
    for y, text, active in [(10, ["专家 1：五行", "x1 x2 x3 x4 x5"], True), (107, ["专家 2：一行", "x6"], True), (204, ["专家 3：零行", "本批不执行"], False)]:
        d.box(395, y, 180, 60, text, PALE if active else LIGHT, BLUE if active else GRAY, size=17)
        if active:
            d.arrow([(335, 137), (365, 137), (365, y + 30), (395, y + 30)])
            d.arrow([(575, y + 30), (604, y + 30), (604, 137), (630, 137)], GREEN)
    d.box(630, 90, 117, 95, ["按原索引返回", "乘门值", "恢复位置顺序"], MINT, GREEN, size=16)
    d.text(380, 282, "本例 top-1；top-2 时，一个输入会出现在两组中", size=17, color=GRAY)
    return d.save("f07-expert-dispatch")


def learning_rate():
    from reportlab.graphics.charts.lineplots import LinePlot
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.graphics import renderSVG
    from reportlab.lib.colors import HexColor

    record = json.loads((ROOT.parent / "experiments/pretraining_results.json").read_text(encoding="utf-8"))
    config = record["optimizer"]
    steps, warmup = config["steps"], config["warmup_steps"]
    peak, minimum = config["peak_rate"], config["minimum_rate"]

    def rate(step):
        if step <= warmup:
            return peak * step / warmup
        return minimum + (peak - minimum) / 2 * (1 + math.cos(math.pi * (step - warmup) / (steps - warmup)))

    drawing = Drawing(760, 260)
    for x, width, endpoint, title in [(62, 370, steps, "Full schedule: 1-400"), (540, 185, warmup, "Warmup: 1-10")]:
        plot = LinePlot()
        plot.x, plot.y, plot.width, plot.height = x, 52, width, 162
        plot.data = [[(step, rate(step)) for step in range(1, endpoint + 1)]]
        plot.lines[0].strokeColor = HexColor(BLUE)
        plot.lines[0].strokeWidth = 2.5
        plot.lines[0].fillColor = None
        plot.xValueAxis.valueMin, plot.xValueAxis.valueMax = 0, endpoint
        plot.xValueAxis.valueSteps = [0, 100, 200, 300, 400] if endpoint == steps else [0, 5, 10]
        plot.yValueAxis.valueMin, plot.yValueAxis.valueMax = 0, 0.011
        plot.yValueAxis.valueSteps = [0, 0.005, 0.01]
        for axis in [plot.xValueAxis, plot.yValueAxis]:
            axis.labels.fontName, axis.labels.fontSize = "Times-Roman", 14
            axis.strokeColor = HexColor(GRAY)
            axis.visibleGrid = True
            axis.gridStrokeColor = HexColor("#e0e5ea")
            axis.gridStrokeWidth = 0.5
        drawing.add(plot)
        drawing.add(String(x + width / 2, 238, title, fontName="Times-Roman", fontSize=18, textAnchor="middle"))
        drawing.add(String(x + width / 2, 15, "Update step", fontName="Times-Roman", fontSize=16, textAnchor="middle"))
    drawing.add(String(62, 220, "Learning rate", fontName="Times-Roman", fontSize=16))
    drawing.add(String(540, 220, "Learning rate", fontName="Times-Roman", fontSize=16))
    path = ROOT / "f06-learning-rate.svg"
    renderSVG.drawToFile(drawing, str(path))
    # ReportLab emits Python's "None" for an unfilled polyline; SVG needs "none".
    path.write_text(path.read_text(encoding="utf-8").replace("fill: None;", "fill: none;"), encoding="utf-8")
    return path


def main():
    builders = [token_path, recurrent_state, qkv_reading, causal_visibility,
                multiple_heads, swiglu, rotary_positions, decoder_block,
                cache_growth, shared_kv_heads, latent_reordering,
                labels_and_predictions, training_loop, gradient_accumulation,
                learning_rate, moe_routing, expert_dispatch]
    for builder in builders:
        print(builder().name)


if __name__ == "__main__":
    main()
