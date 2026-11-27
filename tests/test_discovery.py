import json,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DiscoveryTests(unittest.TestCase):
    def test_listing_limits_and_scope(self):
        m=json.loads((ROOT/'plugins/grf/plugin.json').read_text())
        i=m['extensions']['com.openai']['interface']
        for key,n in [('displayName',30),('shortDescription',30),('longDescription',4000),('developerName',80)]:
            self.assertTrue(0<len(i[key])<=n,key)
        self.assertLessEqual(len(i['capabilities']),20)
        self.assertTrue(all(0<len(v)<=120 and '\n' not in v for v in i['capabilities']))
        self.assertLessEqual(len(i['defaultPrompt']),3)
        self.assertEqual(len(set(i['defaultPrompt'])),len(i['defaultPrompt']))
        self.assertTrue(all(0<len(v)<=128 and '@' not in v for v in i['defaultPrompt']))
        self.assertIn('cooperative runner',i['longDescription'])
        self.assertIn('Python 3.11+',i['longDescription'])
        self.assertNotIn('mcpServers',m)
        self.assertFalse((ROOT/'plugins/grf/mcp.json').exists())
    def test_golden_set_structure(self):
        rows=json.loads((ROOT/'evals/discovery.json').read_text())
        self.assertEqual(len(rows),26)
        self.assertEqual(len({r['id'] for r in rows}),len(rows))
        self.assertEqual(len({r['prompt'] for r in rows}),len(rows))
        self.assertEqual({r['split'] for r in rows},{'direct','indirect','negative','boundary'})
        self.assertTrue(all(r['expected']=='no_match' for r in rows if r['split']=='negative'))
        self.assertTrue(all('grf' not in r['prompt'].lower() and 'runtime forge' not in r['prompt'].lower() for r in rows if r['split']=='indirect'))
        local=ROOT/'evals/holdout.local.json'
        if local.exists():
            held=json.loads(local.read_text())
            self.assertEqual(len(held),8)
            self.assertTrue(all(r['split']=='holdout' for r in held))
            self.assertFalse({r['prompt'] for r in held}&{r['prompt'] for r in rows})
