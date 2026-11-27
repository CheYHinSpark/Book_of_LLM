"""Rebuild original vector diagrams for the two frontier chapters."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, PALE, WARM, MINT


def loop_unrolling():
    d = Diagram(300)
    d.text(380, 25, '循环发生在深度方向；序列位置保持不变', 21)
    for i, label in enumerate(('输入表示 H⁽⁰⁾', '共享核心 Fθ', '共享核心 Fθ', '共享核心 Fθ', '输出头')):
        x = 12 + i*150
        d.box(x, 100, 130, 68, label, fill=PALE if i in (0,4) else WARM, size=17)
        if i:
            d.arrow([(x-20,134),(x,134)])
    d.line([(227,174),(227,222),(527,222),(527,174)], ORANGE, dash=True)
    d.line([(377,174),(377,222)], ORANGE, dash=True)
    d.text(377, 251, '三次调用同一组 θ；隐藏状态不同，参数存储一份', 18, ORANGE)
    d.text(380, 282, '展开深度增加 → 矩阵运算、激活与分轮缓存仍有成本', 17, GRAY)
    return d.save('r-loop-unrolling')


def loop_cache():
    d = Diagram(330)
    d.text(380, 25, '缓存由「序列位置 × 循环轮次」共同索引', 21)
    for r in range(3):
        y = 67 + r*70
        d.text(65, y+23, f'第 {r+1} 轮', 18)
        for t in range(4):
            d.box(126+t*133, y, 115, 46, f'K{r+1},{t+1}  V{r+1},{t+1}', size=17)
        d.box(658,y,84,46,'新位置',fill=WARM,size=17)
        d.arrow([(640,y+23),(658,y+23)])
    d.text(390, 298, '权重相同 ≠ 不同轮次的 K、V 相同', 19, ORANGE)
    return d.save('r-loop-cache')


def denoising():
    d = Diagram(330)
    d.text(380, 25, '掩码扩散：前向破坏与反向生成', 21)
    states = [('干净数据／生成结果','春','风','吹','来'),('增加掩码','春','M','吹','M'),
              ('全掩码','M','M','M','M')]
    for j, state in enumerate(states):
        x = 18+j*250
        d.text(x+112,67,state[0],19)
        for i, token in enumerate(state[1:]):
            d.box(x+i*55,90,48,48,token,fill=WARM if token=='M' else MINT,size=20)
        if j<2:
            d.arrow([(x+221,110),(x+247,110)], GRAY)
    d.arrow([(630,165),(630,202),(133,202),(133,165)], BLUE)
    d.text(380,233,'去噪时间从 1 降到 0，每轮填入部分空位',19,BLUE)
    d.text(380,271,'每轮内部允许双向读取当前可见内容',18,GRAY)
    d.text(380,306,'M 为特殊掩码 token；示例轨迹不代表真实模型输出',16,GRAY)
    return d.save('r-diffusion-process')


def block_visibility():
    d = Diagram(330)
    d.text(380,25,'块间因果、块内双向的可见性',21)
    size, x0, y0 = 29, 270, 64
    for i in range(6):
        for j in range(6):
            allowed = j//2 <= i//2
            d.rect(x0+j*size,y0+i*size,size-2,size-2,
                   MINT if allowed else '#f2f4f6', GREEN if allowed else '#dddddd', radius=0)
        d.text(x0-25,y0+i*size+13,str(i+1),15,GRAY)
    for j in range(6):
        d.text(x0+j*size+13, y0-14, str(j+1),15,GRAY)
    d.text(120,125,['行：查询位置','列：键位置'],17)
    d.text(570,125,['每两项为一块','绿色为允许读取'],17)
    d.text(380,275,'已完成的旧块不读取新块，可保留其多层 KV',18,BLUE)
    d.text(380,307,'正在去噪的当前块仍需随内容变化重新计算',17,ORANGE)
    return d.save('r-diffusion-block-mask')


if __name__ == '__main__':
    for build in (loop_unrolling, loop_cache, denoising, block_visibility):
        print(build().name)
