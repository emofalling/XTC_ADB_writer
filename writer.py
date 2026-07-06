import subprocess
import sys, os
# from svgpathtools import parse_path, QuadraticBezier, CubicBezier, Line, Arc

import time

EXT_ARGS = sys.argv[1:]

UPSCALE_ARGS = "input swipe 120 200 120 0 50"

TOUCH_DEVICE = "/dev/input/event0"

write_pos = (33, 147)
# pad:100x100, P(240, 100)
pad_size = (100, 100)
pad_offset = ((240-100)//2, 86)

delete_pos = (209, 24)

# 检查当前目录下是否有hanzi.json
if not os.path.isfile('hanzi.json'):
    print("Error: hanzi.json not found in current directory.")
    sys.exit(1)

def connect_adb():
    return subprocess.Popen(
    ['adb'] + EXT_ARGS + ['shell'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,          # 使用文本模式（Python 3.7+），省去编码转换
    bufsize=1,          # 行缓冲，及时读取输出
)

shell = connect_adb()

swipe_command_buffer: list[str] = []


def send_command(command: str, wait: bool = True):
    print('executing command:', command)
    shell.stdin.write(f"{command}\n")
    shell.stdin.flush()
    # 读取直到遇到$
    while wait:
        char = shell.stdout.read(1)
        if not char:
            break
        # 如果读取到的最后一个字符是 $ 或 #，说明回到了 shell 提示符
        if char in ('$', '#'):
            break


def exec_command(wait: bool = True):
    """执行命令"""
    send_command(";".join(swipe_command_buffer), wait)
    swipe_command_buffer.clear()

def add_command(command: str):
    """添加命令"""
    swipe_command_buffer.append(command)
    # 如果命令的数量多，立即执行
    # if len(swipe_command_buffer) >= 50:
    #     exec_command(False)
    #     swipe_command_buffer.clear()

def add_event(type, code, value):
    """添加一个事件到缓冲区"""
    command = f"sendevent {TOUCH_DEVICE} {type} {code} {value}"
    add_command(command)


# def click(x:int, y:int):
#     """点击"""
#     add_command(f"input tap {x} {y}")# 
# 

# def swipe(x1:int, y1:int, x2:int, y2:int, duration:int):
#     """滑动"""
#     add_command(f"input swipe {x1} {y1} {x2} {y2} {duration}")

def touch_down(x: int, y: int):
    add_command(f"sendevent {TOUCH_DEVICE} 3 57 0")
    add_command(f"sendevent {TOUCH_DEVICE} 3 53 {x}")
    add_command(f"sendevent {TOUCH_DEVICE} 3 54 {y}")
    add_command(f"sendevent {TOUCH_DEVICE} 3 58 1")   # PRESSURE
    # add_command(f"sendevent {TOUCH_DEVICE} 3 48 67")   # TOUCH_MAJOR
    # add_command(f"sendevent {TOUCH_DEVICE} 3 49 67")   # TOUCH_MINOR
    add_command(f"sendevent {TOUCH_DEVICE} 1 330 1")   # BTN_TOUCH DOWN
    add_command(f"sendevent {TOUCH_DEVICE} 0 0 0")     # SYN_REPORT

def touch_up():
    """释放"""
    # add_command(f"sendevent {TOUCH_DEVICE} 3 53 {x}")
    # add_command(f"sendevent {TOUCH_DEVICE} 3 54 {y}")
    add_command(f"sendevent {TOUCH_DEVICE} 1 330 0")   # BTN_TOUCH UP
    add_command(f"sendevent {TOUCH_DEVICE} 0 0 0")     # SYN_REPORT

def move_to(x: int, y: int):
    """移动"""
    add_command(f"sendevent {TOUCH_DEVICE} 3 53 {x}")
    add_command(f"sendevent {TOUCH_DEVICE} 3 54 {y}")
    add_command(f"sendevent {TOUCH_DEVICE} 0 0 0")

def click(x: int, y: int):
    """批处理点击"""
    touch_down(x, y)
    # add_command(f"usleep 50000")                       # 50ms 延迟（微秒）
    touch_up()

def swipe(x1: int, y1: int, x2: int, y2: int):
    """批处理滑动"""
    # 按下
    touch_down(x1, y1)

    # 直接移动到终点（只有一步）
    move_to(x2, y2)

    # 抬起
    touch_up()
    
def swipe_up():
    """向上滑动"""
    swipe(120, 200, 120, 0)
    exec_command(False)

def delete():
    """点击删除"""
    click(*delete_pos)
    exec_command(False)

def pad_write_line(x1:int, y1:int, x2:int, y2:int):
    """在pad上写一条线。源坐标：1024x1024"""
    # 将源坐标转换为pad坐标
    x1_pad = int((x1 / 1024) * pad_size[0]) + pad_offset[0]
    y1_pad = int((y1 / 1024) * pad_size[1]) + pad_offset[1]
    x2_pad = int((x2 / 1024) * pad_size[0]) + pad_offset[0]
    y2_pad = int((y2 / 1024) * pad_size[1]) + pad_offset[1]
    
    # 在pad上滑动
    swipe(x1_pad, y1_pad, x2_pad, y2_pad)

def test_A():
    """试着写一个A：(500, 100)-(129, 924) (500, 100)-(900, 924) (300, 512)-(700, 512)"""
    pad_write_line(500, 100, 129, 924)
    pad_write_line(500, 100, 900, 924)
    pad_write_line(300, 512, 700, 512)
    exec_command(False)

import json
with open("hanzi.json", "r", encoding="utf-8") as f:
    hanzi_graphs = json.load(f)

# pad上按下
def pad_down(x:float, y:float):
    """在pad上按下"""
    x_pad = int(((x) / 1024) * pad_size[0]) + pad_offset[0]
    y_pad = int(((1024-y) / 1024) * pad_size[1]) + pad_offset[1]
    touch_down(x_pad, y_pad)

# pad上的移动
def pad_move_to(x:float, y:float):
    """在pad上移动"""
    x_pad = int(((x) / 1024) * pad_size[0]) + pad_offset[0]
    y_pad = int(((1024-y) / 1024) * pad_size[1]) + pad_offset[1]
    move_to(x_pad, y_pad)

# 绘制SVG路径
"""
def draw_svg_path(path: str):
    path = parse_path(path)
    step = 1
    pad_is_down:bool = False
    for segment in path:
        if isinstance(segment, Line):
            start = segment.start
            end = segment.end
            if not pad_is_down:
                pad_is_down = True
                pad_down(start.real, start.imag)
            pad_move_to(end.real, end.imag)
        elif isinstance(segment, (QuadraticBezier, CubicBezier, Arc)):
            # 曲线段：分段采样后绘制
            start = segment.start
            
            # 如果是第一次落笔，先落笔到起点
            if not pad_is_down:
                pad_is_down = True
                pad_down(start.real, start.imag)
            
            # 从 t=0 到 t=1 均匀采样 step 个点
            # 注意：t=0 是起点（已在 pad_down 中处理），从 t=1/step 开始
            for i in range(1, step + 1):
                t = i / step
                pt = segment.point(t)
                pad_move_to(pt.real, pt.imag)

    touch_up()
"""
            
# 绘制medians
def draw_medians(medians: list[list[list[float]]]):
    """绘制medians"""
    jump = 2 # 每隔多少步采一个点
    for stroke in medians:
        pad_down(stroke[0][0], stroke[0][1])
        for point in stroke[1::jump]:
            pad_move_to(point[0], point[1])
        touch_up()
        exec_command(True)

# 使用更粗糙的方式绘制medians
def draw_medians_fast(medians: list[list[list[float]]]):
    """使用更粗糙的方式绘制medians"""
    for stroke in medians:
        pad_down(stroke[0][0], stroke[0][1])
        pad_move_to(stroke[-1][0], stroke[-1][1])
        touch_up()
    exec_command(True)


# 写一个汉字
def write_hanzi(char: str):
    """写一个汉字"""
    try:
        styles: list[str] = hanzi_graphs[char]['strokes']
        medians: list[list[list[float]]] = hanzi_graphs[char]['medians']
    except Exception as e:
        print(e)
        return
    print(medians)
    # for style in styles:
    #     draw_svg_path(style)
    #     exec_command(True)
    draw_medians(medians)
    


# swipe_up(False)
# click(*write_pos, False)
# test_A()
# delete()
while True:
    s = input("> ")
    if not s: break
    write_hanzi(s[0])
    for c in s[1:]:
        time.sleep(1.5)
        write_hanzi(c)
