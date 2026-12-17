# AI聚合比价空间（静态站）

聚合各卡网与代充站的 AI 订阅 / 账号公开报价，一页比价。只做信息聚合，
「去购买」跳转商家原站，货源不在本站，价格、库存以下单页为准。

- 分类：GPT Plus / Claude Pro / Claude Max 20x / Gemini Pro / Grok / Cursor /
  Codex / 接码 / 虚拟卡 / 中转站
- 功能：统计面板、搜索、分类筛选、价格升/降序、商品卡片（来源/店铺/标题/
  价格/库存/去购买）
- 数据：`data.json`，由 `update_data.py` 从公开聚合源 aiapiprice.com 拉取生成

## 文件

| 文件 | 说明 |
|---|---|
| `index.html` | 单文件前端（无框架、无构建） |
| `data.json` | 报价数据，前端运行时加载 |
| `update_data.py` | 拉取最新报价并重写 `data.json` |
| `.github/workflows/update.yml` | 每天自动更新数据并提交 |

## 部署到 GitHub Pages

1. 在 GitHub 新建一个仓库（Public），把本目录所有文件传上去
   （网页端 Add file → Upload files，或 `git push`）。
2. 仓库 Settings → Pages → Source 选 `Deploy from a branch`，
   Branch 选 `main` / `(root)`，保存。
3. 等 1~2 分钟，访问 `https://<你的用户名>.github.io/<仓库名>/`。
4. 把这个链接挂到 X（Twitter）个人主页的网站栏即可。

## 数据更新

- 自动：仓库自带 GitHub Actions，每天北京时间约 08:17 运行 `update_data.py`
  并自动提交新的 `data.json`，Pages 随之刷新。需在仓库
  Settings → Actions → General → Workflow permissions 选
  `Read and write permissions`。
- 手动：本地运行 `python3 update_data.py` 后提交 `data.json`；
  或在仓库 Actions 页手动 Run workflow。

## 本地预览

直接双击 `index.html` 时浏览器会拦截 `data.json`，请起本地服务器：

```bash
cd ai-price-site
python3 -m http.server 8000
# 打开 http://localhost:8000
```

## 免责声明

本站只聚合公开报价信息，不卖货、不收款、不参与交易、不为任何渠道背书。
付款、交付与售后均在商家原站进行；价格与库存随时变化，以下单页为准。
