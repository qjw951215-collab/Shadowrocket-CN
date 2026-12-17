import unittest
import build


class RoutingTests(unittest.TestCase):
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
