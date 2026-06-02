# Mock Acorn PLMS API

一个基于 FastAPI 的 Acorn PLMS 模拟接口服务，用于本地联调 learner 同步、鉴权、用户查询和集成日志查看。

## 功能

- 健康检查接口
- 创建或更新 learner
- 查询已同步 learner 列表
- 查看集成日志
- 使用 Bearer Token 模拟 Acorn API 鉴权

## 环境要求

- Python 3.9+
- FastAPI
- Uvicorn
- Pydantic v2

## 安装

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn pydantic
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install fastapi uvicorn pydantic
```

## 启动服务

```bash
uvicorn main:app --reload
```

默认访问地址:

```text
http://127.0.0.1:8000
```

FastAPI 自动生成的接口文档:

```text
http://127.0.0.1:8000/docs
```

## 鉴权

受保护接口需要在请求头中传入:

```text
Authorization: Bearer demo-acorn-token
```

当前 mock token 定义在 `main.py`:

```python
ACORN_TOKEN = "demo-acorn-token"
```

## 接口列表

| Method | Path | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | `/health` | 否 | 健康检查 |
| POST | `/acorn/users` | 是 | 创建或更新 learner |
| GET | `/acorn/users` | 是 | 查询 learner 列表 |
| GET | `/integration-logs` | 否 | 查询集成日志 |

## 示例请求

### 健康检查

```bash
curl http://127.0.0.1:8000/health
```

响应示例:

```json
{
  "status": "ok",
  "service": "Mock Acorn PLMS API"
}
```

### 创建 learner

```bash
curl -X POST http://127.0.0.1:8000/acorn/users \
  -H "Authorization: Bearer demo-acorn-token" \
  -H "Content-Type: application/json" \
  -d '{
    "external_user_id": "EMP-001",
    "full_name": "Alex Chen",
    "email": "alex.chen@example.com",
    "role": "Software Engineer",
    "department": "Engineering",
    "employment_type": "Full-time",
    "onboarding_start_date": "2026-05-29",
    "active": true,
    "capability_profile": [
      {
        "capability": "Python",
        "required_level": "Intermediate"
      },
      {
        "capability": "Security Awareness",
        "required_level": "Foundational"
      }
    ],
    "learning_pathway": "engineering-onboarding",
    "source_system": "HRMS"
  }'
```

响应中的 `action` 会返回:

- `created`: 当前 `external_user_id` 不存在，创建 learner
- `updated`: 当前 `external_user_id` 已存在，更新 learner

### 查询 learner 列表

```bash
curl http://127.0.0.1:8000/acorn/users \
  -H "Authorization: Bearer demo-acorn-token"
```

### 查询集成日志

```bash
curl http://127.0.0.1:8000/integration-logs
```

## 数据说明

learner 数据目前保存在内存中的 `learners` 列表里，集成日志保存在 `integration_logs` 列表里。服务重启后，这些数据会被清空。

## 常见问题

### 返回 401

确认请求头是否包含正确 token:

```text
Authorization: Bearer demo-acorn-token
```

### `learner.model_dump()` 报错

项目使用的是 Pydantic v2。如果本地安装的是 Pydantic v1，请升级:

```bash
pip install --upgrade pydantic
```
