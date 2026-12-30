"""安装后核对依赖导入、版本与数据完整性。"""
from pathlib import Path
import importlib
import importlib.metadata as metadata
import platform
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
print('Python:',platform.python_version())
for line in (root/'requirements.txt').read_text(encoding='utf-8').splitlines():
    if not line.strip() or line.startswith('#'): continue
    name,expected=line.strip().split('==')
    actual=metadata.version(name)
    importlib.import_module({'scikit-learn':'sklearn'}.get(name,name.replace('-','_')))
    print(f'{name}: {actual}', 'OK' if actual==expected else f'与指定 {expected} 不同')
from lab_utils.support import audit_data
print(audit_data(root).to_string(index=False))
print('依赖导入与数据完整性检查通过；版本不同时建议按 requirements.txt 对齐。')
