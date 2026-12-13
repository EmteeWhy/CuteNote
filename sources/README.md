# 从源码构建 CuteNote

在仓库根目录执行下列命令。构建环境使用 Python 3.13，建议先启用独立的虚拟环境。

```sh
python -m pip install -r sources/requirements.txt
python sources/build.py
```

输出在 `fonts/`，包括常规体与粗体的 TTF、WOFF2，以及中文常规体的 TTF。构建会覆盖目录下的同名字体。

## 输入

首次运行将下载以下两个 OFL 字体到 `.build/`，逐一核对 SHA-256。离线构建时可以预先将原始文件按表中名称放入该目录。哈希和固定下载地址见 [build.py](build.py)。

| 本地文件 | 上游 |
| --- | --- |
| `.build/Shantell.ttf` | [Shantell Sans 1.011 · Google Fonts](https://github.com/google/fonts/tree/8b4437f3c0cb803ab2d1a36c7fcebadee3b1a5d4/ofl/shantellsans) 的正体可变字体 |
| `.build/Xiaolai.ttf` | [小赖字体 3.126](https://github.com/lxgw/kose-font/releases/tag/v3.126) 的 `Xiaolai-Regular.ttf` |

## 修改字形

- [build.py](build.py) 实例化 Shantell Sans，常规体和粗体的 `wght` 分别取 400 与 610，`INFM` 取 40，`BNCE` 取 6。`operators`、`greek` 和 `extras` 以及 `redesign` 包含符号路径。`mathTable` 设置 OpenType MATH 参数和大号变体。
- [optics.py](optics.py) 为部分字形生成两档小字号变体，写入 `ssty`、`ss01` 和 `ss02`。带字腔的字符采用较小的笔画补偿。
- 字体采用 1000 units per em。发布标签 `v0.1.0` 在 OpenType 的数值版本字段中对应 `0.100`。

检查修改时可用 [README 中的 MathML 示例](../README.md) 验证字体加载，再分别检查上下标、矩阵括号和多层分式。样张中的圆头横线还涉及外部排版工具，不能仅靠安装字体复现。
