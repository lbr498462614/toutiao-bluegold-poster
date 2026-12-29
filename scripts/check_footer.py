#!/usr/bin/env python3
"""深蓝金海报 · 底部体检：页脚还在不在、有没有被金句挤出去、有没有压到外框。

用法：
  python check_footer.py <图片文件或目录>

为什么单独查：.foot 用 margin-top:auto 贴在内容区底部。内容一多（尤其手动断行之后），
金句和页脚会被顶到画面外——截图里看不到页脚，人眼扫总览图很容易漏。
判定（css px，海报 1500×2000 的 2 倍导出 3000×4000）：
  正常   最后一行亮像素落在 y 1930–1962（页脚贴在底部、没压外框线 1967）
  失踪   最后一行 < 1930 → 页脚被顶出去了，zoom 调小 0.05~0.1 再导出
  压框   最后一行 > 1962 → 页脚压到金色外框，zoom 同样调小
底部留白是否过大由 check_layout.py 的「内部空档」负责，这里不看。
"""
import argparse
import glob
import os

import numpy as np
from PIL import Image

X0, X1 = 84, 1416          # css：内容区左右（避开外框）
Y_MAX = 1962                # css：外框内线在 ~1967，留 5px 余量
FOOT_TOP = 1930             # css：页脚最后一行至少要到这


def analyze(path):
    name = os.path.basename(path)
    a = np.asarray(Image.open(path).convert("L"))
    h, w = a.shape
    if (w, h) != (3000, 4000):
        print(f"  ! {name} 尺寸 {w}×{h}，期望 3000×4000（按 1500×2000 的 2 倍导出）")
        return
    k = w / 1500.0
    band = a[: int((Y_MAX + 2) * k), int(X0 * k): int(X1 * k)]
    rows = (band > 110).sum(axis=1)
    ys = np.where(rows > 30)[0]
    if len(ys) == 0:
        print(f"  ? {name} 整张找不到内容")
        return
    last = ys.max() / k
    if last < FOOT_TOP:
        print(f"  失踪   {name}  最后内容 y={last:.0f}（<{FOOT_TOP}）→ 页脚被顶出，zoom 调小")
    elif last > Y_MAX:
        print(f"  压框   {name}  最后内容 y={last:.0f}（>{Y_MAX}）→ 压到外框，zoom 调小")
    else:
        print(f"  正常   {name}  最后内容 y={last:.0f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    args = ap.parse_args()
    files = [args.target] if os.path.isfile(args.target) else sorted(
        f for f in glob.glob(os.path.join(args.target, "*.png"))
        if not os.path.basename(f).startswith("_"))
    if not files:
        print("没找到 PNG")
        raise SystemExit(1)
    for f in files:
        analyze(f)
    print("提示：底部留白过大（版面偏空）改看 check_layout.py 的「内部空档」；调整 zoom 后重新导出再查。")


if __name__ == "__main__":
    main()
