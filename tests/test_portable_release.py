"""Distribution and routing boundaries for the portable release."""
import hashlib,json,re,subprocess,sys,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'plugins/grf'

class PortableRelease(unittest.TestCase):
    def test_onboarding_and_cross_skill_routes_resolve(self):
        manifest=json.loads((PACKAGE/'plugin.json').read_text())
        settings=manifest['extensions']['com.openai']
        self.assertNotEqual(settings.get('requires_local_executor'),True)
        onboarding=(PACKAGE/settings['onboardingSkill']).resolve()
        self.assertTrue(onboarding.is_relative_to(PACKAGE.resolve()))
        self.assertTrue(onboarding.is_file())
        skills={}
        for file in (PACKAGE/'skills').glob('*/SKILL.md'):
            text=file.read_text();skills[re.search(r'^name: (.+)$',text,re.M)[1]]=text
        self.assertEqual(set(skills),{'grf-build','grf-markdown-workflows','grf-chat-continuity'})
        for name in ('grf-markdown-workflows','grf-chat-continuity'):
            self.assertIn('grf-build',skills[name])
            self.assertNotIn('grf-project-acceptance',skills[name])
        self.assertIn('only for an actual local software project',skills['grf-build'])

    def test_portable_references_and_discovery_carriers_are_complete(self):
        for name in ('grf-markdown','grf-chat-continuity'):
            directory=PACKAGE/'skills'/name
            self.assertEqual((directory/'SKILL.md').read_bytes(),(directory/'SKILL.grf').read_bytes())
        file=PACKAGE/'skills/grf-markdown/SKILL.md'
        for reference in re.findall(r'\]\((references/[^)]+)\)',file.read_text()):
            self.assertTrue((file.parent/reference).is_file(),reference)
        text=file.read_text()
        self.assertIn('NOT RUN',text)
        self.assertIn('do not answer with only setup advice',text)

    def test_actual_submission_archive_contains_current_bytes_without_private_state(self):
        result=subprocess.run([sys.executable,str(ROOT/'scripts/package_plugin.py')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        manifest=json.loads((PACKAGE/'plugin.json').read_text())
        archive=ROOT/'dist'/('grf-'+manifest['version']+'.zip')
        expected={p.relative_to(PACKAGE).as_posix():p.read_bytes() for p in PACKAGE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
        with zipfile.ZipFile(archive) as z:
            self.assertEqual(set(z.namelist()),set(expected))
            for name,content in expected.items():self.assertEqual(z.read(name),content,name)
            self.assertFalse(any(part in {'.env','.git','.grf','credentials'} for name in z.namelist() for part in Path(name).parts))
        digest=hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(archive.with_suffix('.zip.sha256').read_text().split()[0],digest)

if __name__=='__main__':unittest.main()
