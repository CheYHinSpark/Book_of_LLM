"""Original timetable and gradient-path illustrations for the review revision."""
from build_foundations import Diagram, BLUE, GRAY, ORANGE, GREEN, WARM, MINT


def timetable():
    d=Diagram(280)
    d.text(380,19,'同一时刻表：完整行与裁错区域',21)
    labels=[['车次','目的地','发车'],['G101','苏州','18:10'],['G103','无锡','18:40'],['G105','苏州','19:20']]
    for row,values in enumerate(labels):
        for col,value in enumerate(values):
            d.rect(25+col*130,60+row*38,130,38,fill=MINT if row==3 else 'white',stroke=GRAY,radius=0)
            d.text(90+col*130,79+row*38,value,17)
    d.rect(24,173,392,41,fill='none',stroke=GREEN,dash=True,radius=0)
    d.text(220,244,'绿色框：末班车所需的整行证据',17,GREEN)
    d.box(470,69,265,58,['正确图像块组合','苏州 ↔ 19:20，保留同行关系'],fill=MINT,size=17)
    d.box(470,155,265,58,['裁错：只留最右侧时间列','19:20 无法对应到目的地'],fill=WARM,size=17)
    d.arrow([(416,194),(442,194),(442,98),(470,98)],GREEN)
    d.text(600,244,'框表示裁剪区域，非真实编码器测量',15,GRAY)
    return d.save('r-multimodal-timetable')


def gradients():
    d=Diagram(285)
    d.text(380,20,'幅度的作用，需要把反向路径一起画出来',21)
    for x,w,text in [(15,165,['残差 h','保留原始幅度']), (265,190,['RMSNorm(h)','前向尺度近似消除']),
                      (550,195,['Q、K、V 与注意力','多个后续查询读取'])]:
        d.box(x,65,w,62,text,size=18)
    d.arrow([(180,96),(265,96)],BLUE);d.arrow([(455,96),(550,96)],BLUE)
    d.arrow([(550,190),(455,190)],ORANGE);d.arrow([(265,190),(180,190)],ORANGE)
    d.box(265,163,190,56,['通过归一化 Jacobian','局部增益约 1/‖h‖'],fill=WARM,size=16)
    d.text(650,190,['V 路径回传','AᵀG 汇聚梯度'],17,ORANGE)
    d.text(94,190,['回到残差支路','另加恒等旁路梯度'],16,ORANGE)
    d.text(380,261,'V-scale 改 V 的前向值与反向规则；仅反向对照保留前向值',17,GRAY)
    return d.save('r-gradient-sinks')


if __name__=='__main__':
    for fn in (timetable,gradients):print(fn().name)
