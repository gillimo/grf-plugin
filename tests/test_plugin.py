import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/'plugins/grf'
RUNTIME=PLUGIN/'skills/grf-build/assets/runtime'
class PluginTests(unittest.TestCase):
    def test_distribution_integrity_and_entrypoints(self):
        manifest=json.loads((PLUGIN/'plugin.json').read_text())
        self.assertEqual(manifest['name'],'grf')
        self.assertNotIn('hooks',manifest['extensions']['com.openai'])
        marketplace=json.loads((ROOT/'.agents/plugins/marketplace.json').read_text())
        self.assertEqual((ROOT/marketplace['plugins'][0]['source']['path']).resolve(),PLUGIN)
        self.assertTrue((PLUGIN/'skills/grf-build/SKILL.md').read_text().startswith('---\nname: grf-build\n'))
        for name,expected in json.loads((RUNTIME/'MANIFEST.json').read_text())['files'].items():
            self.assertEqual(hashlib.sha256((RUNTIME/name).read_bytes()).hexdigest(),expected,name)
    def test_bundled_runtime_lifecycle_and_evidence_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            project=Path(directory)/'app'
            result=subprocess.run([sys.executable,str(RUNTIME/'grf_starter.py'),'init',str(project),'--intent','Verify temperature conversion behavior'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            def run(*args,expected=0):
                output=subprocess.run([sys.executable,'grf.py',*args],cwd=project,capture_output=True,text=True)
                self.assertEqual(output.returncode,expected,output.stdout+output.stderr)
                return json.loads(output.stdout) if output.returncode==0 else output
            run('session','sign-in','--task','Implement and verify temperature conversion')
            run('check',expected=1)
            (project/'evidence.txt').write_text('Initial incomplete artifact\n')
            run('session','complete','--evidence','evidence.txt','--summary','Attempt completion while acceptance is failing',expected=1)
            run('session','resume')
            (project/'temperature.py').write_text('def fahrenheit(celsius):\n    return celsius * 9 / 5 + 32\n')
            (project/'checks/acceptance.py').write_text('import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[1]))\nfrom temperature import fahrenheit\nassert fahrenheit(0) == 32\nassert fahrenheit(100) == 212\nassert fahrenheit(-40) == -40\nprint("PASS: three temperature cases")\n')
            report=run('check')
            self.assertEqual(report['result'],'PASS')
            self.assertEqual(report['executed'],1)
            (project/'evidence.txt').write_text('Verified outputs: 0 C = 32 F; 100 C = 212 F; -40 C = -40 F\n')
            run('session','complete','--evidence','evidence.txt','--summary','Verified freezing, boiling, and minus forty conversion')
            original=(project/'evidence.txt').read_bytes()
            (project/'evidence.txt').write_text('Changed after completion\n')
            run('session','sign-out',expected=1)
            (project/'evidence.txt').write_bytes(original)
            run('session','sign-out')
            self.assertEqual(run('session','status')['status'],'signed-out')
if __name__=='__main__': unittest.main()
