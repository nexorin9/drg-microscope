import os
import time
from typing import Optional
from dotenv import load_dotenv
from ..rule_engine.models import GroupingResult, DRGGroup

load_dotenv()

class DRGExplainer:
    """DRG分组结果解释生成器"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY', '')
        self.model = os.getenv('LLM_MODEL', 'claude-sonnet-4-6-20250514')

    def explain(self, result: GroupingResult, use_llm: bool = True) -> str:
        """生成 DRG 分组解释文本"""
        if not result.primary_group:
            return self._explain_no_match(result)

        group = result.primary_group
        parts = []

        # 基础信息
        parts.append(f'【分组结果】{group.drg_code.code} {group.drg_code.name}')
        parts.append(f'权重/CMI：{group.drg_code.weight}')
        parts.append('')

        # 分组路径
        parts.append('【分组路径】')
        for step in group.grouping_path:
            parts.append(f'  → {step}')
        parts.append('')

        # 相邻组对比
        if result.alternative_groups:
            parts.append('【相邻组对比】')
            parts.append(f'本组 ({group.drg_code.code}) vs 以下备选组：')
            for alt in result.alternative_groups:
                diff_reason = self._compare_groups(group, alt)
                parts.append(f'  · {alt.drg_code.code} {alt.drg_code.name}：{diff_reason}')
            parts.append('')

        # 未满足规则
        if result.not_matched_rules:
            parts.append('【未满足的规则】')
            for rule in result.not_matched_rules:
                parts.append(f'  · {rule}')
            parts.append('')

        # 风险提示
        if result.risk_flags:
            parts.append('【风险提示】')
            for flag in result.risk_flags:
                parts.append(f'  ⚠ {flag}')
            parts.append('')

        # 建议
        suggestions = self._generate_suggestions(result)
        if suggestions:
            parts.append('【改进建议】')
            for sug in suggestions:
                parts.append(f'  · {sug}')
            parts.append('')

        text = '\n'.join(parts)

        # 若启用 LLM 且有 API key，用 LLM 润色
        if use_llm and self.api_key:
            return self._llm_polish(text, result)

        return text

    def _explain_no_match(self, result: GroupingResult) -> str:
        parts = ['【分组失败】无法找到匹配的DRG分组', '']
        if result.not_matched_rules:
            parts.append('原因：')
            for r in result.not_matched_rules:
                parts.append(f'  · {r}')
        if result.risk_flags:
            parts.append('')
            parts.append('风险提示：')
            for f in result.risk_flags:
                parts.append(f'  ⚠ {f}')
        return '\n'.join(parts)

    def _compare_groups(self, primary: DRGGroup, alt: DRGGroup) -> str:
        """对比两个组的差异"""
        prim_ops = set(c.code for c in primary.matched_codes if c.type == 'operation')
        alt_ops = set(c.code for c in alt.matched_codes if c.type == 'operation')

        if prim_ops and not alt_ops:
            return '本组有手术操作匹配，备选组无'
        elif alt_ops and not prim_ops:
            return '备选组有手术操作匹配'
        elif prim_ops and alt_ops:
            diff = prim_ops - alt_ops
            if diff:
                return f'本组多了手术 {diff}'
            diff2 = alt_ops - prim_ops
            if diff2:
                return f'备选组多了手术 {diff2}'
        return '手术操作相同，分组依据可能为诊断编码'

    def _generate_suggestions(self, result: GroupingResult) -> list:
        suggestions = []
        if result.risk_flags:
            for flag in result.risk_flags:
                if '无匹配的手术' in flag:
                    suggestions.append('建议补充主要手术/操作记录，以便分入对应手术组')
                if '主要诊断编码异常' in flag:
                    suggestions.append('请核实主要诊断编码是否符合DRG分类规则')
        if result.not_matched_rules:
            suggestions.append('请检查病历中诊断/手术编码是否准确')
        return suggestions

    def _llm_polish(self, text: str, result: GroupingResult) -> str:
        """使用 LLM 润色解释文本"""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)

            prompt = f'''以下是一段 DRG 分组结果的说明，请将其改写为更清晰、更易读的叙述风格，适合给医生和编码员阅读。保持所有技术信息不变，只改善表达方式。

{text}

请用中文回复，只输出改写后的内容，不要额外说明。'''

            response = client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{'role': 'user', 'content': prompt}]
            )
            return response.content[0].text.strip()
        except Exception as e:
            return text + f'\n\n[LLM润色失败: {e}]'