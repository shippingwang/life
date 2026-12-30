# shippingwang / life

摄影图库 + 日常文章 → 线上 `/life/`

## 目录

```
photos/web/     # 上站用的压缩图（webp/jpeg，单张建议 < 1.5MB）
photos/manifest.json
essays/         # 文章 markdown
static/
build.py
```

原图放 `photos/originals/`（已 gitignore），不要推进 Git。

## 本地

```bash
python3 build.py
npx --yes serve dist
```

## 发布

在 site 仓：

```bash
MSG="update life" ./scripts/publish.sh life
```
