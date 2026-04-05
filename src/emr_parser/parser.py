from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from ..rule_engine.models import MedicalCode

@dataclass
class CaseData:
    """病例数据"""
    patient_id: str = ''
    primary_diagnosis: Optional[MedicalCode] = None
    secondary_diagnoses: List[MedicalCode] = field(default_factory=list)
    operations: List[MedicalCode] = field(default_factory=list)
    age: int = 0
    gender: str = ''  # 'M' or 'F'

    def validate(self) -> List[str]:
        errors = []
        if not self.primary_diagnosis:
            errors.append('主要诊断不能为空')
        elif not self.primary_diagnosis.code:
            errors.append('主要诊断编码不能为空')
        return errors

class EMRParser:
    """病历数据解析器"""

    @staticmethod
    def parse_dict(data: Dict[str, Any]) -> CaseData:
        """从字典解析病例数据"""
        case = CaseData()

        case.patient_id = str(data.get('patient_id', ''))
        case.age = int(data.get('age', 0))
        case.gender = str(data.get('gender', '')).upper()

        # 解析主要诊断
        prim = data.get('primary_diagnosis', {})
        if isinstance(prim, dict):
            case.primary_diagnosis = MedicalCode(
                code=prim.get('code', ''),
                name=prim.get('name', ''),
                type='diagnosis',
                is_primary=True
            )
        elif isinstance(prim, str):
            case.primary_diagnosis = MedicalCode(
                code=prim,
                name='',
                type='diagnosis',
                is_primary=True
            )

        # 解析次要诊断
        secondary = data.get('secondary_diagnoses', [])
        if isinstance(secondary, str):
            secondary = [s.strip() for s in secondary.split(';') if s.strip()]
        for item in secondary:
            if isinstance(item, dict):
                case.secondary_diagnoses.append(MedicalCode(
                    code=item.get('code', ''),
                    name=item.get('name', ''),
                    type='diagnosis',
                    is_primary=False
                ))
            elif isinstance(item, str):
                case.secondary_diagnoses.append(MedicalCode(
                    code=item,
                    name='',
                    type='diagnosis',
                    is_primary=False
                ))

        # 解析手术操作
        operations = data.get('operations', [])
        if isinstance(operations, str):
            operations = [s.strip() for s in operations.split(';') if s.strip()]
        for item in operations:
            if isinstance(item, dict):
                case.operations.append(MedicalCode(
                    code=item.get('code', ''),
                    name=item.get('name', ''),
                    type='operation',
                    is_primary=False
                ))
            elif isinstance(item, str):
                case.operations.append(MedicalCode(
                    code=item,
                    name='',
                    type='operation',
                    is_primary=False
                ))

        return case

    @staticmethod
    def parse_cli_args(args: Dict[str, Any]) -> CaseData:
        """从CLI参数解析病例数据"""
        case = CaseData()

        prim_code = args.get('diagnosis', '')
        if prim_code:
            case.primary_diagnosis = MedicalCode(
                code=prim_code,
                name=args.get('diagnosis_name', ''),
                type='diagnosis',
                is_primary=True
            )

        secondary = args.get('secondary', '')
        if secondary:
            for code in secondary.split(','):
                code = code.strip()
                if code:
                    case.secondary_diagnoses.append(MedicalCode(
                        code=code,
                        name='',
                        type='diagnosis',
                        is_primary=False
                    ))

        operations = args.get('operation', '')
        if operations:
            for code in operations.split(','):
                code = code.strip()
                if code:
                    case.operations.append(MedicalCode(
                        code=code,
                        name='',
                        type='operation',
                        is_primary=False
                    ))

        return case