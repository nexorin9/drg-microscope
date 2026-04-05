import pytest
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 确保Flask app能正确导入
os.environ['DRG_RULE_FILE'] = str(project_root / 'data' / 'sample_drg_rules.json')

from src.web.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'DRG' in response.data

def test_group_success(client):
    response = client.post('/api/group',
        json={
            'primary_diagnosis': {'code': 'S72.001', 'name': '股骨颈骨折'},
            'operations': [{'code': '81.51'}],
            'secondary_diagnoses': [],
            'use_llm': False
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    assert 'result' in data
    assert 'explanation' in data
    assert data['result']['primary_group']['code'] == 'IF35'

def test_group_no_diagnosis(client):
    response = client.post('/api/group',
        json={'operations': [], 'secondary_diagnoses': []},
        content_type='application/json'
    )
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data

def test_group_with_alternatives(client):
    response = client.post('/api/group',
        json={
            'primary_diagnosis': {'code': 'S72.001'},
            'operations': [{'code': '00.7'}],
            'secondary_diagnoses': [],
            'use_llm': False
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = response.get_json()
    # 00.7 + 81.51 的组合可能匹配到多个ADRG
    assert 'result' in data