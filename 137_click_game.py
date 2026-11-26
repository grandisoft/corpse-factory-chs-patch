# -*- coding: utf-8 -*-
"""点击游戏窗口并按键，推进到实际对话以触发配音路径计算"""
import sys, time, ctypes
sys.stdout.reconfigure(encoding='utf-8')
u = ctypes.windll.user32

EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
found = []
def cb(hwnd, lp):
    n = u.GetWindowTextLengthW(hwnd)
    if n:
        b = ctypes.create_unicode_buffer(n+1)
        u.GetWindowTextW(hwnd, b, n+1)
        if 'CORPSE FACTORY' in b.value:
            found.append(hwnd)
    return True
u.EnumWindows(EnumWindowsProc(cb), 0)
if not found:
    print('未找到窗口'); sys.exit(1)
h = found[0]
print('hwnd',hex(h))
u.ShowWindow(h, 9)   # SW_RESTORE
u.SetForegroundWindow(h)
time.sleep(0.5)

class RECT(ctypes.Structure):
    _fields_ = [('left',ctypes.c_long),('top',ctypes.c_long),('right',ctypes.c_long),('bottom',ctypes.c_long)]
rc = RECT(); u.GetWindowRect(h, ctypes.byref(rc))
cx = (rc.left+rc.right)//2; cy = (rc.top+rc.bottom)//2
print('rect',rc.left,rc.top,rc.right,rc.bottom,'center',cx,cy)

def click():
    u.SetCursorPos(cx, cy)
    u.mouse_event(0x0002,0,0,0,0)  # LEFTDOWN
    time.sleep(0.05)
    u.mouse_event(0x0004,0,0,0,0)  # LEFTUP

def key(vk):
    u.keybd_event(vk,0,0,0); time.sleep(0.05); u.keybd_event(vk,0,2,0)

for i in range(15):
    click()
    time.sleep(0.25)
    key(0x0D)  # Enter
    time.sleep(0.25)
    key(0x20)  # Space
    time.sleep(0.35)
print('交互完成')
