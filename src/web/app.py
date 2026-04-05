import os
import sys
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# 确保项目根目录在 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

load_dotenv()

app = Flask(__name__,
            template_folder='../../templates',
            static_folder='../../static')

# 延迟导入，避免循环依赖
from src.rule_engine import DRGEngine
from src.emr_parser import EMRParser
from src.llm_explainer import DRGExplainer

DRG_ENGINE = None
EXPLAINER = None

def get_engine():
    global DRG_ENGINE
    if DRG_ENGINE is None:
        rule_file = os.getenv('DRG_RULE_FILE', 'data/sample_drg_rules.json')
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if not os.path.isabs(rule_file):
            rule_file = os.path.join(project_root, rule_file)
        DRG_ENGINE = DRGEngine(rule_file)
    return DRG_ENGINE

def get_explainer():
    global EXPLAINER
    if EXPLAINER is None:
        EXPLAINER = DRGExplainer()
    return EXPLAINER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/group', methods=['POST'])
def group():
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供病历数据'}), 400

    parser = EMRParser()
    case = parser.parse_dict(data)
    errors = case.validate()
    if errors:
        return jsonify({'error': '; '.join(errors)}), 400

    engine = get_engine()
    result = engine.group(
        diagnosis=case.primary_diagnosis,
        operations=case.operations,
        secondary_diagnoses=case.secondary_diagnoses
    )

    use_llm = data.get('use_llm', False)
    explainer = get_explainer()
    explanation = explainer.explain(result, use_llm=use_llm)

    return jsonify({
        'result': result.to_dict(),
        'explanation': explanation
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)