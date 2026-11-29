# 发布一篇 Blog

已收录「VLM 考古笔记：三篇早期思考」，对应三篇知乎原文。主页只显示最新两篇，`/blog/` 显示全部文章；均按发布日期从新到旧排列。每张卡片包含封面（可选）、日期、标题和摘要（可选），点击后进入独立文章页。空列表不会显示虚构文章或日期。

## 1. 创建文章页

复制 `_templates/blog-post.html` 到 `blog/your-post-slug/index.html`。`your-post-slug` 用小写英文字母、数字和连字符，例如 `notes-on-agent-memory`。替换模板中的所有占位符：

| 占位符 | 内容 |
| --- | --- |
| `{{language}}` | 中文文章填 `zh-CN`，英文填 `en` |
| `{{title}}` | 文章标题（两处） |
| `{{description}}` | 一句话摘要 |
| `{{slug}}` | 与文章目录一致的 slug |
| `{{date}}` | 实际发布日期，使用 `YYYY-MM-DD`（只知道月份时可用 `YYYY-MM`） |
| `{{display_date}}` | 页面显示的日期，例如 `2026年11月29日` |
| `{{content}}` | 文章正文 HTML |

正文可以使用 `<p>`、`<h2>`、`<h3>`、`<ul>`、`<ol>`、`<blockquote>`、`<figure>` 和 `<pre><code>`。普通文本中的 `&`、`<`、`>` 分别写为 `&amp;`、`&lt;`、`&gt;`。属性值中的双引号写成 `&quot;`。独立文章页无需 JavaScript 也能阅读。

## 2. 放封面并添加列表记录

将封面放入 `images/blog/`，建议 16:9、宽度约 960 px。编辑 `data/blog-posts.json`，在数组中添加记录。以下只是格式示例，请填写实际标题和发布日期后再发布：

```json
[
  {
    "title": "文章标题",
    "date": "2026-11-29",
    "url": "/blog/your-post-slug/",
    "image": "/images/blog/your-cover.jpg",
    "imageAlt": "封面图片的简短说明",
    "excerpt": "一两句话概括这篇文章。"
  }
]
```

`title`、`date`、`url` 必填；中文条目增加 `"lang": "zh-CN"`，卡片日期会用中文显示。`image`、`imageAlt`、`excerpt` 可省略。`url` 必须对应第 1 步已创建的文章目录，结尾保留 `/`。图片使用本站 `/images/` 下的路径。JSON 中不允许注释，条目之间用逗号分隔，末尾没有多余逗号。列表里的文字自动作为纯文本显示，无需手动写 HTML 转义。

## 3. 预览并发布

在仓库目录执行 `python3 -m http.server 8123`，打开 `http://127.0.0.1:8123/`。检查主页卡片、`/blog/` 列表、卡片跳转和文章日期，并切换手机宽度与深色模式。确认后提交文章、封面和 JSON 到 `main`，GitHub Pages 会自动更新。

没有文章时保持 `data/blog-posts.json` 为 `[]`。草稿暂不加入 JSON 即不会出现在列表中；但凡推送到此公开仓库的文件都可被访问，因此私人草稿应放在仓库之外。

## 当前封面来源

VLM 合集的书架照片来自 [Unsplash](https://images.unsplash.com/photo-1507842217343-583bb7270b66)，按 [Unsplash License](https://unsplash.com/license) 使用。本站保存了一份裁剪和压缩后的副本，路径为 `images/blog/vlm-archaeology-library.jpg`。

## 双语 Benchmark 文章

文章路径：`/blog/building-trusted-ai-benchmarks/`。素材正文原样保存在该目录的 `content/zh.md` 和 `content/en.md`；12 张原始 SVG 保存在 `images/blog/building-trusted-ai-benchmarks/`。

编辑 Markdown 后，用 Python 3.9 或更新版本重新生成静态 HTML 和列表条目：

```bash
python3 -m venv /tmp/homepage-blog-build
/tmp/homepage-blog-build/bin/pip install -r scripts/requirements-blog.txt
/tmp/homepage-blog-build/bin/python scripts/build_benchmark_blog.py
/tmp/homepage-blog-build/bin/python scripts/build_benchmark_blog.py --check
```

此站点直接发布静态 HTML，没有 npm 构建或 TypeScript 检查。生成器检查双语 front matter、六组图片引用、表格和列表，`--check` 验证生成文件与源文件一致。生成后的文件随代码提交，GitHub Pages 无需安装 Python 依赖。

语言切换优先采用 `?lang=zh` / `?lang=en`，无参数时读取 `localStorage` 的 `blog-language`，首次默认中文；非法参数回落中文。切换同步页面标题、摘要、正文、图表、语言标签和网址，不刷新页面。中英文内容均预先生成；禁用 JavaScript 时仍可阅读中文。

图表保持完整宽高比，深色模式使用白色卡片背景；点击图表或「查看原图」可打开 SVG。对比表可在手机上独立横向滚动。首页缩略图使用 `imageFit: "contain"` 保证图表不裁切。
