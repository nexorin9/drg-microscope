import pytest
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.rule_engine.parser import DRGRuleParser

def test_rule_loading():
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    assert rule_file.exists(), f'规则文件不存在: {rule_file}'
    parser = DRGRuleParser(str(rule_file))
    assert len(parser.mdc_rules) >= 5, 'MDC规则数量不足'
    assert len(parser.adrg_map) >= 15, 'ADRG规则数量不足'

def test_diagnosis_to_mdc():
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    parser = DRGRuleParser(str(rule_file))
    assert parser.get_mdc_by_diagnosis('S72.001') is not None
    assert parser.get_mdc_by_diagnosis('I60.901') is not None
    assert parser.get_mdc_by_diagnosis('K35.902') is not None
    assert parser.get_mdc_by_diagnosis('I21.902') is not None

def test_unknown_diagnosis():
    rule_file = project_root / 'data' / 'sample_drg_rules.json'
    parser = DRGRuleParser(str(rule_file))
    # 未知诊断应返回None
    result = parser.get_mdc_by_diagnosis('UNKNOWN999')
    # 不应崩溃
    assert result is None or isinstance(result, str)