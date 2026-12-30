"""提供编码规范化与请求分组键，供数据整理和学生特征构造调用。"""
import hashlib
import json
import re
import unicodedata
from urllib.parse import unquote_to_bytes

FIELDS = ('method', 'path', 'query', 'body')


def as_text(value):
    if value is None or (isinstance(value, float) and value != value):
        return ''
    return str(value)


def normalize_component(value, form=False, max_rounds=3):
    """加号仅在表单/查询字段首次解码前变为空格；路径中的加号保留。

    每轮优先 UTF-8，失败时按 Latin-1 解释，以保留 CSIC 西班牙语字符。
    解码轮数是教学策略，实际服务端的解析语义需要另外核对。
    """
    text = as_text(value)
    if form:
        text = text.replace('+', ' ')
    for _ in range(max_rounds):
        if not re.search(r'%[0-9a-fA-F]{2}', text):
            break
        def decode_run(match):
            raw = unquote_to_bytes(match.group(0))
            try:
                return raw.decode('utf-8')
            except UnicodeDecodeError:
                return raw.decode('latin-1')
        # 只解码连续的百分号字节，保留已经解码的 Unicode 字符。
        decoded = re.sub(r'(?:%[0-9a-fA-F]{2})+', decode_run, text)
        if decoded == text:
            break
        text = decoded
    return unicodedata.normalize('NFC', text)


def canonical_key(row):
    """保守分组：8 轮解码、NFC、大小写折叠、空白折叠、参数顺序排序。

    本近似规则用于减少划分中的重复泄漏，可能合并部分语义不同的请求。
    规则之外的服务器语义等价形式需要结合协议和业务上下文核验。
    """
    values = []
    for field in FIELDS:
        value = normalize_component(row.get(field, ''), field in ('query', 'body'), 8)
        value = re.sub(r'\s+', ' ', value).strip().casefold()
        if field in ('query', 'body'):
            value = '&'.join(sorted(value.split('&')))
        values.append(value)
    payload = json.dumps(values, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()
