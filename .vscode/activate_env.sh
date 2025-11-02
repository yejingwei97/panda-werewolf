#!/bin/bash
# VS Code 终端启动时自动执行的脚本
# 用于激活虚拟环境

if [ -f "${workspaceFolder}/venv/bin/activate" ]; then
    source "${workspaceFolder}/venv/bin/activate"
    export PYTHONPATH="${workspaceFolder}/../panda_factor/panda_common:${workspaceFolder}/../panda_factor/panda_llm:$PYTHONPATH"
fi
