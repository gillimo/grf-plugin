import hashlib,json,re,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/'plugins/grf'
def package():
    m=json.loads((PLUGIN/'plugin.json').read_text(encoding='utf-8'))
    assert m['name']=='grf' and re.fullmatch(r'\d+\.\d+\.\d+',m['version'])
    i=m['extensions']['com.openai']['interface']
    assert len(i['shortDescription'])<=30
    for field in ('websiteURL','supportURL','privacyPolicyURL','termsOfServiceURL'):
        assert i[field].startswith('https://github.com/gillimo/grf-plugin')
    for field in ('logo','composerIcon'):
        icon=PLUGIN/i[field]
        assert icon.is_file() and icon.stat().st_size<=5*1024*1024
        svg=ET.parse(icon).getroot()
        assert svg.tag=='{http://www.w3.org/2000/svg}svg'
        assert int(svg.attrib['width'])==int(svg.attrib['height'])>=48
    runtime=PLUGIN/'skills/grf-build/assets/runtime'
    for name,expected in json.loads((runtime/'MANIFEST.json').read_text())['files'].items():
        assert Path(name).name==name
        assert hashlib.sha256((runtime/name).read_bytes()).hexdigest()==expected,name
    dist=ROOT/'dist'
    dist.mkdir(exist_ok=True)
    out=dist/('grf-'+m['version']+'.zip')
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PLUGIN.rglob('*')):
            assert not path.is_symlink() and path.name not in ('credentials','.grf','.git')
            if not path.is_file() or '__pycache__' in path.parts or path.suffix=='.pyc': continue
            info=zipfile.ZipInfo(path.relative_to(PLUGIN).as_posix(),date_time=(2026,11,11,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            archive.writestr(info,path.read_bytes())
    digest=hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_suffix('.zip.sha256').write_bytes((digest+'  '+out.name+'\n').encode('utf-8'))
    print(out, '\nSHA256',digest)
if __name__=='__main__': package()
