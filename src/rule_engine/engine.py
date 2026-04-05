from typing import List, Optional
from .models import (
    MedicalCode, GroupingResult, DRGGroup, DRGCode, ADRGRule
)
from .parser import DRGRuleParser

class DRGEngine:
    """DRG分组引擎：匹配医疗编码到DRG分组"""

    def __init__(self, rule_file: str):
        self.parser = DRGRuleParser(rule_file)
        self.drg_db = self._load_drg_db()

    def _load_drg_db(self) -> dict:
        """加载DRG分组数据库（代码->名称/权重映射）"""
        return {
            'IF35': {'name': '髋关节置换术', 'weight': 4.5},
            'IF34': {'name': '股骨手术', 'weight': 3.2},
            'IF39': {'name': '膝关节手术', 'weight': 3.0},
            'AB1': {'name': '脑出血或脑缺血', 'weight': 3.8},
            'BB1': {'name': '颅内肿瘤切除术', 'weight': 5.2},
            'GD1': {'name': '阑尾切除术', 'weight': 2.8},
            'GK1': {'name': '胆道手术', 'weight': 3.1},
            'FJ1': {'name': '冠脉支架植入术', 'weight': 4.0},
            'ikus': {'name': '心律失常', 'weight': 2.5},
            'EJ1': {'name': '呼吸系统手术', 'weight': 2.6},
            'RU1': {'name': '肺炎', 'weight': 1.8},
        }

    def group(self, diagnosis: MedicalCode, operations: List[MedicalCode],
              secondary_diagnoses: List[MedicalCode] = None) -> GroupingResult:
        """
        执行 DRG 分组

        Args:
            diagnosis: 主要诊断
            operations: 手术/操作列表
            secondary_diagnoses: 次要诊断列表

        Returns:
            GroupingResult
        """
        if secondary_diagnoses is None:
            secondary_diagnoses = []

        all_codes = [diagnosis] + operations + secondary_diagnoses
        op_codes = set(c.code for c in operations)

        # Step 1: 找到对应MDC
        mdc_code = self.parser.get_mdc_by_diagnosis(diagnosis.code)
        if not mdc_code:
            return GroupingResult(
                primary_group=None,
                alternative_groups=[],
                not_matched_rules=['无法找到对应MDC，主要诊断编码可能不在DRG覆盖范围'],
                risk_flags=['主要诊断编码异常']
            )

        mdc = self.parser.mdc_rules.get(mdc_code)
        if not mdc:
            return GroupingResult(
                primary_group=None,
                alternative_groups=[],
                not_matched_rules=[f'MDC {mdc_code} 未找到规则'],
                risk_flags=['MDC规则缺失']
            )

        # Step 2: 匹配ADRG
        matched_adrgs = []
        not_matched = []
        for adrg in mdc.adrg_rules:
            # 检查排除编码
            has_exclude = any(c.code in adrg.exclude_codes for c in all_codes)
            if has_exclude:
                not_matched.append(f'{adrg.adrg_name}（存在排除编码）')
                continue

            # 检查包含编码（支持前缀匹配，如 '79.1501' 匹配 '79.15'）
            # 空 included_codes 表示内科非手术组，始终匹配（基于诊断即可入组）
            if not adrg.included_codes:
                matched_adrgs.append((adrg, []))
            else:
                matched_ops = []
                for op in operations:
                    for included in adrg.included_codes:
                        if op.code == included or op.code.startswith(included + '.'):
                            matched_ops.append(op)
                            break
                if matched_ops:
                    matched_adrgs.append((adrg, matched_ops))

        if not matched_adrgs:
            return GroupingResult(
                primary_group=None,
                alternative_groups=[],
                not_matched_rules=[f'MDC {mdc.mdc_name} 下未匹配到任何ADRG'] + not_matched,
                risk_flags=['无匹配的手术/操作', '可能因诊断与操作不匹配']
            )

        # Step 3: 选择主ADRG（匹配操作最多的优先）
        best_adrg, best_ops = max(matched_adrgs, key=lambda x: len(x[1]))
        drg_info = self.drg_db.get(best_adrg.adrg_code, {'name': best_adrg.adrg_name, 'weight': 1.0})

        primary_group = DRGGroup(
            drg_code=DRGCode(
                code=best_adrg.adrg_code,
                name=drg_info['name'],
                weight=drg_info['weight']
            ),
            mdc_code=mdc_code,
            mdc_name=mdc.mdc_name,
            adrg_code=best_adrg.adrg_code,
            adrg_name=best_adrg.adrg_name,
            grouping_path=[
                f'主要诊断 {diagnosis.code} {diagnosis.name}',
                f'匹配MDC: {mdc.mdc_name}',
                f'匹配手术: {", ".join(c.code for c in best_ops)}',
                f'ADRG: {best_adrg.adrg_name}',
                f'DRG: {drg_info["name"]}'
            ],
            matched_codes=[diagnosis] + best_ops,
            reasoning=''
        )

        # Step 4: 构建相邻组列表（同一MDC下其他ADRG）
        # 注意：跳过 primary（best_adrg），而非只跳过 matched_adrgs[0]
        alternative_groups = []
        for adrg, ops in matched_adrgs:
            if adrg == best_adrg:
                continue  # 跳过主分组
            info = self.drg_db.get(adrg.adrg_code, {'name': adrg.adrg_name, 'weight': 1.0})
            alt = DRGGroup(
                drg_code=DRGCode(adrg.adrg_code, info['name'], info['weight']),
                mdc_code=mdc_code,
                mdc_name=mdc.mdc_name,
                adrg_code=adrg.adrg_code,
                adrg_name=adrg.adrg_name,
                grouping_path=[f'备选: {adrg.adrg_name}（{adrg.adrg_code}）'],
                matched_codes=[diagnosis] + ops if ops else [],  # 包含实际匹配的操作
                reasoning=''
            )
            alternative_groups.append(alt)

        return GroupingResult(
            primary_group=primary_group,
            alternative_groups=alternative_groups,
            not_matched_rules=not_matched,
            risk_flags=[]
        )