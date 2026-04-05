import pytest
import os
import sys
import json
import tempfile
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.emr_parser import CSVReader
from src.rule_engine import DRGEngine
from src.llm_explainer import DRGExplainer

def test_csv_reader():
    csv_file = project_root / 'data' / 'sample_cases.csv'
    reader = CSVReader(str(csv_file))
    cases = reader.read()
    assert len(cases) >= 5, f'CSV应至少包含5个病例，实际: {len(cases)}'
    assert cases[0].primary_diagnosis.code == 'S72.001'

def test_batch_grouping():
    csv_file = project_root / 'data' / 'sample_cases.csv'
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    reader = CSVReader(str(csv_file))
    engine = DRGEngine(str(rule_file))
    explainer = DRGExplainer()

    cases = reader.read()
    results = []
    for case in cases:
        errors = case.validate()
        if errors:
            continue
        result = engine.group(case.primary_diagnosis, case.operations, case.secondary_diagnoses)
        explanation = explainer.explain(result, use_llm=False)
        results.append({'patient_id': case.patient_id, 'group': result.primary_group.drg_code.code if result.primary_group else None, 'explanation': explanation[:50]})

    assert len(results) >= 5, f'应至少成功分组5个病例，实际: {len(results)}'

    # 输出到临时文件验证JSON结构
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump({'results': results}, f, ensure_ascii=False, indent=2)
        temp_path = f.name

    with open(temp_path, 'r', encoding='utf-8') as f:
        loaded = json.load(f)
    assert 'results' in loaded
    assert len(loaded['results']) >= 5
    os.unlink(temp_path)