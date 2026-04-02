# CLI Atlassian

`cli-atlassian` 是一个直接面向终端使用的 Jira / Confluence CLI。

它复用了上游 `mcp-atlassian` 的 Jira / Confluence 客户端能力，但默认工作方式不是 MCP，也不需要先启动 server。安装好、配好环境变量之后，直接执行 `atlassian-cli ...` 就可以访问 Jira 和 Confluence。

## 这个项目解决什么问题

- 不想启动 MCP server，只想像普通 CLI 一样直接执行命令
- 需要同时支持 Jira 和 Confluence
- 需要兼容 Cloud 和 Server / Data Center
- 需要保留上游已有的 PAT、SSL 校验开关、认证逻辑

## 功能概览

当前已经支持的直接 CLI 命令主要包括：

- Jira
  - `project list`
  - `issue get`
  - `issue search`
  - `issue create`
  - `issue update`
  - `issue transition`
  - `issue comment add`
- Confluence
  - `page get`
  - `page search`
  - `page create`
  - `page update`

## 安装

### 方式一：直接从 GitHub 安装

```bash
uv tool install git+https://github.com/jiongQAQ/cli-atlassian
```

安装后会得到两个命令：

- `atlassian-cli`
- `mcp-atlassian-server`

如果提示 `~/.local/bin` 不在 `PATH` 里，可以执行：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

建议把这句放进 `~/.zshrc` 或 `~/.bashrc`。

### 方式二：源码目录运行

```bash
git clone https://github.com/jiongQAQ/cli-atlassian.git
cd cli-atlassian
uv sync
uv run atlassian-cli --help
```

如果只是日常使用，更推荐第一种。

## 环境变量配置

这个 CLI 通过环境变量读取 Jira / Confluence 的地址和认证信息。

最推荐的方式是准备一个单独的环境文件，例如：

```bash
~/.atlassian-cli.env
```

仓库里已经提供了示例文件：

```bash
.atlassian-cli.env.example
```

你可以复制后再替换成自己的实际值。

### 1. Server / Data Center 配置方式

如果你使用的是企业内网部署的 Jira / Confluence，通常用 PAT：

```bash
export JIRA_URL="https://jira.example.com"
export JIRA_PERSONAL_TOKEN="your_jira_personal_access_token"
export JIRA_SSL_VERIFY="false"

export CONFLUENCE_URL="https://kb.example.com"
export CONFLUENCE_PERSONAL_TOKEN="your_confluence_personal_access_token"
export CONFLUENCE_SSL_VERIFY="false"
```

说明：

- `JIRA_URL`：Jira 根地址
- `JIRA_PERSONAL_TOKEN`：Jira 的个人访问令牌
- `JIRA_SSL_VERIFY`：是否校验证书；如果公司内网证书不规范，可以设为 `false`
- `CONFLUENCE_URL`：Confluence 根地址
- `CONFLUENCE_PERSONAL_TOKEN`：Confluence 的个人访问令牌
- `CONFLUENCE_SSL_VERIFY`：是否校验证书

### 2. Cloud 配置方式

如果你使用 Atlassian Cloud：

```bash
export JIRA_URL="https://your-domain.atlassian.net"
export JIRA_USERNAME="your.email@example.com"
export JIRA_API_TOKEN="your_jira_api_token"

export CONFLUENCE_URL="https://your-domain.atlassian.net/wiki"
export CONFLUENCE_USERNAME="your.email@example.com"
export CONFLUENCE_API_TOKEN="your_confluence_api_token"
```

### 3. 兼容旧 MCP 风格变量

如果你原来已经有一套 MCP 风格 shell 配置，这个 CLI 还额外兼容：

- `JIRA_TOKEN` -> 自动映射为 `JIRA_API_TOKEN`
- `CONFLUENCE_TOKEN` -> 自动映射为 `CONFLUENCE_API_TOKEN`

也就是说，旧环境不一定要大改。

## 推荐的使用方式

### 临时加载

```bash
source ~/.atlassian-cli.env
atlassian-cli --help
```

### 自动加载

如果希望每次打开终端都自动生效，可以在 `~/.zshrc` 里加：

```bash
if [ -f "$HOME/.atlassian-cli.env" ]; then
  source "$HOME/.atlassian-cli.env"
fi
```

注意：自动加载更方便，但也意味着每个新 shell 都会自动带上这些凭据。

## 命令示例

### Jira 示例

列出项目：

```bash
atlassian-cli jira project list --json
```

读取 Issue：

```bash
atlassian-cli jira issue get DEMO-123 --json
```

按 JQL 搜索：

```bash
atlassian-cli jira issue search --jql "project = DEMO ORDER BY updated DESC" --json
```

创建 Issue：

```bash
atlassian-cli jira issue create \
  --project-key DEMO \
  --summary "新增 CLI 工作流" \
  --issue-type Task \
  --description "通过命令行直接创建 Issue" \
  --json
```

更新 Issue：

```bash
atlassian-cli jira issue update DEMO-123 \
  --summary "更新后的标题" \
  --description "更新后的描述" \
  --json
```

状态流转：

```bash
atlassian-cli jira issue transition DEMO-123 Done --json
```

追加评论：

```bash
atlassian-cli jira issue comment add DEMO-123 \
  --body "这条评论来自 CLI" \
  --json
```

### Confluence 示例

读取页面：

```bash
atlassian-cli confluence page get 544870455 --json
```

按 CQL 搜索：

```bash
atlassian-cli confluence page search --query 'text ~ "runbook"' --json
```

创建页面：

```bash
atlassian-cli confluence page create \
  --space-key ENG \
  --title "CLI 使用说明" \
  --body-file ./body.md \
  --json
```

更新页面：

```bash
atlassian-cli confluence page update 12345 \
  --title "CLI 使用说明" \
  --body-file ./body.md \
  --json
```

## 输出格式

目前 CLI 主要支持：

- 默认输出：适合人读
- `--json`：适合脚本、自动化、二次处理

如果你要把输出交给别的工具或者 AI 继续处理，建议统一带 `--json`。

## 常见问题

### 1. 为什么提示 `Missing required CONFLUENCE_URL` 或 `JIRA_URL`

说明当前 shell 里没有加载环境变量。

先执行：

```bash
source ~/.atlassian-cli.env
```

再运行命令。

### 2. 为什么会看到 SSL warning

如果你把：

```bash
JIRA_SSL_VERIFY="false"
CONFLUENCE_SSL_VERIFY="false"
```

设成了 `false`，就会看到类似 `InsecureRequestWarning` 的提示。

这不是 CLI 崩了，而是告诉你当前没有校验证书。

### 3. 为什么不用 MCP server

这个项目的目标就是“直接 CLI”。

如果你只是想在终端里直接执行 Jira / Confluence 操作，就用：

```bash
atlassian-cli ...
```

只有在你确实想接入 MCP 客户端时，才需要：

```bash
mcp-atlassian-server --transport stdio
```

## 安全建议

- 不要把真实 token 提交到仓库
- 不要把包含真实密钥的 `.env` 文件提交到 Git
- 文档和示例里统一使用占位符地址和占位符令牌
- 如果是公开仓库，建议使用 GitHub noreply 邮箱提交

## 开发验证

如果你在本地改了 CLI，可以用下面几条命令验证：

```bash
uv run ruff check src/mcp_atlassian/cli tests/unit/test_cli_app.py
uv run pytest tests/unit/test_main_transport_selection.py tests/unit/test_cli_app.py -q
uv run atlassian-cli --help
```

## 上游关系

这个仓库基于开源项目 `mcp-atlassian` 改造而来，保留了其 Jira / Confluence 客户端能力，同时把主要使用方式调整为终端直接调用。

## License

MIT。不是 Atlassian 官方产品。
