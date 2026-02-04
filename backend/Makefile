# 股票交易策略回测系统 Makefile

# 项目根目录
PROJECT_ROOT := $(shell pwd)

# Python 命令
PYTHON := python3

# 依赖文件
REQUIREMENTS := requirements.txt

# 示例文件
EXAMPLE := examples/example_usage.py

# 默认目标
all: install run

# 安装依赖
install:
	@echo "正在安装项目依赖..."
	@pip install -r $(REQUIREMENTS) -i https://pypi.tuna.tsinghua.edu.cn/simple

# 运行示例
run:
	@echo "正在运行示例..."
	@$(PYTHON) $(EXAMPLE)

# 清理生成文件
clean:
	@echo "正在清理生成文件..."
	@find $(PROJECT_ROOT) -name "__pycache__" -type d -exec rm -rf {} \;
	@find $(PROJECT_ROOT) -name "*.pyc" -type f -exec rm -f {} \;
	@find $(PROJECT_ROOT) -name "*.pyo" -type f -exec rm -f {} \;

# 检查代码风格
lint:
	@echo "正在检查代码风格..."
	@pip install -q flake8
	@flake8 $(PROJECT_ROOT)

# 查看项目结构
structure:
	@echo "项目结构："
	@find $(PROJECT_ROOT) -type f -name "*.py" | sort

# 打包为源代码分发包
package:
	@echo "正在创建源代码分发包..."
	@$(PYTHON) setup.py sdist

# 打包为wheel格式
wheel:
	@echo "正在创建wheel格式分发包..."
	@$(PYTHON) setup.py bdist_wheel

# 帮助信息
help:
	@echo "股票交易策略回测系统 Makefile"
	@echo "================================"
	@echo "可用目标："
	@echo "  all            - 安装依赖并运行示例"
	@echo "  install        - 安装项目依赖"
	@echo "  run            - 运行示例"
	@echo "  clean          - 清理生成文件"
	@echo "  lint           - 检查代码风格"
	@echo "  structure      - 查看项目结构"
	@echo "  package        - 打包为源代码分发包"
	@echo "  wheel          - 打包为wheel格式分发包"
	@echo "  help           - 显示帮助信息"