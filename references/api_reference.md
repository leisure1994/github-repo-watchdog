# GitHub API Reference

## Endpoints Used

### Repo Stats
```
GET /repos/{owner}/{repo}
```
Returns: stargazers_count, forks_count, open_issues_count, watchers_count

### Stargazers
```
GET /repos/{owner}/{repo}/stargazers
```
Params: `per_page`, `since`
Returns: list of users who starred

### Issues
```
GET /repos/{owner}/{repo}/issues
```
Params: `state`, `sort`, `direction`, `since`, `per_page`
Returns: issues + PRs (PRs have `pull_request` field)

### Releases
```
GET /repos/{owner}/{repo}/releases
```
Params: `per_page`
Returns: releases with tag_name, name, body, html_url

### Comments
```
GET /repos/{owner}/{repo}/issues/comments
```
Params: `sort`, `direction`, `since`, `per_page`
Returns: issue/PR comments

## Rate Limits

- Authenticated: 5,000 requests/hour
- Unauthenticated: 60 requests/hour

With default 5-min interval × 6 repos × 4 endpoints = ~48 requests/hour.
Well within authenticated limits.

## Auth Header

```
Authorization: token ghp_xxx
Accept: application/vnd.github.v3+json
User-Agent: github-repo-watchdog/1.0
```

## Token Scope

Required: `public_repo` (for public repos) or `repo` (for private repos)

Generate at: https://github.com/settings/tokens
