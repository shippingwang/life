# shippingwang / life

摄影图库 + 日常文章 → 线上 `/life/`

## 改什么

| 你要改的 | 改这个文件 |
|----------|------------|
| 主页标题 / 副标题 / Essays 导语 | `page.md` |
| 文章 | `essays/*.md` |
| 照片 | `photos/web/` + `photos/manifest.json` |
| 样式 | `static/css/life.css` |

不要改 `dist/`。那是生成结果，publish 时会被覆盖。

## 目录

```
page.md              # 主页文案
photos/web/          # 上站压缩图（单张建议 < 1.5MB）
photos/manifest.json
essays/              # 文章 markdown
static/
build.py             # 只负责组装，一般不用动
```

原图放 `photos/originals/`（已 gitignore）。

## 本地预览

```bash
python3 build.py
npx --yes serve dist
```

## 发布

```bash
MSG="update life" ./scripts/publish.sh life
```
