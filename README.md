<p align="center">
  <img src="specimens/cover.png" width="100%" alt="CuteNote · 写给数学的手写体，一只趴在课本上的小猫">
</p>

<h1 align="center">CuteNote</h1>
<p align="center">一套为数学笔记、课件和科普视频设计的开源手写字体。<br>
A handwritten math font for notes, slides and videos.</p>

<p align="center">
  <a href="https://github.com/Frank-Humingtao/CuteNote/releases/download/v0.1.0/CuteNote-Fonts-v0.1.0.zip"><b>下载字体</b></a> ·
  <a href="#公式样张">公式样张</a> ·
  <a href="#搭配示例">搭配示例</a> ·
  <a href="https://github.com/Frank-Humingtao/CuteNote/releases/latest">Releases</a> ·
  <a href="OFL.txt">OFL 1.1</a>
</p>

写一行公式时，数字、根号和积分号应该像是同一支笔写出来的。CuteNote 给长积分号和矩阵括号画了多种尺寸，也给分式里的小字做了两档笔画补偿。放大看有手写的弧度，缩到视频字幕大小，分子和分母也能分清。

## 公式样张

![矩阵乘法、向量范数、导数定义、闭合曲线积分、嵌套根式、复合分式、逐项积分和正态分布](specimens/math.png)

上图用 CuteNote 配合离线公式导出工具排版。字体提供字形和 OpenType MATH 数据，工具处理根号与分数线的圆头、嵌套根式的留白和小字字重。其他软件的排版细节可能不同。

## 安装与使用

[下载字体包](https://github.com/Frank-Humingtao/CuteNote/releases/download/v0.1.0/CuteNote-Fonts-v0.1.0.zip)，解压后双击需要的 TTF 文件，选择安装。重新打开剪辑或排版软件，在字体菜单里搜索 `CuteNote`。

| 文件 | 字体菜单 | 适合 |
| --- | --- | --- |
| [CuteNote-Regular.ttf](fonts/CuteNote-Regular.ttf) | CuteNote · Regular | 拉丁字母、数字、希腊字母与数学符号 |
| [CuteNote-Bold.ttf](fonts/CuteNote-Bold.ttf) | CuteNote · Bold | 重点公式、标题与视频大字 |
| [CuteNoteSC-Regular.ttf](fonts/CuteNoteSC-Regular.ttf) | CuteNote SC · Regular | 中文和数学符号混排，含小赖字体的中文字形 |

![CuteNote 常规体、粗体与 CuteNote SC 中文混排](specimens/type.png)

**写一行字幕**　选用 CuteNote SC，直接输入 `勾股定理　a² + b² = c²`。用独立的中文字体搭配时，可以将数学部分单独设为 CuteNote。

**排一个复杂公式**　普通文本框不会解析 LaTeX。可以从 [Releases 下载离线公式导出工具](https://github.com/Frank-Humingtao/CuteNote/releases/download/v0.1.0/CuteNote-Exporter-v0.1.0.zip)，解压后用新版 Edge 或 Chrome 打开 `CuteNote-Export.html`。从 84 个例子中任选一个，或粘贴下面的公式，调整字重、字号和颜色后下载透明 PNG。

```tex
\int_0^1 \sum_{k=0}^{n-1} x^k\,\mathrm{d}x = \sum_{k=1}^{n}\frac{1}{k}
```

工具已内嵌常规体与粗体，无需联网。预览背景不会写入图片。工具仅随 Release 分发，支持的命令取决于 KaTeX 和浏览器的 MathML 实现。

<details>
<summary><b>在网页中使用 WOFF2 和 MathML</b></summary>

将 [fonts](fonts) 下的两个 WOFF2 文件放到网站的 `/fonts/` 目录，随字体保留 [OFL.txt](OFL.txt)。下面的例子直接使用浏览器原生 MathML。

```html
<style>
  @font-face {
    font-family: CuteNote;
    src: url("/fonts/CuteNote-Regular.woff2") format("woff2");
    font-weight: 400;
    font-display: swap;
  }
  @font-face {
    font-family: CuteNote;
    src: url("/fonts/CuteNote-Bold.woff2") format("woff2");
    font-weight: 700;
    font-display: swap;
  }
  math.handwritten {
    font-family: CuteNote, math;
    font-size: 2rem;
  }
</style>

<math class="handwritten" display="block">
  <mi>c</mi><mo>=</mo>
  <msqrt>
    <msup><mi>a</mi><mn>2</mn></msup>
    <mo>+</mo>
    <msup><mi>b</mi><mn>2</mn></msup>
  </msqrt>
</math>
```

网页字体包只含数学与西文部分。原生 MathML 的根号、分数线和伸缩符号由浏览器排版。直接替换 KaTeX 默认 HTML 输出的 CSS 字体，可能造成符号错位。

</details>

## 搭配示例

### 方格纸笔记 · CuteNote × 小赖字体

中文用小赖字体，数字和算式用 CuteNote。只给斜边和验算结果加颜色，留出铅笔批注的位置。

![勾股定理方格纸笔记，标有三条边长的直角三角形和平方和验算](specimens/note.png)

### 视频讲解 · CuteNote × 微软雅黑

标题用黑体，公式留在左下角。右侧单位圆用两种颜色标出实部与虚部，方便讲解时分别点亮。

![欧拉公式的深色科普视频画面，单位圆上标出了正弦和余弦](specimens/euler.png)

### 课堂板书 · CuteNote SC × CuteNote

同一套手写字形放在深绿色黑板上。用浅绿画矩形，用亮黄描曲线，再把面积写成定积分。

![用右端点矩形和定积分讲解抛物线下的面积](specimens/area.png)

## 构建与反馈

字体轮廓、伸缩符号、数学排版参数和小字号处理都在 [sources](sources) 中。参见[构建说明](sources/README.md)。

这是首个公开版本，仍有符号和排版环境尚未覆盖。如果遇到缺字、重叠或笔画粗细不协调，欢迎[提交 Issue](https://github.com/Frank-Humingtao/CuteNote/issues/new)，附上原始字符或 LaTeX、截图、软件名称和系统版本。

## 来源与许可

CuteNote 的西文字形基于 [Shantell Sans](https://github.com/arrowtype/shantell-sans)，中文与部分符号来自 [小赖字体 Xiaolai](https://github.com/lxgw/kose-font)，后者源自濑户字体 SetoFont。感谢这些项目的作者。构建使用 [FontTools](https://github.com/fonttools/fonttools) 和 [Skia PathOps](https://github.com/fonttools/skia-pathops)，配套工具使用 [KaTeX](https://github.com/KaTeX/KaTeX) 解析公式。

字体及其构建源文件按 [SIL Open Font License 1.1](OFL.txt) 发布。可以用于商业视频、课件和出版物。再分发字体时请保留版权声明和许可证，字体文件不能单独售卖。
