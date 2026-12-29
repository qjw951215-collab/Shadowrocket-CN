# Shadowrocket 国内直连 · China Direct Rules

[项目与订阅总目录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules#项目与订阅总目录) / 规则源 · 国内直连 · [Loon 整合版](https://github.com/qjw951215-collab/Loon-Rules)

China mainland domain and IP direct-routing module for Shadowrocket; unmatched requests follow your existing configuration.

**快速入口 / Quick links：** [Shadowrocket 模块](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.sgmodule) · [Stash 覆写](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.stoverride) · [Stash 规则集](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.yaml)


适用于 iPhone 和 iPad 上的 Shadowrocket（小火箭）。国内常用域名和中国大陆 IP 走 `DIRECT`，未命中的流量继续按现有配置分流。无需安装证书，也无需填写节点名。

## Shadowrocket 添加订阅

1. 打开 Shadowrocket → 配置 → 模块 → 右上角 ＋，粘贴下方链接并下载。
2. 启用「国内直连」，将首页的「全局路由」设为「配置」。
3. 如果同时使用去广告和 AI 模块，点「模块」页面的「···」调整顺序。建议从上到下依次为 **综合去广告 → Siri AI + OpenAI → 国内直连**。

```text
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.sgmodule
```

**顺序会影响拦截效果。** 例如 `mobads.baidu.com` 既是广告主机，也属于 `baidu.com`。把去广告模块放在前面，才能优先匹配 `REJECT`。模块规则优先于主配置，若特殊分流只写在主配置里，请检查有无域名重叠。

## Stash 国内直连

在 Stash「覆写」点 ＋，从 URL 添加以下地址并启用。首次载入后检查 qjw-ChinaDirect 是否下载成功。

```text
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.stoverride
```

覆写从上到下合并，规则默认前插。把国内直连覆写排在去广告和 AI 覆写上方，使后合并的广告和 AI 规则优先。若这两类规则仅在主配置里，请改用下方手动方式控制顺序。已启用 Stash-Loon-Rules 整套覆写时无需重复添加。

### 手动配置规则集（与上方覆写二选一）

Stash 使用以下域名规则集，不含代理节点。请将它添加到现有配置的 `rule-providers`，并将下面两条规则按顺序放在去广告和 AI 规则之后、兜底规则之前。已有同名配置段时只合并对应条目。

```yaml
rule-providers:
  ChinaDirect:
    type: http
    behavior: classical
    url: https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.yaml
    path: ./ruleset/ChinaDirect.yaml
    interval: 14400

rules:
  - RULE-SET,ChinaDirect,DIRECT
  - GEOIP,CN,DIRECT,no-resolve
```

第一条规则按订阅中的域名直连，每 4 小时刷新一次。第二条使用客户端的 GeoIP 数据库匹配大陆 IP，已有相同规则时无需重复添加。

## 分流范围

- 171 条基础域名后缀规则加上每 4 小时筛选的域名，覆盖 `.cn`、`.中国`、`.中國` 及微信、支付宝、淘宝、京东、抖音、小红书、哔哩哔哩、百度、地图、银行等常用服务的部分域名。按域名匹配，同一 App 的不同请求可能采用不同线路。
- 一条 `GEOIP,CN,DIRECT,no-resolve` 规则，按本机 GeoIP 数据库识别大陆 IP。不会为了地域判断额外解析未匹配的域名。若某国内域名未列入清单，其请求仍可由主配置处理。
- 不添加代理、DNS、HTTPS 解密或兜底规则。不会主动指定境外流量的出口。Siri 与 ChatGPT 的固定出口仍需单独启用原有 [AI 模块](https://github.com/qjw951215-collab/Shadowrocket-AI)。

## 每 4 小时更新

[查看运行记录或手动更新](https://github.com/qjw951215-collab/Shadowrocket-CN/actions/workflows/update.yml) · [生成脚本](build.py) · [基础清单](base.txt)

GitHub Actions 计划于北京时间 **01:23、05:23、09:23、13:23、17:23、21:23** 检查。校验通过且规则有变化才同步更新 `ChinaDirect.sgmodule` 和 `ChinaDirect.yaml`。已添加的用户直接刷新模块即可。GitHub 定时运行可能延迟，公开仓库连续 60 天无活动时定时任务可能被暂停，可在 Actions 页面重新启用。

1. 原有来源继续取 [dnsmasq-china-list](https://github.com/felixonmars/dnsmasq-china-list) 和 [domain-list-community](https://github.com/v2fly/domain-list-community) 国内域名的交集。补充来源使用 [MetaCubeX](https://github.com/MetaCubeX/meta-rules-dat/blob/meta/geo/geosite/geolocation-cn.list)、[blackmatrix7](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Clash/China/China_Domain.txt)、[ACL4SSR](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/ChinaDomain.list) 与 [Loyalsoldier](https://github.com/Loyalsoldier/surge-rules/tree/release)。自动补充须命中前三份中的至少两份、dnsmasq 和 Loyalsoldier direct。[已核对的候选](reviewed.txt) 须命中前三份中的至少一份及 direct。补充时排除 Loyalsoldier proxy 中有包含关系的域名。不同项目可能共用数据来源。只接收域名后缀，不从这些清单导入关键词、IP、正则或脚本。
2. 只读拉取 [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI/blob/main/AppleAI.sgmodule) 的非直连域名，排除相同域名、上级域名和子域名。基础规则仅允许 `.cn` 与 AI 模块中的 `icloud.com.cn`、`apple.com.cn` 和 `apple.cn` 重叠。请将 AI 模块排在「国内直连」前面，让这些域名优先使用「Apple出口」。其他基础规则冲突仍会停止发布。自动新增部分还会排除已知 Apple、OpenAI、鉴权、共享托管服务及去广告名单中存在覆盖关系的域名。原有基础规则仍需遵守上面的模块顺序。
3. 下载失败、AI 格式异常、规则数量超出范围、相对上一版的新增与删除合计超过 15% 或测试失败时，保留上次发布的订阅。排查时可查看 Actions 日志。仅处理域名文本，不执行上游脚本。

本地验证可在仓库根目录用 Python 3.10 或更高版本执行 `python3 build.py && python3 -m unittest -v`。生成文件请勿手动编辑，固定规则维护在 `base.txt`。

域名来源许可与署名见 [Felix Yan / WTFPL v2](notices/dnsmasq-china-list.txt) 和 [V2Ray / MIT](notices/domain-list-community.txt)。

## 快速检查

在「配置 → 测试规则」或连接记录里检查，以下示例按上述三个模块同时启用时的预期列出。

| 测试域名 | 预期结果 |
| --- | --- |
| `www.12306.cn`、`www.taobao.com`、`wx.qq.com` | 直连 |
| `mobads.baidu.com` | 由[去广告模块](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock)拒绝 |
| `guzzoni.apple.com`、`api.openai.com` | 使用 AI 模块的「固定出口」 |
| `www.icloud.com.cn`、`www.apple.com.cn`、`apple.cn` | 使用 AI 模块的「Apple出口」 |
| `github.com` | 留给其他规则或主配置 |

如需恢复原有分流，停用「国内直连」即可。


## 支持项目 / Support this project

如果这个项目为你节省了时间、解决了实际问题，欢迎自愿请维护者喝杯咖啡，支持项目后续工作，包括国内直连规则整理与客户端兼容性核对。每一份鼓励都能让持续维护多一份动力。

| 支付宝 | 微信支付 |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg" alt="支付宝自愿赞赏二维码" width="180"></a> | <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg" alt="微信自愿赞赏二维码" width="180"></a> |
| [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg) | [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg) |

**赞赏完全自愿。** 本仓库现有免费功能和使用方式保持不变，是否赞赏不影响下载、订阅或更新，也不承诺额外服务。感谢每一位使用、反馈和支持此项目的朋友！

### 反馈与 Star / Feedback

如果项目对你有帮助，欢迎在仓库右上角点击 ⭐ Star，方便之后找到更新。If this project helps, consider starring it. [反馈问题 / Issues](https://github.com/qjw951215-collab/Shadowrocket-CN/issues) 时请不要附上账号、密码或私有订阅地址。

**相关项目 / Related projects：** [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI) · [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock)
