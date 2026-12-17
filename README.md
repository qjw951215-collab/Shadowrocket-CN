# Shadowrocket 国内直连

适用于 iPhone 和 iPad 上的 Shadowrocket（小火箭）。国内常用域名和中国大陆 IP 走 `DIRECT`，未命中的流量继续按现有配置分流。无需安装证书，也无需填写节点名。

## 添加订阅

1. 打开 Shadowrocket → 配置 → 模块 → 右上角 ＋，粘贴下方链接并下载。
2. 启用「国内直连」，将首页的「全局路由」设为「配置」。
3. 如果同时使用去广告和 AI 模块，点「模块」页面的「···」调整顺序。建议从上到下依次为 **综合去广告 → Siri AI + OpenAI → 国内直连**。

```text
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.sgmodule
```

**顺序会影响拦截效果。** 例如 `mobads.baidu.com` 既是广告主机，也属于 `baidu.com`。把去广告模块放在前面，才能优先匹配 `REJECT`。模块规则优先于主配置，若特殊分流只写在主配置里，请检查有无域名重叠。

## 分流范围

- 171 条域名后缀规则，覆盖 `.cn`、`.中国`、`.中國` 及微信、支付宝、淘宝、京东、抖音、小红书、哔哩哔哩、百度、地图、银行等常用服务的部分域名。按域名匹配，同一 App 的不同请求可能采用不同线路。
- 一条 `GEOIP,CN,DIRECT,no-resolve` 规则，按本机 GeoIP 数据库识别大陆 IP。不会为了地域判断额外解析未匹配的域名。若某国内域名未列入清单，其请求仍可由主配置处理。
- 不添加代理、DNS、HTTPS 解密或兜底规则。不会主动指定境外流量的出口。Siri 与 ChatGPT 的固定出口仍需单独启用原有 [AI 模块](https://github.com/qjw951215-collab/Shadowrocket-AI)。

## 快速检查

在「配置 → 测试规则」或连接记录里检查，以下示例按上述三个模块同时启用时的预期列出。

| 测试域名 | 预期结果 |
| --- | --- |
| `www.12306.cn`、`www.taobao.com`、`wx.qq.com` | 直连 |
| `mobads.baidu.com` | 由[去广告模块](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock)拒绝 |
| `guzzoni.apple.com`、`api.openai.com` | 由 AI 模块指定固定出口 |
| `github.com` | 留给其他规则或主配置 |

如需恢复原有分流，停用「国内直连」即可。
