#!/usr/bin/env python3
"""DRG分组放大镜 - CLI 入口"""

import argparse
import json
import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.rule_engine import DRGEngine
from src.emr_parser import EMRParser, CSVReader
from src.llm_explainer import DRGExplainer

def main():
    parser = argparse.ArgumentParser(
        description='DRG分组放大镜 - 分组依据解释工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python -m src.cli.main --diagnosis S72.001 --operation 00.7,81.51
  python -m src.cli.main --diagnosis S72.001 --secondary M80.001 --operation 00.7
  python -m src.cli.main --file data/sample_cases.csv --output result.json
  python -m src.cli.main --diagnosis S72.001 --operation 00.7 --use-llm
''')
    parser.add_argument('--diagnosis', '-d', help='主要诊断编码（ICD-10）')
    parser.add_argument('--diagnosis-name', help='主要诊断名称（可选）')
    parser.add_argument('--secondary', '-s', help='次要诊断编码，多个用逗号分隔')
    parser.add_argument('--operation', '-o', help='手术/操作编码（ICD-9-CM-3），多个用逗号分隔')
    parser.add_argument('--file', '-f', help='CSV文件路径（批量处理）')
    parser.add_argument('--output', help='输出JSON文件路径')
    parser.add_argument('--use-llm', action='store_true', help='启用LLM解释润色')

    args = parser.parse_args()

    # 确定规则文件路径
    rule_file = os.getenv('DRG_RULE_FILE', 'data/sample_drg_rules.json')
    if not os.path.isabs(rule_file):
        rule_file = project_root / rule_file

    engine = DRGEngine(str(rule_file))
    explainer = DRGExplainer()

    results = []

    if args.file:
        # 批量CSV处理
        csv_path = project_root / args.file
        csv_reader = CSVReader(str(csv_path))
        cases = csv_reader.read()
        for case in cases:
            errors = case.validate()
            if errors:
                results.append({'patient_id': case.patient_id, 'error': '; '.join(errors)})
                continue
            result = engine.group(case.primary_diagnosis, case.operations, case.secondary_diagnoses)
            explanation = explainer.explain(result, use_llm=args.use_llm)
            results.append({
                'patient_id': case.patient_id,
                'primary_diagnosis': case.primary_diagnosis.code,
                'result': result.to_dict(),
                'explanation': explanation
            })
    elif args.diagnosis:
        # 单例处理
        emr_parser = EMRParser()
        case = emr_parser.parse_cli_args(vars(args))
        errors = case.validate()
        if errors:
            print('错误：' + '; '.join(errors), file=sys.stderr)
            sys.exit(1)
        result = engine.group(case.primary_diagnosis, case.operations, case.secondary_diagnoses)
        explanation = explainer.explain(result, use_llm=args.use_llm)
        results.append({
            'primary_diagnosis': case.primary_diagnosis.code,
            'result': result.to_dict(),
            'explanation': explanation
        })
    else:
        parser.print_help()
        sys.exit(1)

    output = {'results': results}

    if args.output:
        out_path = project_root / args.output
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f'结果已保存到: {out_path}')
    else:
        print(json.dumps(output, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()