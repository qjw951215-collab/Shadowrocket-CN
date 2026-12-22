import unittest
import build


class RoutingTests(unittest.TestCase):
    def test_clash_subscription(self):
        domains = {line.split(',')[1] for line in build.OUT.read_text().splitlines()
                   if line.startswith('DOMAIN-SUFFIX,')}
        payload = build.OUT.with_suffix('.yaml').read_text().splitlines()
        self.assertEqual(payload[0], 'payload:')
        self.assertEqual(payload[1:], ['  - DOMAIN-SUFFIX,' + h for h in sorted(domains)])

    def test_exclusions(self):
        candidates = {
            'sample.com', 'sub.sample.com', 'qq.com', 'image.qq.com', 'site.cn',
            'openai.com', 'cdn.openai.com', 'apple-relay.apple.com', 'smoot.apple.com',
            'api.chatgpt.com', 'icloud.com', 'github.com', 'cloudflare.com',
            'provider.com', 'relay.provider.com', 'sub.relay.provider.com',
            'ads.example.net', 'example.net', 'com', '127.0.0.1', 'x.org,PROXY',
            '*.com', 'public.github.io', 'public.pages.dev',
        }
        result = build.filter_sites(candidates, {'cn', 'qq.com'},
                                    {'relay.provider.com'}, {'ads.example.net'})
        self.assertEqual(result, {'sample.com'})

    def test_ai_conflict_stops_publication(self):
        for base, ai in [({'cn'}, {'relay.example.cn'}), ({'sub.ai.com'}, {'ai.com'})]:
            with self.assertRaises(ValueError):
                build.filter_sites(set(), base, ai, set())

    def test_apple_precedes_cn_only(self):
        apple = {'icloud.com.cn', 'apple.com.cn', 'apple.cn'}
        self.assertEqual(build.filter_sites({'example.net'}, {'cn'}, apple, set()), {'example.net'})
        for base, ai in [({'cn', 'com.cn'}, {'icloud.com.cn'}),
                         ({'cn', 'com.cn'}, {'apple.com.cn'}),
                         ({'cn', 'apple.cn'}, {'apple.cn'}),
                         ({'cn'}, {'sample.apple.cn'}),
                         ({'cn', 'icloud.com.cn'}, {'icloud.com.cn'}),
                         ({'cn'}, {'icloud.com.cn', 'other.cn'}),
                         ({'cn', 'sub.icloud.com.cn'}, {'icloud.com.cn'})]:
            with self.subTest(base=base, ai=ai), self.assertRaises(ValueError):
                build.filter_sites(set(), base, ai, set())

    def test_openai_suffix_covers_api(self):
        rules = ['[Rule]', 'DOMAIN,guzzoni.apple.com,PROXY',
                 'DOMAIN,apple-relay.apple.com,PROXY', 'DOMAIN-SUFFIX,chatgpt.com,PROXY']
        rules.extend(f'DOMAIN,node{i}.example.com,PROXY' for i in range(30))
        module = '\n'.join(rules + ['DOMAIN-SUFFIX,openai.com,{{{固定出口}}}'])
        self.assertIn('openai.com', build.ai_routes(module))
        exact = module.replace('DOMAIN-SUFFIX,openai.com', 'DOMAIN,openai.com')
        with self.assertRaises(ValueError):
            build.ai_routes(exact)
        self.assertIn('api.openai.com', build.ai_routes(exact + '\nDOMAIN,api.openai.com,PROXY'))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            build.ai_routes('[Rule]\nDOMAIN,api.openai.com,PROXY')
        with self.assertRaises(ValueError):
            build.ai_routes('[Rule]\nDOMAIN-KEYWORD,openai,PROXY')
        old = {str(i) for i in range(2000)}
        with self.assertRaises(ValueError):
            build.verify_change(old, set())
        with self.assertRaises(ValueError):
            build.verify_change(old, {str(i) for i in range(1500)})
        build.verify_change(old, old | {'new'})

    def test_module(self):
        lines = [s for s in build.OUT.read_text().splitlines() if s and not s.startswith('#')]
        self.assertEqual(lines[0], '[Rule]')
        self.assertEqual(lines[-1], 'GEOIP,CN,DIRECT,no-resolve')
        domains = set()
        for line in lines[1:-1]:
            kind, host, policy = line.split(',')
            self.assertEqual((kind, policy), ('DOMAIN-SUFFIX', 'DIRECT'))
            self.assertTrue(build.valid(host) or host in build.TLD)
            self.assertNotIn(host, domains)
            domains.add(host)
        for host in ['www.12306.cn', 'wx.qq.com', 'api.bilibili.com', 'www.taobao.com']:
            self.assertTrue(build.parents(host) & domains)
        for host in ['github.com', 'guzzoni.apple.com', 'api.openai.com', 'apple-relay.apple.com',
                     'apple-relay.cloudflare.com', 'chatgpt.com', 'api.chatgpt.com', 'fakeqq.com']:
            self.assertFalse(build.parents(host) & domains)


if __name__ == '__main__':
    unittest.main()


class SupplementTests(unittest.TestCase):
    def test_suffix_format(self):
        for prefix in ('+.', '.', 'DOMAIN-SUFFIX,'):
            data = '\n'.join([prefix + 'ok.com', 'literal.net', prefix + 'cn',
                              prefix + 'bad.com,PROXY', prefix + '*.bad.com'])
            self.assertEqual(build.suffixes(data, prefix), {'ok.com'})

    def test_source_quorum_and_proxy_veto(self):
        all_sites = {'ok.com', 'one.org', 'reviewed.net', 'conflict.com',
                     'sub.proxy.com', 'notdirect.com', 'nodns.net'}
        feeds = dict(meta=all_sites, acl=set(), china=all_sites-{'one.org', 'reviewed.net'},
                     direct=all_sites-{'notdirect.com'}, proxy={'proxy.com','api.conflict.com'})
        self.assertEqual(build.corroborated(all_sites-{'nodns.net'}, feeds, {'reviewed.net'}),
                         {'ok.com', 'reviewed.net'})

    def test_ai_guard(self):
        for host in ['apple.com', 'mask-api.icloud.com', 'guzzoni.apple.com',
                     'apple-relay.cloudflare.com', 'chatgpt.livekit.cloud',
                     'api.openai.com', 'oaistatic.com', 'oaiusercontent.com',
                     'auth0.com', 'workos.com', 'statsig.com', 'fastly-edge.com']:
            with self.subTest(host=host), self.assertRaises(ValueError):
                build.check_ai({host}, set())
        current = {s.split(',')[1] for s in build.OUT.read_text().splitlines()
                   if s.startswith('DOMAIN-SUFFIX,')}
        build.check_ai(current, set())
