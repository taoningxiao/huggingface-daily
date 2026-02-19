# HuggingFace Daily Papers

每日自动抓取 [HuggingFace Daily Papers](https://huggingface.co/papers) 热门论文，使用大语言模型生成中文摘要，并通过邮件发送给你。

- 按点赞数排序，每日推送 Top 10 论文
- LLM 自动将英文摘要翻译为简洁中文（≤200字）
- 每天 06:00 CST（22:00 UTC 前一日）定时触发
- 支持任意 OpenAI 兼容 API（OpenAI、DeepSeek、硅基流动等）

---

## 快速开始

### 第一步：Fork 本仓库

点击右上角 **Fork**，将本仓库复制到你的 GitHub 账号下。

### 第二步：配置 GitHub Secrets

进入你 Fork 后的仓库，点击 **Settings → Secrets and variables → Actions → New repository secret**，逐一添加下方所有 Secret。

### 第三步：手动触发测试

配置完成后，进入 **Actions → Test (Manual) → Run workflow**，手动触发一次，确认邮件正常收到后，每日定时任务会自动运行。

---

## GitHub Secrets 配置说明

| Secret 名称 | 是否必填 | 说明 | 示例值 |
|---|---|---|---|
| `LLM_API_KEY` | 必填 | 大语言模型的 API Key | `sk-xxx...` |
| `LLM_API_BASE` | 可选 | API Base URL，不填默认使用 OpenAI 官方 | `https://api.openai.com/v1` |
| `MODEL_NAME` | 可选 | 模型名称，不填默认使用 `gpt-4o-mini` | `gpt-4o-mini` / `deepseek-chat` |
| `SMTP_SERVER` | 必填 | 发件服务器地址 | `smtp.gmail.com` |
| `SMTP_PORT` | 必填 | 发件服务器端口 | `587`（TLS）或 `465`（SSL）|
| `SENDER` | 必填 | 发件人邮箱地址 | `your@gmail.com` |
| `SENDER_PASSWORD` | 必填 | 发件邮箱的密码或应用专用密码 | `xxxx xxxx xxxx xxxx` |
| `RECEIVER` | 必填 | 收件人邮箱地址 | `you@example.com` |

### LLM API 配置说明

本项目兼容所有 OpenAI 格式的 API：

- **OpenAI**：`LLM_API_BASE` 留空，`MODEL_NAME` 填 `gpt-4o-mini`
- **DeepSeek**：`LLM_API_BASE` 填 `https://api.deepseek.com/v1`，`MODEL_NAME` 填 `deepseek-chat`
- **硅基流动（SiliconFlow）**：`LLM_API_BASE` 填 `https://api.siliconflow.cn/v1`，`MODEL_NAME` 填对应模型名

### 邮箱配置说明

**Gmail**

1. 开启两步验证：[myaccount.google.com/security](https://myaccount.google.com/security)
2. 生成应用专用密码：[myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)，选择"邮件"
3. `SMTP_SERVER` = `smtp.gmail.com`，`SMTP_PORT` = `587`
4. `SENDER_PASSWORD` 填生成的 16 位应用专用密码（不是账号密码）

**QQ 邮箱**

1. 进入 QQ 邮箱 → 设置 → 账户 → 开启 SMTP 服务，获取授权码
2. `SMTP_SERVER` = `smtp.qq.com`，`SMTP_PORT` = `587`
3. `SENDER_PASSWORD` 填授权码

**163 邮箱**

1. 进入 163 邮箱 → 设置 → POP3/SMTP/IMAP → 开启 SMTP，获取授权码
2. `SMTP_SERVER` = `smtp.163.com`，`SMTP_PORT` = `465`
3. `SENDER_PASSWORD` 填授权码

---

## Workflow 说明

| Workflow | 触发方式 | 说明 |
|---|---|---|
| `main.yml` | 每日 22:00 UTC（= 次日 06:00 CST）自动运行 | 生产用，拉取当日 UTC 日期论文（即 CST 前一日） |
| `test.yml` | 手动触发（`workflow_dispatch`） | 测试用，立即拉取当前最新论文并发送邮件 |

> **注意**：若当日 HuggingFace 没有收录论文（如节假日），脚本会自动检测并退出，不发送邮件，Actions 日志中会显示 `No papers found for today`。

---

## 常见问题

**Q：收不到邮件怎么办？**

1. 检查 Actions 日志是否有报错
2. 检查垃圾邮件/垃圾箱
3. 确认 `SMTP_PORT` 与服务器匹配（587 对应 TLS，465 对应 SSL）
4. Gmail 用户确认使用的是应用专用密码，而非账号密码

**Q：Actions 日志显示 `No papers found`？**

HuggingFace 当日暂无论文（可能是节假日或数据延迟），正常现象，不会发送邮件。

**Q：如何修改每日推送数量？**

修改 `main.py` 中 `fetch_daily_papers(date_str, top_n=10)` 的 `top_n` 参数。

## ❤️ 致谢
- [zotero-arxiv-daily](https://github.com/TideDra/zotero-arxiv-daily)
- [Claude Code](https://claude.com/product/claude-code)