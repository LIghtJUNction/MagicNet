# 2026-12-23：SSMCP 同作者项目推荐验收

源码 `a0d2bbfd5282e8024fec707eabf647ae8e3d211a`，tree `c69831703b602d15383dc1277318f1e861d0da90`。范围：安装欢迎页、WebUI 系统工具与手动新手引导、源码及配方仓库中英俄 README。现有 GitHub 链接不改；新增固定 SSMCP GitHub 链接，中文与英文快速上手链接均实际返回 HTTP 200。

- 源码 WebUI `npm run check`：421/421 单测、Vue 类型检查、Vite 生产构建通过。
- `webui/scripts/test-onboarding-design.mjs`：Chromium 320/390/768/1440 × 浅深主题、六种语言、三个外链实际点击；无 referer/opener、没有误提交，原保存流程通过。
- `webui/e2e/ssmcp-recommendation.spec.mjs`：六种视口全部通过，验证三语、系统工具与手动引导链接点击及订阅输入保留。
- git diff --check 通过。没有增加依赖、机器接口、自动访问或设备配置变更。

以上是宿主机真实浏览器及本地构建证据，不是 Android root 管理器实机 WebView 验收。现有稳定 Android 发行不变，未新建发行或安装。
