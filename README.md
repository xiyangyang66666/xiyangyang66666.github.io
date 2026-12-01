# Fengxu Yang · Academic Homepage

同济大学杨风序的英文个人学术主页。浏览器直接读取静态 HTML、CSS 和 JavaScript。照片、论文缩略图和图标都保存在项目内。

## 本地预览

双击 `index.html` 即可审阅。需要通过本机网址访问时，在项目目录运行以下命令，然后打开 [本地主页](http://127.0.0.1:8874/)。

```powershell
python -m http.server 8874 --bind 127.0.0.1
```

浏览器默认显示浅色，导航右侧按钮可切换主题。在同一浏览器和网址下，刷新后会沿用已选主题。点击舞台照可以查看完整原图，按 Esc 或点击关闭按钮可返回主页。

## 更新内容

编辑 `content.json` 后，在项目目录执行 `python tools/build.py`，刷新页面即可看到更新。脚本仅使用 Python 3 标准库，会重新生成 `index.html`。发布时将配置和重新生成的页面一起提交。

| 要修改的内容 | 配置字段 | 编辑方法 |
| --- | --- | --- |
| 身份、学校、邮箱、照片 | `profile` | 修改对应值。侧栏、联系方式和简介中的引用会同步更新。 |
| 简介与搜索摘要 | `about`、`description` | 每个简介数组元素对应一段。可用 `{advisor}` 等字段引用个人资料，用 `**文字**` 加粗。 |
| 新论文 | `preprints` | 复制现有条目，更新题名、作者顺序、日期、投稿状态和资源链接。没有缩略图时删去 `thumbnail`。与 `profile.name` 相同的作者名会自动加粗。 |
| 新动态 | `news` | 增加一个含 `date` 和 `text` 的对象。日期使用 `YYYY-MM` 或 `YYYY-MM-DD`，链接使用 `[文字](https://…)`。动态和预印本按日期倒序显示。 |
| 在研项目、荣誉、兴趣 | `projects`、`awards`、`interests` | 按现有条目增删。奖项按年份倒序显示，设置 `"visible": false` 可在页面上隐藏该条。 |

论文缩略图取自 [JABER 公开预印本](https://arxiv.org/pdf/2611.02892) 的第一页。主页使用 `assets/portrait.webp` 显示裁剪版，点击后加载 `assets/portrait-original.jpg`。审阅截图保存在 `review/`。

## 确认后部署到 GitHub Pages

1. 在 GitHub 账号 `xiyangyang66666` 下使用公开仓库 `xiyangyang66666.github.io`。
2. 在本地运行 `python tools/build.py`。将 `index.html`、`assets/`、`.nojekyll` 放在仓库根目录；一并提交 `content.json`、`tools/build.py` 和本说明，方便后续维护。
3. 在仓库的 **Settings → Pages → Build and deployment** 选择 **Deploy from a branch**，指定 `main` 和 `/(root)`，保存。
4. 待 Pages 部署成功，在 [正式域名](https://xiyangyang66666.github.io/) 检查网页。后续提交新的静态文件后，GitHub Pages 会自动更新。

设置步骤可参阅 [GitHub 官方 Pages 文档](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。
