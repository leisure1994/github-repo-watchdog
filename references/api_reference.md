# GitHub API 参考

## 认证

GitHub API 支持多种认证方式：

### Personal Access Token
```
Authorization: token ghp_xxx
```

生成地址：https://github.com/settings/tokens

## 核心接口

### 仓库基本信息
```
GET /repos/{owner}/{repo}
```

响应字段：
- `stargazers_count` - Star 数量
- `forks_count` - Fork 数量
- `open_issues_count` - 未解决 Issue 数量
- `watchers_count` - Watch 数量
- `updated_at` - 最后更新时间

### Issues 列表
```
GET /repos/{owner}/{repo}/issues?state=open&sort=created&direction=desc
```

参数：
- `state` - open/closed/all
- `sort` - created/updated/comments
- `direction` - asc/desc
- `per_page` - 每页数量（最大 100）

### Pull Requests 列表
```
GET /repos/{owner}/{repo}/pulls?state=open&sort=created&direction=desc
```

参数同 Issues。

### Releases 列表
```
GET /repos/{owner}/{repo}/releases?per_page=5
```

### 评论列表
```
GET /repos/{owner}/{repo}/issues/comments?sort=created&direction=desc&per_page=10
```

## 速率限制

### 未认证
- 60 请求/小时
- 按 IP 地址限制

### 已认证
- 5000 请求/小时
- 按用户限制

### 检查限额
```
GET /rate_limit
```

响应：
```json
{
  "resources": {
    "core": {
      "limit": 5000,
      "remaining": 4999,
      "reset": 1372700873
    }
  }
}
```

## 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 401 | 认证失败 |
| 403 | 限额已满或无权限 |
| 404 | 仓库不存在 |
| 422 | 参数错误 |

## 参考文档

- [GitHub REST API 文档](https://docs.github.com/en/rest)
- [速率限制指南](https://docs.github.com/en/rest/overview/rate-limits-for-the-rest-api)
