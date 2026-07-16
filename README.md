# Anonymous Credential CCF Dashboard

一个静态前端页面，用于展示 CCF/导向目录中的信息安全与密码学会议、期刊在 2024-01-01 到 2026-07-16 期间发表的匿名凭证相关论文。

## 数据口径

- CCF/导向目录来源：`/home/wkk/CCF_rank/Rank.pdf`
- 论文索引来源：OpenAlex API 优先；如遇限流，自动切换 Crossref API
- 关键词：anonymous credential, anonymous credentials, attribute-based credential, privacy-preserving credential, selective disclosure credential, zero-knowledge credential, revocable anonymous credential, anonymous authentication
- Venue 白名单：从 PDF 中“信息安全”条目和 CCF B 类安全/密码会议条目整理。

## 使用

```bash
python3 scripts/build_data.py
python3 -m http.server 4173
```

打开 `http://localhost:4173`。

如需额外尝试 DBLP 补充标题数据，可运行：

```bash
INCLUDE_DBLP=1 python3 scripts/build_data.py
```

DBLP 在部分网络环境下可能限流或 SSL 失败，因此默认关闭。
