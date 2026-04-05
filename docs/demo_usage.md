# 快速使用指南

## Web 界面演示

### 启动

```bash
cd drg-microscope
python -m src.web.app
```

访问 http://localhost:5000

### 操作步骤

1. 在左侧表单输入主要诊断编码（如 `S72.001`）
2. 输入手术/操作编码（如 `00.7,81.51`）
3. 可选输入次要诊断编码
4. 点击"分析分组"
5. 在右侧查看分组结果和解释
6. 可勾选"启用LLM解释润色"获取更自然的解释文本

### 快速示例

点击"快速示例"按钮加载预设病例。

## CLI 模式

### 单病例查询

```bash
python -m src.cli.main --diagnosis S72.001 --operation 00.7,81.51
```

### 带LLM解释

```bash
python -m src.cli.main --diagnosis S72.001 --operation 00.7,81.51 --use-llm
```

### 批量CSV处理

```bash
python -m src.cli.main --file data/sample_cases.csv --output results.json
```

## CSV格式说明

CSV文件应包含以下列（第一行为表头）：

```
patient_id,primary_diagnosis_code,primary_diagnosis_name,secondary_diagnoses,operations,age,gender
```

- `secondary_diagnoses`：多个诊断用分号分隔，格式为`编码:名称`或仅`编码`
- `operations`：多个手术用分号分隔，格式同上