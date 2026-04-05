import pytest
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.emr_parser import EMRParser, CaseData
from src.rule_engine.models import MedicalCode

def test_parse_dict():
    data = {
        'patient_id': 'P001',
        'primary_diagnosis': {'code': 'S72.001', 'name': '股骨颈骨折'},
        'secondary_diagnoses': [{'code': 'M80.001', 'name': '骨质疏松'}],
        'operations': [{'code': '81.51', 'name': '全髋关节置换'}],
        'age': 68,
        'gender': 'F'
    }
    case = EMRParser.parse_dict(data)
    assert case.patient_id == 'P001'
    assert case.primary_diagnosis.code == 'S72.001'
    assert case.primary_diagnosis.name == '股骨颈骨折'
    assert len(case.secondary_diagnoses) == 1
    assert len(case.operations) == 1
    assert case.age == 68
    assert case.gender == 'F'

def test_parse_string_codes():
    """测试字符串编码输入"""
    data = {
        'primary_diagnosis': 'S72.001',
        'secondary_diagnoses': 'M80.001;M81.002',
        'operations': '00.7;81.51'
    }
    case = EMRParser.parse_dict(data)
    assert case.primary_diagnosis.code == 'S72.001'
    assert len(case.secondary_diagnoses) == 2
    assert len(case.operations) == 2

def test_validate():
    case = CaseData()
    errors = case.validate()
    assert '主要诊断不能为空' in errors

    case.primary_diagnosis = MedicalCode('S72.001', '', 'diagnosis', True)
    errors = case.validate()
    assert len(errors) == 0

def test_parse_cli_args():
    args = {
        'diagnosis': 'S72.001',
        'diagnosis_name': '股骨颈骨折',
        'secondary': 'M80.001,M81.002',
        'operation': '00.7,81.51'
    }
    case = EMRParser.parse_cli_args(args)
    assert case.primary_diagnosis.code == 'S72.001'
    assert len(case.secondary_diagnoses) == 2
    assert len(case.operations) == 2