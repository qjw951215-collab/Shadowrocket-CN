"""Build the Shadowrocket direct module. Run from the repository root."""
import io
import re
import tarfile
import time
from pathlib import Path
from urllib.request import urlopen

RAW = 'https://raw.githubusercontent.com/'
DNS = RAW + 'felixonmars/dnsmasq-china-list/master/accelerated-domains.china.conf'
SITES = 'https://codeload.github.com/v2fly/domain-list-community/tar.gz/refs/heads/master'
AI = RAW + 'qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule'
ADS = RAW + 'qjw951215-collab/Shadowrocket-Stash-AdBlock/main/AdBlockLite.sgmodule'
OUT = Path('ChinaDirect.sgmodule')
GEO = 'GEOIP,CN,DIRECT,no-resolve'
TLD = {'cn', 'xn--fiqs8s', 'xn--fiqz9s'}
HOST = re.compile(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}')
PROTECTED = set("""
apple.com apple.cn apple.com.cn apple-dns.net apple-cloudkit.com aaplimg.com
icloud.com icloud-content.com icloudcdn.com cdn-apple.com mzstatic.com siri.com
openai.com openai.org openaimerge.com chatgpt.com chat.com oaistatic.com
oaistatsig.com oaiusercontent.com chatgptusercontent.com oai.com auth0.com
workos.com workoscdn.com cloudflare.com cloudflare.net fastly.net fastly-edge.com
akamaized.net akamai.net akamaiedge.net sentry.io stripe.com hcaptcha.com
github.com githubusercontent.com github.io google.com googleapis.com
gstatic.com googleusercontent.com microsoft.com microsoftonline.com
amazonaws.com cloudfront.net azureedge.net windows.net youtube.com
aliyuncs.com myqcloud.com bcebos.com baidubce.com volces.com pages.dev
gitee.io vercel.app netlify.app imgix.net datadoghq.com jsdelivr.net
auth0.net arkoselabs.com recaptcha.net live.com microsoftonline.net
""".split())
# Only allow common generic TLDs for automatically imported suffixes.
GENERIC = {'com', 'net', 'org', 'io', 'cc', 'tv', 'me', 'app', 'tech', 'top', 'vip', 'xyz'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def download(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=35) as response:
                data = response.read(12_000_001)
            require(0 < len(data) <= 12_000_000, 'Unexpected response size: ' + url)
            return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def valid(h):
    return len(h) <= 253 and HOST.fullmatch(h) is not None


def parents(h):
    parts = h.split('.')
    return {'.'.join(parts[i:]) for i in range(len(parts))}


def v2fly(data):
    # Read plain data files in memory only. Never extract or execute upstream files.
    files = {}
    total = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode='r|gz') as archive:
        for entry in archive:
            if not entry.isfile() or not re.fullmatch(r'[^/]+/data/[^/]+', entry.name):
                continue
            total += entry.size
            require(total <= 24_000_000, 'Unexpected archive size')
            files[entry.name.split('/')[-1]] = archive.extractfile(entry).read().decode()
    pending = ['geolocation-cn']
    visited, result = set(), set()
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        visited.add(key)
        for line in files[key].splitlines():
            fields = line.partition('#')[0].lower().split()
            if not fields:
                continue
            token, tags = fields[0], fields[1:]
            if token.startswith('include:'):
                if not tags or tags == ['@-!cn']:
                    pending.append(token.split(':', 1)[1])
            elif not tags or tags == ['@cn']:
                host = token.removeprefix('domain:')
                if valid(host):  # Excludes full:, regexp: and keyword: entries.
                    result.add(host)
    return result


def ai_routes(text):
    section = ''
    routes = set()
    suffixes = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('['):
            section = line.lower()
            continue
        if section == '[rule]':
            fields = [x.strip().lower() for x in line.split(',')]
            require(len(fields) == 3 and fields[0] in {'domain', 'domain-suffix'}
                    and valid(fields[1]) and fields[2], 'Unrecognized AI routing format')
            if fields[2] != 'direct':
                routes.add(fields[1])
                if fields[0] == 'domain-suffix':
                    suffixes.add(fields[1])
    required = {'guzzoni.apple.com', 'openai.com', 'chatgpt.com', 'apple-relay.apple.com'}
    require(len(routes) >= 30 and required <= routes
            and ('api.openai.com' in routes or 'openai.com' in suffixes), 'Incomplete AI rules')
    return routes


# Accept only explicit domain suffix syntax from each project.
FEEDS = {
    'meta': ('MetaCubeX/meta-rules-dat/meta/geo/geosite/geolocation-cn.list', '+.', 3000),
    'china': ('blackmatrix7/ios_rule_script/master/rule/Clash/China/China_Domain.txt', '.', 2000),
    'acl': ('ACL4SSR/ACL4SSR/master/Clash/ChinaDomain.list', 'DOMAIN-SUFFIX,', 300),
    'direct': ('Loyalsoldier/surge-rules/release/direct.txt', '.', 60000),
    'proxy': ('Loyalsoldier/surge-rules/release/proxy.txt', '.', 10000),
}
GUARD = set("""
oaistatic.com oaiusercontent.com oaistatsig.com openai.com chatgpt.com
chatgptusercontent.com openaiapi-site.azureedge.net openai.org chat.com
apple.com apple-dns.net apple-cloudkit.com siri.com icloud.com aaplimg.com
apple-relay.cloudflare.com apple-relay.fastly-edge.com mask-api.icloud.com
fastly-edge.com livekit.cloud statsig.com statsigapi.net featuregates.org
intercom.io intercomcdn.com sentry.io workos.com workoscdn.com stripe.com
cloudflareinsights.com browser-intake-datadoghq.com cdn-apple.com
auth0.com arkoselabs.com imgix.net challenges.cloudflare.com
openaimerge.com azurefd.net azureedge.net windows.net fastly.net
ai.com algolia.net identrust.com launchdarkly.com observeit.net segment.io
usefathom.com datadoghq.com cloudflare.net akamaized.net cdn-apple.com
anthropic.com claude.ai claude.com claudeusercontent.com x.ai grok.com
perplexity.ai pplx.ai deepmind.com deepmind.google meta.ai googleapis.com
""".split())
PROTECTED.update(GUARD)
# Do not introduce shared CDN or analytics suffixes via supplemental feeds.
SUPPLEMENT_EXCLUSIONS = {'yunjiasu-cdn.net', 'mmstat.com', 'meitustat.com',
                          'clouddn.com', 'alibabacloud.com', 'aliexpress.com'}

def suffixes(text, prefix):
    return {line[len(prefix):] for line in text.splitlines()
            if line.startswith(prefix) and valid(line[len(prefix):])}


def corroborated(dns, feeds, reviewed):
    m, b, a = (feeds[key] for key in ('meta', 'china', 'acl'))
    # Automatic expansion needs two service lists plus dnsmasq and direct.
    consensus = dns & ((m & b) | (m & a) | (a & b))
    candidates = feeds['direct'] & (consensus | (reviewed & (m | b | a)))
    proxy = feeds['proxy']
    excluded = {p for host in proxy for p in parents(host)}
    denied = proxy | SUPPLEMENT_EXCLUSIONS
    return {h for h in candidates if h not in excluded and not parents(h) & denied}


def supplements(dns):
    feeds = {}
    for key, (path, prefix, minimum) in FEEDS.items():
        raw = download(RAW + path).decode('utf-8-sig')
        feeds[key] = suffixes(raw, prefix)
        require(len(feeds[key]) >= minimum, 'Incomplete feed: ' + key)
        if key == 'proxy':
            feeds[key].update(line for line in raw.splitlines() if valid(line))
    reviewed = set(Path('reviewed.txt').read_text().splitlines())
    require(all(valid(h) for h in reviewed), 'Invalid reviewed domain')
    return corroborated(dns, feeds, reviewed)


def check_ai(current, ai):
    for h in ai | GUARD:
        overlap = parents(h) & current
        if h in {'icloud.com.cn', 'apple.com.cn', 'apple.cn'}:
            overlap.discard('cn')
        require(not overlap, 'AI destination shadowed: ' + h)
    guarded = ai | GUARD
    for h in current:
        require(not (parents(h) & guarded), 'AI subdomain captured: ' + h)


def filter_sites(candidates, base, ai, ads):
    # Only these Apple suffixes intentionally precede the general .cn rule.
    for host in ai:
        overlap = parents(host) & base
        if host in {'icloud.com.cn', 'apple.com.cn', 'apple.cn'}:
            overlap.discard('cn')
        require(not overlap, f'Base would override AI: {host}')
    require(all(not (parents(h) & ai) for h in base), 'Base overlaps AI suffix')
    blocked = ai | PROTECTED | ads
    denied_parents = {s for h in blocked for s in parents(h)}
    extra = set()
    unavailable = blocked | base
    for h in candidates:
        if (not valid(h) or h.rsplit('.', 1)[1] not in GENERIC or
                h in denied_parents or parents(h) & unavailable or
                re.search(r'apple|icloud|siri|chat-?gpt|open-?ai|oauth|captcha|'
                          r'cloudflare|cloudfront|akamai|fastly|(^|[.-])(boe|test)[.-]', h)):
            continue
        extra.add(h)
    return {h for h in extra if not (parents(h) - {h}) & extra}


def render(base, extra):
    lines = ['#!name=国内直连',
             '#!desc=国内常用域名与中国大陆 IP 直连，未匹配流量沿用原配置。请排在去广告和 AI 模块之后。',
             '#!category=分流', '', '[Rule]', '# 基础域名']
    lines.extend('DOMAIN-SUFFIX,' + h + ',DIRECT' for h in sorted(base))
    lines.extend(['', '# GitHub 多来源交叉筛选，来源与许可见仓库 notices 目录'])
    lines.extend('DOMAIN-SUFFIX,' + h + ',DIRECT' for h in sorted(extra))
    lines.extend(['', '# 仅匹配 IP 请求，不触发额外 DNS 查询。', GEO])
    return '\n'.join(lines) + '\n'


def render_clash(domains):
    return 'payload:\n' + ''.join(f'  - DOMAIN-SUFFIX,{h}\n' for h in sorted(domains))


def verify_change(previous, current):
    require(1000 <= len(current) <= 15000, 'Unexpected rule count')
    require(len(previous ^ current) <= len(previous) * 0.15, 'Change exceeds 15%, review inputs')


def main():
    base = set(Path('base.txt').read_text().splitlines())
    require(TLD <= base and all(valid(h) for h in base - TLD), 'Invalid base')
    ai = ai_routes(download(AI).decode('utf-8-sig'))
    ads = set(re.findall(r'^DOMAIN,([a-z0-9.-]+),REJECT$',
                         download(ADS).decode('utf-8-sig'), re.M))
    dns = set(re.findall(r'^server=/([a-z0-9.-]+)/[^/\s]+$',
                         download(DNS).decode('utf-8-sig'), re.M))
    sites = v2fly(download(SITES))
    print(f'dnsmasq={len(dns)}, v2fly={len(sites)}, AI={len(ai)}, ads={len(ads)}')
    require(len(dns) >= 70000 and len(sites) >= 2500 and len(ads) >= 5000, 'Incomplete inputs')
    more = supplements(dns)
    print(f'corroborated={len(more)}')
    extra = filter_sites((dns & sites) | more, base, ai, ads)
    previous = set(re.findall(r'^DOMAIN-SUFFIX,([^,]+),DIRECT$', OUT.read_text(), re.M))
    current = base | extra
    print(f'base={len(base)}, extra={len(extra)}, total={len(current)}, '
          f'added={len(current - previous)}, removed={len(previous - current)}')
    check_ai(current, ai)
    verify_change(previous, current)
    result = render(base, extra)
    temp = OUT.with_suffix('.tmp')
    temp.write_text(result)
    temp.replace(OUT)
    OUT.with_suffix(".yaml").write_text(render_clash(current))


if __name__ == '__main__':
    main()
