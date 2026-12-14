#!/usr/bin/env bash
#set -euo pipefail

# 可选参数：指定虚拟环境目录名（默认 .venv）
VENV_NAME="${1:-.TranquilInboxWard}"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "工作目录: $ROOT_DIR"
if [ -d "$VENV_NAME" ]; then
    echo "虚拟环境 '$VENV_NAME' 已存在，使用该环境。"
else
    echo "创建虚拟环境 '$VENV_NAME'..."
    python3 -m venv "$VENV_NAME"
fi

echo "激活虚拟环境并安装依赖（在脚本内执行）..."
# shellcheck disable=SC1091
source "$VENV_NAME/bin/activate"

pip install --upgrade pip setuptools wheel

if [ -f "requirements.txt" ]; then
    echo "安装 requirements.txt 中的依赖..."
    pip install -r requirements.txt
else
    echo "未找到 requirements.txt，安装最小依赖 Flask..."
    pip install Flask
fi

# 检测 DeepSeek API Key 配置（仅提醒，不联网校验）
if [ -f ".env" ] && grep -q '^DEEPSEEK_API_KEY=..*' .env; then
    echo "检测到 .env 中的 DEEPSEEK_API_KEY"
elif [ -n "${DEEPSEEK_API_KEY:-}" ]; then
    echo "检测到环境变量 DEEPSEEK_API_KEY"
else
    echo "未配置 DEEPSEEK_API_KEY：请写入项目根目录 .env，否则分类接口会返回 500。"
fi

echo
echo "完成。要在当前 shell 中激活虚拟环境，运行："
echo "  source $VENV_NAME/bin/activate"