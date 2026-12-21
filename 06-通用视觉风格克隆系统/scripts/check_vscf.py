import json
from build_standalone import BASE

def resolve(obj, pointer):
    assert pointer.startswith('/'), pointer
    for part in pointer[1:].split('/'):
        key = part.replace('~1','/').replace('~0','~')
        obj = obj[int(key)] if isinstance(obj,list) else obj[key]
    return obj

def validate_mapping(mapping, prompt):
    ids = [f'{i:02}' for i in range(1,14)]
    assert sorted(x['vscf_id'] for x in mapping) == ids
    assert sorted(x['repository_id'] for x in mapping) == ids
    for row in mapping:
        assert row['prompt_paths']
        for path in row['prompt_paths']: resolve(prompt,path)
    return {x['vscf_id']:x['repository_id'] for x in mapping}

def check():
    load = lambda n: json.loads((BASE/'templates'/n).read_text(encoding='utf8'))
    mapping = load('VSCF字段映射.json')['mapping']
    prompt = load('生成提示词.json')
    pairs = validate_mapping(mapping,prompt)
    assert [pairs[x] for x in ['09','10','11']] == ['11','09','10']
    for template in ['生成提示词.json','英文生成提示词.json']:
        doc = load(template)
        coverage = doc['constraints']['module_coverage']
        assert [x['module_id'] for x in coverage] == [f'{i:02}' for i in range(1,14)]
        for x in coverage:
            row = next(r for r in mapping if r['repository_id']==x['module_id'])
            assert x['prompt_paths'] == row['prompt_paths']
            assert x['status']=='pending' and not x['rule_ids']
            for path in x['prompt_paths']: resolve(doc,path)
        assert doc['style']['regional_controls']==[]
        assert doc['narrative']['attention_hierarchy']==[]
        assert doc['narrative']['tension_relations']==[]
        assert doc['style']['scale_relationships'] is None
        assert doc['style']['finish_distribution'] is None
    checks = load('验收记录.json')['module_checks']
    assert [x['module_id'] for x in checks]==[f'{i:02}' for i in range(1,14)]
    assert all(x['status']=='unknown' and x['observed'] is None for x in checks)
    # Ensure invalid imports cannot silently pass these mapping checks.
    bad = json.loads(json.dumps(mapping))
    bad[0]['prompt_paths']=['/style/nonexistent']
    try: validate_mapping(bad,prompt)
    except KeyError: pass
    else: raise AssertionError('Missing path accepted')
    bad = json.loads(json.dumps(mapping))
    bad[0]['repository_id']='02'
    try: validate_mapping(bad,prompt)
    except AssertionError: pass
    else: raise AssertionError('Duplicate module accepted')
    print('PASS: VSCF mapping, bilingual paths, pending coverage, unknown reviews and rejected invalid mappings.')

if __name__=='__main__':check()
