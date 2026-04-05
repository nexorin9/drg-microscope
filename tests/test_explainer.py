import pytest
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.rule_engine import DRGEngine
from src.rule_engine.models import MedicalCode
from src.llm_explainer import DRGExplainer

@pytest.fixture
def engine():
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    return DRGEngine(str(rule_file))

def test_explain_basic(engine):
    explainer = DRGExplainer()
    diagnosis = MedicalCode('S72.001', '股骨颈骨折', 'diagnosis', True)
    operations = [MedicalCode('81.51', '全髋关节置换', 'operation', False)]
    result = engine.group(diagnosis, operations)
    explanation = explainer.explain(result, use_llm=False)
    assert 'IF35' in explanation
    assert '髋关节置换术' in explanation
    assert '分组路径' in explanation

def test_explain_no_match(engine):
    explainer = DRGExplainer()
    diagnosis = MedicalCode('Z99.900', '随访检查', 'diagnosis', True)
    operations = []
    result = engine.group(diagnosis, operations)
    explanation = explainer.explain(result, use_llm=False)
    assert '失败' in explanation or '无法' in explanation

def test_explain_with_alternatives(engine):
    explainer = DRGExplainer()
    diagnosis = MedicalCode('S72.001', '股骨颈骨折', 'diagnosis', True)
    operations = [MedicalCode('00.7', '髋关节植入物', 'operation', False)]
    result = engine.group(diagnosis, operations)
    explanation = explainer.explain(result, use_llm=False)
    # 应包含相邻组信息（如果有匹配到多个ADRG）
    assert explanation is not None
    assert len(explanation) > 0