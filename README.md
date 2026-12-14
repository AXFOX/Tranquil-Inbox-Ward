# 维护说明（2026-12 更新）

本项目已恢复维护，之前的「永久停止更新」声明作废：它仍是我 NAS 上实际运行的垃圾邮件分类服务，后续修复与适配会继续在 `main` 分支发布。

- 当前运行形态：Python + FastAPI；HTTP 接口不变（`POST /v1/models/emotion_model:predict` → `{"predictions":[[normal, ad, scam]]}`）。
- 推理后端：本地 Ollama / RWKV 已移除，改为 DeepSeek API（关闭思考，取首 token 的 `logprobs` 做 softmax）；`DEEPSEEK_API_KEY` 通过项目根目录 `.env`（已 gitignore）或环境变量提供。
- 仓库收敛（2026-12）：Dart 重构与独立仓库（https://github.com/AXFOX/tranquil_inbox_ward）因功能重复已放弃，不再维护；本项目只保留本仓库 `main`（Python + FastAPI）这一条线，后续修复与适配都在这里发布。
- 背景：Pmail 的 SPF 验证已经大幅减少了伪造邮件来源，本项目主要处理常规广告 / 诈骗邮件的分类。

# Tranquil-Inbox-Ward

静域信驿（Tranquil Inbox Ward），专为 pmail 设计的AI垃圾邮件分类服务。
过滤效果图：
<img width="1917" height="875" alt="image" src="https://github.com/user-attachments/assets/ffed6475-cc85-426c-9eb4-8f5fa52c9310" />

## 仓库
https://github.com/AXFOX/Tranquil-Inbox-Ward

本仓库是唯一维护的仓库（`main` 分支）。原 Dart 重写仓库 [AXFOX/tranquil_inbox_ward](https://github.com/AXFOX/tranquil_inbox_ward) 已放弃，不再接收更新；`dev` 分支也已停止开发，仅保留旧 Python 代码快照（`.old/`）。

## 说明（部署与依赖须知）
- 本项目通过 **DeepSeek API**（OpenAI 兼容的 `/chat/completions`）做分类推理：只生成 1 个 token，取该位置 `A/B/C` 的 `logprobs` 经 softmax 得到 `[正常, 广告, 诈骗]` 三类概率；`logprobs` 不完整时退回按字母硬分类。
- 默认模型：`deepseek-flash`（可用 `DEEPSEEK_MODEL` 覆盖，例如 `deepseek-v4-pro`）。
- 需要配置 `DEEPSEEK_API_KEY`：推荐写进项目根目录的 `.env`（已被 `.gitignore` 忽略，`chmod 600` 权限），或通过环境变量提供。
- **不再需要本地 Ollama 服务和模型文件**；`ollama_client.py` 已移除，客户端在 `deepseek_client.py`，分类逻辑在 `classifier.py`，HTTP 接口与返回格式保持不变。
## 环境变量（可选）
也可以直接 `cp .env.example .env` 后填入 `DEEPSEEK_API_KEY`（`.env` 已被 gitignore，不要提交）。
```bash
export DEEPSEEK_API_KEY="sk-..."                                      # 必填，也可写进 .env
export DEEPSEEK_MODEL="deepseek-flash"                               # 可选
export DEEPSEEK_API_URL="https://api.deepseek.com/chat/completions"  # 可选
export SERVER_HOST="0.0.0.0"                                         # 只经本机/隧道访问建议 127.0.0.1
export SERVER_PORT="8501"
```

## 启动服务
```bash
# 开发或调试
python app.py

```
## Systemd 部署（生产环境推荐）

### 1. 准备工作
确保已安装：
- Python 3.8+
- 一个可用的 DeepSeek API Key（写入项目根目录 `.env` 的 `DEEPSEEK_API_KEY=...`）
- 无需安装 Ollama / 拉取本地模型
### 2. 克隆仓库
```bash
git clone https://github.com/AXFOX/Tranquil-Inbox-Ward.git
cd Tranquil-Inbox-Ward
```

### 3. 使用部署脚本
```bash
# 给脚本执行权限
chmod +x deploy-systemd.sh

# 运行部署脚本（需要sudo权限）
sudo ./deploy-systemd.sh
```

### 4. 管理服务
```bash
# 查看服务状态
sudo systemctl status tranquil-inbox-ward

# 启动服务
sudo systemctl start tranquil-inbox-ward

# 停止服务
sudo systemctl stop tranquil-inbox-ward

# 重启服务
sudo systemctl restart tranquil-inbox-ward

# 查看日志
sudo journalctl -u tranquil-inbox-ward -f
```

### 5. 服务文件说明
- **服务文件**: `/etc/systemd/system/tranquil-inbox-ward.service`
- **安装目录**: 当前克隆的目录
- **虚拟环境**: `.Tranquil-Inbox-Ward/`（项目根目录下相同文件名的隐藏文件）
- **日志目录**: `/var/log/tranquil-inbox-ward/`

### 6. 注意事项
1. 部署脚本会在当前目录创建Python虚拟环境
2. 服务使用当前用户运行，无需创建专用系统用户
3. 确保项目根目录的 `.env` 里有有效的 `DEEPSEEK_API_KEY`（或服务环境变量里提供），否则分类接口会返回 500
4. 如需修改服务配置，编辑服务文件后运行：`sudo systemctl daemon-reload && sudo systemctl restart tranquil-inbox-ward`

## API 测试
项目提供了 `api_test.sh` 脚本，用于上线前测试API可用性。
用法: 
```
./api_test.sh "测试内容"
./api_test.sh -f filename.txt
./api_test.sh -i (交互模式)
```
### 示例输出
```bash
$ ./api_test.sh "今天天气真好"
测试内容: 今天天气真好
API URL: http://localhost:8501/v1/models/emotion_model:predict
----------------------------------------
{
  "predictions": [
    [
      0.9860662453108814,
      0.00696687734455927,
      0.00696687734455927
    ]
  ]
}

```

## 其它
- 源代码主文件：`app.py`  
- 已提供systemd部署脚本和模板文件
- 如需额外的容器化部署示例，可在仓库中补充 `Dockerfile`
- =-= So，欢迎PR
## 致谢
感谢 MollySophia 姐姐提供的 RWKV 小参数模型和 Ollama 下的 RWKV 推理实现（早期版本使用；现已切换为 DeepSeek API 推理）。
感谢 DeepSeek 提供 API 与必要的信息检索，帮助选择合适的实现方案。
感谢 Pmail 和伟大的开源与自由软件社区开发者们！