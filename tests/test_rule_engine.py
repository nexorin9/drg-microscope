import pytest
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.rule_engine import DRGEngine
from src.rule_engine.models import MedicalCode

@pytest.fixture
def engine():
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    return DRGEngine(str(rule_file))

def test_hip_replacement(engine):
    """测试髋关节置换病例"""
    diagnosis = MedicalCode('S72.001', '股骨颈骨折', 'diagnosis', True)
    operations = [
        MedicalCode('00.7', '髋关节植入物', 'operation', False),
        MedicalCode('81.51', '全髋关节置换', 'operation', False)
    ]
    result = engine.group(diagnosis, operations)
    assert result.primary_group is not None
    assert result.primary_group.drg_code.code == 'IF35'
    assert result.primary_group.drg_code.name == '髋关节置换术'
    assert result.primary_group.drg_code.weight == 4.5

def test_femur_surgery(engine):
    """测试股骨手术病例"""
    diagnosis = MedicalCode('S72.301', '股骨干骨折', 'diagnosis', True)
    operations = [
        MedicalCode('79.15', '股骨骨折切开复位', 'operation', False)
    ]
    result = engine.group(diagnosis, operations)
    assert result.primary_group is not None
    assert result.primary_group.drg_code.code == 'IF34'

def test_brain_hemorrhage(engine):
    """测试脑出血病例"""
    diagnosis = MedicalCode('I60.901', '脑出血（非创伤性）', 'diagnosis', True)
    operations = [
        MedicalCode('38.12', '脑内血肿清除术', 'operation', False),
        MedicalCode('39.72', '脑室引流', 'operation', False)
    ]
    result = engine.group(diagnosis, operations)
    assert result.primary_group is not None
    assert result.primary_group.drg_code.code == 'AB1'

def test_appendectomy(engine):
    """测试阑尾切除病例"""
    diagnosis = MedicalCode('K35.902', '急性阑尾炎伴穿孔', 'diagnosis', True)
    operations = [
        MedicalCode('47.01', '腹腔镜阑尾切除术', 'operation', False)
    ]
    result = engine.group(diagnosis, operations)
    assert result.primary_group is not None
    assert result.primary_group.drg_code.code == 'GD1'

def test_no_matching_diagnosis(engine):
    """测试无法匹配诊断的边界情况"""
    diagnosis = MedicalCode('Z99.900', '随访检查', 'diagnosis', True)
    operations = []
    result = engine.group(diagnosis, operations)
    assert result.primary_group is None
    assert len(result.not_matched_rules) > 0

def test_no_operations(engine):
    """测试无手术操作的病例（应有风险提示）"""
    diagnosis = MedicalCode('J18.901', '肺炎', 'diagnosis', True)
    operations = []
    result = engine.group(diagnosis, operations)
    assert result.primary_group is not None
    assert 'RU1' in result.primary_group.drg_code.code or result.alternative_groups is not None