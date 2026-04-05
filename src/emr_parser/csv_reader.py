import csv
import io
from typing import List, Iterator, Dict
from .parser import CaseData, EMRParser

class CSVReader:
    """从CSV文件读取病例数据"""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def read(self) -> List[CaseData]:
        cases = []
        with open(self.file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data = {
                    'patient_id': row.get('patient_id', ''),
                    'primary_diagnosis': {
                        'code': row.get('primary_diagnosis_code', ''),
                        'name': row.get('primary_diagnosis_name', '')
                    },
                    'secondary_diagnoses': self._parse_list(row.get('secondary_diagnoses', '')),
                    'operations': self._parse_list(row.get('operations', '')),
                    'age': row.get('age', 0),
                    'gender': row.get('gender', '')
                }
                case = EMRParser.parse_dict(data)
                cases.append(case)
        return cases

    def _parse_list(self, s: str) -> List[Dict]:
        if not s:
            return []
        result = []
        for item in s.split(';'):
            item = item.strip()
            if item:
                parts = item.split(':', 1)
                if len(parts) == 2:
                    result.append({'code': parts[0].strip(), 'name': parts[1].strip()})
                else:
                    result.append({'code': parts[0].strip(), 'name': ''})
        return result