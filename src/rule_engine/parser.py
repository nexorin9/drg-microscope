import json
import os
from typing import Dict, List, Optional, Tuple
from .models import MedicalCode, ADRGRule, MDCRule


class DRGRuleParser:
    """解析 CHS-DRG 规则文件，构建规则树"""

    def __init__(self, rule_file: str):
        self.rule_file = rule_file
        self.mdc_rules: Dict[str, MDCRule] = {}
        self.adrg_map: Dict[str, ADRGRule] = {}  # adrg_code -> ADRGRule
        self.diagnosis_to_mdc: Dict[str, str] = {}  # 诊断编码前缀 -> MDC
        self._load_rules()

    def _load_rules(self):
        if not os.path.exists(self.rule_file):
            self._create_sample_rules()
            return
        with open(self.rule_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for mdc_item in data.get('mdcs', []):
            mdc = MDCRule(
                mdc_code=mdc_item['code'],
                mdc_name=mdc_item['name'],
                primary_diagnosis_range=mdc_item.get('diagnosis_prefixes', [])
            )
            for adrg_item in mdc_item.get('adrgs', []):
                adrg = ADRGRule(
                    adrg_code=adrg_item['code'],
                    adrg_name=adrg_item['name'],
                    included_codes=adrg_item.get('included_codes', []),
                    required_codes=adrg_item.get('required_codes', []),
                    exclude_codes=adrg_item.get('exclude_codes', []),
                    subgroup_of=mdc_item['code']
                )
                for prefix in adrg_item.get('diagnosis_prefixes', []):
                    self.diagnosis_to_mdc[prefix] = mdc_item['code']
                self.adrg_map[adrg.adrg_code] = adrg
                mdc.adrg_rules.append(adrg)
            self.mdc_rules[mdc.mdc_code] = mdc
        for prefix in mdc.primary_diagnosis_range:
            self.diagnosis_to_mdc[prefix] = mdc.mdc_code

    def _create_sample_rules(self):
        """创建示例规则文件（当无规则文件时）"""
        sample = {
            'version': 'CHS-DRG 1.1 sample',
            'mdcs': [
                {
                    'code': 'MDC1',
                    'name': '神经系统疾病及功能障碍',
                    'diagnosis_prefixes': ['G', 'I6'],
                    'adrgs': [
                        {
                            'code': 'AB1',
                            'name': '脑出血或脑缺血',
                            'diagnosis_prefixes': ['G45', 'G46', 'I6'],
                            'included_codes': ['38.12', '39.72'],
                            'required_codes': [],
                            'exclude_codes': []
                        }
                    ]
                },
                {
                    'code': 'MDCF',
                    'name': '肌肉骨骼系统及结缔组织疾病',
                    'diagnosis_prefixes': ['S72', 'M80'],
                    'adrgs': [
                        {
                            'code': 'IF35',
                            'name': '髋关节置换术',
                            'diagnosis_prefixes': ['S72.0', 'S72.1'],
                            'included_codes': ['00.7', '81.51', '81.52'],
                            'required_codes': [],
                            'exclude_codes': ['54.51']
                        },
                        {
                            'code': 'IF34',
                            'name': '股骨手术',
                            'diagnosis_prefixes': ['S72.2', 'S72.3'],
                            'included_codes': ['79.15', '79.25', '79.35'],
                            'required_codes': [],
                            'exclude_codes': []
                        }
                    ]
                }
            ]
        }
        os.makedirs(os.path.dirname(self.rule_file), exist_ok=True)
        with open(self.rule_file, 'w', encoding='utf-8') as f:
            json.dump(sample, f, ensure_ascii=False, indent=2)
        self._load_rules()

    def get_mdc_by_diagnosis(self, diagnosis_code: str) -> Optional[str]:
        """根据诊断编码查找对应MDC"""
        for prefix, mdc in self.diagnosis_to_mdc.items():
            if diagnosis_code.startswith(prefix):
                return mdc
        return None

    def get_adrgs_by_mdc(self, mdc_code: str) -> List[ADRGRule]:
        mdc = self.mdc_rules.get(mdc_code)
        return mdc.adrg_rules if mdc else []