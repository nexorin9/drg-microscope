# Changelog

## [0.1.0] - 2026-04-03

### 新增

- DRG分组放大镜核心引擎
- CHS-DRG 规则解析器（支持 MDC→ADRG→DRG 层次结构）
- 病历数据解析器（支持 JSON/CLI/CSV 多格式输入）
- LLM 解释生成模块（Anthropic API 集成）
- Flask Web 界面（支持分组分析、相邻组对比、LLM润色）
- CLI 工具（单病例查询 + CSV 批量处理）
- 示例数据：5个典型病例 + 示例DRG规则
- 测试套件（pytest，覆盖规则引擎、解析器、Web API）
- API 文档和演示指南

### 功能特性

- 分组结果：DRG代码、名称、权重、MDC、ADRG
- 分组路径追踪（主要诊断→MDC→ADRG→DRG）
- 相邻组对比说明
- 风险提示（无手术操作、编码异常等）
- 改进建议生成
- LLM 解释润色（可选，需配置 ANTHROPIC_API_KEY）