# EasyPrivacy for Mihomo

直接从 [EasyPrivacy 官方订阅](https://easylist.to/easylist/easyprivacy.txt)生成 Mihomo 域名规则。GitHub Actions 每天 08:37 UTC（台北时间 16:37）检查上游，也可在 Actions 页面手动运行。工作流用 Mihomo 重新读取 `.mrs`，核对域名集合后才发布。规则变化时才提交产物。

## 订阅

把下面这段放在 `rule-providers:` 下。`interval` 的单位是秒。

```yaml
  EasyPrivacy:
    type: http
    behavior: domain
    format: mrs
    interval: 86400
    url: https://raw.githubusercontent.com/kljjh/easyprivacy-mihomo/main/dist/EasyPrivacy.mrs
    path: ./providers/EasyPrivacy.mrs
```

在 `rules:` 中用 `RULE-SET,EasyPrivacy,隐私防护` 引用你已有的策略组，也可用内置的 `REJECT`。需要文本格式时，将 `format` 改为 `text`，并把 `url` 和 `path` 的扩展名改成 `.txt`。

## 转换范围与授权

转换器将 `||example.com^` 形式的无条件拦截转为 `+.example.com`。路径规则、带修饰符的拦截和条件区块里的拦截会跳过。检测到带域名的放行例外时，会移除可能覆盖该例外的后缀拦截。Mihomo 按连接的目标域名匹配，因此与浏览器里的 EasyPrivacy 覆盖有差异。

生成规则源自 [The EasyList authors](https://easylist.to/)，经域名提取与格式转换，按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 分发。参见 [EasyList 上游授权说明](https://easylist.to/pages/licence.html)。
