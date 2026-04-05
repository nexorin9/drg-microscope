# API 文档

## 概述

DRG分组放大镜提供 REST API 接口，方便前端或其他系统集成调用。

**Base URL**: `http://localhost:5000`

## 端点

### GET /

首页，返回 Web 界面。

### POST /api/group

执行 DRG 分组分析。

**请求体**（JSON）:

```json
{
  "primary_diagnosis": {
    "code": "S72.001",
    "name": "股骨颈骨折"
  },
  "operations": [
    {"code": "00.7"},
    {"code": "81.51"}
  ],
  "secondary_diagnoses": [
    {"code": "M80.001", "name": "骨质疏松"}
  ],
  "use_llm": false
}
```

**响应**（200 OK）:

```json
{
  "result": {
    "primary_group": {
      "code": "IF35",
      "name": "髋关节置换术",
      "weight": 4.5,
      "mdc": "MDCF",
      "mdc_name": "肌肉骨骼系统及结缔组织疾病",
      "adrg": "IF35",
      "adrg_name": "髋关节置换术",
      "grouping_path": [...],
      "matched_codes": [...]
    },
    "alternative_groups": [...],
    "not_matched_rules": [],
    "risk_flags": []
  },
  "explanation": "【分组结果】IF35 髋关节置换术\n..."
}
```

**错误响应**（400 Bad Request）:

```json
{
  "error": "主要诊断不能为空"
}
```

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误（缺少主要诊断等） |
| 500 | 服务器内部错误 |