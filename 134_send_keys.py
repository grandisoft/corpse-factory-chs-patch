# -*- coding: utf-8 -*-
"""给游戏窗口发送 Enter/Space，尝试推进到有配音的对话"""
import sys, time, ctypes
sys.stdout.reconfigure(encoding='utf-8')
u = ctypes.windll.user32

titles = []
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def cb(hwnd, lparam):
    n = u.GetWindowTextLengthW(hwnd)
    if n > 0:
        buf = ctypes.create_unicode_buffer(n+1)
        u.GetWindowTextW(hwnd, buf, n+1)
        titles.append((hwnd, buf.value))
    return True
u.EnumWindows(EnumWindowsProc(cb), 0)
for h, t in titles:
    if 'CORPSE' in t.upper():
        print('window', hex(h), repr(t))
        u.SetForegroundWindow(h)
        break
else:
    print('未找到游戏窗口')
    print('所有窗口:', [t for _, t in titles[:30]])
    sys.exit(1)

VK_RETURN = 0x0D
VK_SPACE = 0x20
def press(vk):
    u.keybd_event(vk, 0, 0, 0)
    time.sleep(0.08)
    u.keybd_event(vk, 0, 2, 0)

for i in range(12):
    press(VK_RETURN)
    time.sleep(0.35)
    press(VK_SPACE)
    time.sleep(0.35)
print('按键发送完毕')
