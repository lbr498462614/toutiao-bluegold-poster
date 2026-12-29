#!/usr/bin/env python3
"""知识卡片版面体检：左右边距对称 / 底部留白 / 内部空档。

用法：
  python check_layout.py <图片文件或目录> [--skip-first]

背景色从四角像素取中位数，所以纸白底和深蓝底都适用。
封面有整幅插画时加 --skip-first，只检查内容卡。
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image

REF_W = 1080
REF_H = 1440
MAX_SIDE_DIFF = 4
MAX_BOTTOM_GAP = 110
MAX_INNER_GAP = 120


def analyze(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im)
    h, w, _ = a.shape
    k = h / REF_H
    kw = w / REF_W

    corners = np.concatenate([
        a[:10, :10].reshape(-1, 3), a[:10, -10:].reshape(-1, 3),
        a[-10:, :10].reshape(-1, 3), a[-10:, -10:].reshape(-1, 3),
    ])
    bg = np.median(corners, axis=0).astype(int)
    diff = np.max(np.abs(a.astype(int) - bg), axis=2)
    mask = diff > 26

    rows = mask.sum(axis=1)
    row_min = max(4, int(w * 0.003))
    content_rows = rows > row_min
    ys = np.where(content_rows)[0]
    xs = np.where(mask.any(axis=0))[0]
    if len(ys) == 0 or len(xs) == 0:
        return {"file": os.path.basename(path), "size": f"{w}x{h}",
                "issues": ["整页找不到内容，可能渲染为空白"]}

    left = int(xs[0])
    right = int(w - 1 - xs[-1])
    bottom_gap = int(h - 1 - ys[-1])
    side_diff = abs(left - right)

    gaps = []
    cur = 0
    for y in range(int(ys[0]), int(ys[-1]) + 1):
        if content_rows[y]:
            if cur:
                gaps.append(cur)
                cur = 0
        else:
            cur += 1
    max_gap = max(gaps, default=0)

    issues = []
    if side_diff > MAX_SIDE_DIFF * kw:
        issues.append(f"左右边距差 {side_diff}px（阈值 {MAX_SIDE_DIFF*kw:.0f}）")
    if bottom_gap > MAX_BOTTOM_GAP * k:
        issues.append(f"底部留白 {bottom_gap}px（阈值 {MAX_BOTTOM_GAP*k:.0f}）")
    if max_gap > MAX_INNER_GAP * k:
        issues.append(f"内部空档 {max_gap}px（阈值 {MAX_INNER_GAP*k:.0f}）")

    return {"file": os.path.basename(path), "size": f"{w}x{h}",
            "left": left, "right": right, "bottom": bottom_gap,
            "max_gap": max_gap, "issues": issues}


def main():
    ap = argparse.ArgumentParser(description="知识卡片版面体检")
    ap.add_argument("target", help="图片文件或目录")
    ap.add_argument("--skip-first", action="store_true", help="跳过第一张（封面插画页）")
    args = ap.parse_args()

    if os.path.isdir(args.target):
        files = sorted(glob.glob(os.path.join(args.target, "*.png")))
    else:
        files = [args.target]
    if args.skip_first:
        files = files[1:]
    if not files:
        print("没有找到需要检查的图片")
        return 0

    failed = 0
    for f in files:
        r = analyze(f)
        ok = not r["issues"]
        print(("  OK  " if ok else " WARN ") + r["file"] + "  " + r["size"], end="")
        if ok:
            print(f"  边距 {r.get('left')}/{r.get('right')}  底部 {r.get('bottom')}  最大空档 {r.get('max_gap')}")
        else:
            failed += 1
            print("\n      - " + "\n      - ".join(r["issues"]))
    print(f"\n检查 {len(files)} 张，{failed} 张需要复看")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())