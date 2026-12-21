from pathlib import Path
import json, re
from build_standalone import BASE, render
def paths(obj, prefix=''):
    out = {prefix: type(obj).__name__}
    if isinstance(obj, dict):
        for k, v in obj.items(): out.update(paths(v, prefix + '/' + k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj): out.update(paths(v, prefix + '/' + str(i)))
    return out
def check():
    doc = (BASE/'风格分析和克隆系统-独立运行版.md').read_text(encoding='utf8')
    assert doc == render(), 'Standalone release is stale'
    templates = list((BASE/'templates').glob('*.json'))
    for p in templates: json.loads(p.read_text(encoding='utf8'))
    zh = json.loads((BASE/'templates/生成提示词.json').read_text(encoding='utf8'))
    en = json.loads((BASE/'templates/英文生成提示词.json').read_text(encoding='utf8'))
    assert paths(zh) == paths(en), 'Language template structure differs'
    en['metadata']['language'] = 'zh-CN'
    assert zh == en, 'Blank bilingual templates differ outside language'
    assert zh['metadata']['artifact_status'] == 'draft'
    assert zh['metadata']['prompt_kind'] == 'reusable_master'
    assert 'subject' in zh and 'slots' in zh
    profile = json.loads((BASE/'templates/风格档案.json').read_text(encoding='utf8'))
    assert [x['id'] for x in profile['modules']] == [f'{i:02}' for i in range(1,14)]
    assert all(x['status']=='pending' for x in profile['modules'])
    for p in list(BASE.rglob('*.md')) + [BASE.parent/'README.md']:
        text = p.read_text(encoding='utf8')
        for href in re.findall(r'\]\(([^)]+)\)', text):
            if href.startswith(('./','../')):
                assert (p.parent/href.split('#')[0]).exists(), (p,href)
        for raw in re.findall(r'```json\n(.*?)\n```',text,re.S): json.loads(raw)
    for name in ['中文 JSON','英文 JSON','中文简易提示词','中文完整自然语言提示词']:
        assert name in doc
    assert '启动风格分析和克隆系统' in doc
    assert '{{slot_name}}' in doc
    print('PASS: standalone parity, JSON syntax, bilingual template parity, 13 modules, links and four-output entrances.')
    print('Scope: document and blank-template checks only. No image fidelity or live memory test performed.')
if __name__ == '__main__':
    check()
    from check_vscf import check as check_vscf
    check_vscf()
