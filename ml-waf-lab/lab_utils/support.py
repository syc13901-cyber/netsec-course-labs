"""提供数据完整性审计、可视化和七项学生任务的小样例检查。"""
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .preprocessing import FIELDS, canonical_key, normalize_component


def locate_lab():
    for root in (Path.cwd(), *Path.cwd().parents):
        if (root / 'data' / 'manifest.json').is_file() and (root / 'lab_utils').is_dir():
            return root
    raise FileNotFoundError('请先完整解压实验包，并从包含 data/ 的实验目录启动 Jupyter。')


def load_split(root, name):
    if name not in ('train', 'validation', 'test'):
        raise ValueError('未知的数据划分')
    manifest = json.loads((root/'data'/'manifest.json').read_text(encoding='utf-8'))
    path = root/'data'/f'{name}.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['splits'][name]['sha256'], '数据文件校验失败'
    df = pd.read_csv(path, keep_default_na=False, dtype={k:str for k in ('sample_id',*FIELDS)})
    assert set(df.label.unique()) == {0,1}
    assert len(df) == manifest['splits'][name]['rows']
    assert df.sample_id.is_unique
    return df


def audit_data(root):
    """核对文件与分组完整性，测试检测结果在 Notebook 后续评价环节生成。"""
    frames = {name:load_split(root,name) for name in ('train','validation','test')}
    groups = {}
    for name, frame in frames.items():
        keys = frame.apply(canonical_key, axis=1)
        assert keys.tolist() == frame.sample_id.tolist(), f'{name} 分组键不符'
        assert keys.is_unique
        groups[name] = set(keys)
    names=list(groups)
    assert all(not groups[a]&groups[b] for i,a in enumerate(names) for b in names[i+1:])
    return pd.DataFrame([{'split':k,'rows':len(v),'normal':int((v.label==0).sum()),'anomalous':int((v.label==1).sum())} for k,v in frames.items()])


def calibrate_normal_threshold(normal_scores,max_fpr=.05):
    """仅使用独立于拟合数据的正常验证分数校准；>= 阻断且显式处理并列。"""
    scores=np.asarray(normal_scores,dtype=float)
    if scores.ndim!=1 or len(scores)==0 or not np.isfinite(scores).all():
        raise ValueError('正常校准分数必须是一维非空有限数组')
    if not 0<=max_fpr<=1:
        raise ValueError('max_fpr 必须位于 [0,1]')
    budget=int(np.floor(len(scores)*max_fpr))
    if budget==len(scores):
        return float(scores.min())
    return float(np.nextafter(np.sort(scores)[::-1][budget],np.inf))


def check_todo7(fn):
    from sklearn.pipeline import Pipeline
    from sklearn.ensemble import IsolationForest
    from sklearn.decomposition import TruncatedSVD
    from scipy import sparse
    # 给出混合训练表，学生函数必须先筛出正常请求，再构造特征和拟合。
    mixed=pd.DataFrame([
        {'method':'GET','path':'/shop','query':f'product=item{i%10}&page={i}','body':'','label':0}
        for i in range(300)
    ]+[
        {'method':'POST','path':'/attackonlymarker','query':'attackonlymarker=1','body':'','label':1}
        for _ in range(20)
    ])
    unseen=['METHOD=POST PATH=/unseen_only_token QUERY=unseen_only_token']
    model,scores=fn(mixed,unseen)
    assert isinstance(model,Pipeline) and list(model.named_steps)==['tfidf','svd','iforest']
    tfidf,svd,detector=[model.named_steps[k] for k in ('tfidf','svd','iforest')]
    assert isinstance(detector,IsolationForest) and isinstance(svd,TruncatedSVD)
    assert tfidf.analyzer=='char' and tfidf.ngram_range==(3,5)
    assert detector.n_estimators==200 and detector.contamination=='auto'
    assert detector.max_samples==256 and detector.random_state==42
    assert svd.n_components==32 and svd.random_state==42
    assert len(scores)==1 and np.isfinite(scores).all()
    assert np.allclose(scores,-model.score_samples(unseen)), '异常越大，分数越高'
    assert 'unseen_only_token' not in tfidf.vocabulary_
    assert 'unse' not in tfidf.vocabulary_, '待检测文本不得进入 TF-IDF 拟合'
    assert 'attac' not in tfidf.vocabulary_, '异常训练请求未被过滤，污染了 TF-IDF 词表'
    assert detector._n_samples==300, '孤立森林应只拟合筛选出的 300 条正常请求'
    normal=[f'METHOD=GET\nPATH=/shop\nQUERY=product=item{i%10}&page={i}\nBODY=' for i in range(300)]
    matrix=tfidf.transform(normal)
    assert sparse.issparse(matrix)
    assert np.isfinite(svd.transform(matrix)).all()
    assert np.isclose(calibrate_normal_threshold([.1,.2,.2,.3],.25),np.nextafter(.2,np.inf))
    assert calibrate_normal_threshold([.1,.1],0)>.1
    try:
        fn(mixed.loc[mixed.label==1],unseen)
    except ValueError:
        pass
    else:
        raise AssertionError('没有正常训练请求时应明确报错')
    print('TODO 7 无监督异常检测：检查通过')


def checked_arrays(y_true, y_pred):
    y, p = np.asarray(y_true), np.asarray(y_pred)
    if y.ndim != 1 or p.ndim != 1 or len(y)==0 or y.shape != p.shape:
        raise ValueError('标签和预测必须是一维、非空、等长数组')
    if not np.isin(y,[0,1]).all() or not np.isin(p,[0,1]).all():
        raise ValueError('标签和预测只能取 0/1')
    return y.astype(int), p.astype(int)


def checked_scores(y_true, y_score, max_fpr):
    y, s = np.asarray(y_true), np.asarray(y_score,dtype=float)
    if y.ndim!=1 or s.ndim!=1 or y.shape!=s.shape or len(y)==0:
        raise ValueError('标签和分数必须是一维、非空、等长数组')
    if set(y.tolist())!={0,1} or not np.isfinite(s).all() or not ((s>=0)&(s<=1)).all():
        raise ValueError('阈值搜索要求两个类别均存在，分数有限且位于 [0,1]')
    if not 0 <= max_fpr <= 1:
        raise ValueError('max_fpr 必须位于 [0,1]')
    return y.astype(int), s


def validate_decision_inputs(score, threshold):
    if not np.isfinite(score) or not 0 <= score <= 1:
        raise ValueError('风险分数必须是 [0,1] 内的有限数')
    if not np.isfinite(threshold) or not 0 <= threshold <= np.nextafter(1.,np.inf):
        raise ValueError('阈值必须在 [0, nextafter(1,+inf)] 内')


def check_todo1(fn):
    row = {'method':'get','path':'/a+b/%252e','query':'q=a+b%2Bc','body':'name=Jam%F3n','label':1,'sample_id':'SECRET'}
    text=fn(row)
    assert text == 'METHOD=GET\nPATH=/a+b/.\nQUERY=q=a b+c\nBODY=name=Jamón'
    assert 'SECRET' not in text and 'label' not in text
    assert fn({'method':'POST','path':'/','query':None,'body':np.nan}) == 'METHOD=POST\nPATH=/\nQUERY=\nBODY='
    assert normalize_component('%253Cscript%253E') == '<script>'
    assert normalize_component('/a+b') == '/a+b'
    assert normalize_component('Jam%F3n+%2525',form=True) == 'Jamón %'
    print('TODO 1 特征构造：检查通过')


def check_todo2(fn, rules):
    assert fn('ordinary product',rules)==(0,[])
    label, hits=fn('UNION SELECT x <ScRiPt>alert(1)</ScRiPt>',rules)
    assert label==1 and 'SQL_UNION' in hits and 'XSS_TAG' in hits
    assert len(hits)==len(set(hits))
    assert fn('ordinary',[])==(0,[])
    print('TODO 2 规则匹配：检查通过')


def check_todo3(fn):
    from sklearn.pipeline import Pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    model=fn()
    assert isinstance(model,Pipeline)
    assert isinstance(model.named_steps['tfidf'],TfidfVectorizer)
    assert model.named_steps['tfidf'].analyzer=='char'
    assert model.named_steps['tfidf'].ngram_range==(3,5)
    assert isinstance(model.named_steps['clf'],LogisticRegression)
    assert not hasattr(model.named_steps['tfidf'],'vocabulary_'), '构建函数应返回尚未拟合的模型'
    toy=['normal fruit','normal shop','risk script','risk select']
    model.fit(toy,[0,0,1,1])
    scores=model.predict_proba(['normal shop','risk script'])
    assert scores.shape==(2,2) and np.allclose(scores.sum(axis=1),1)
    print('TODO 3 模型构建：检查通过')


def check_todo4(fn):
    m=fn([0,0,0,0,0,1,1,1,1],[0,0,0,0,1,0,0,1,1])
    expected={'tn':4,'fp':1,'fn':2,'tp':2,'accuracy':2/3,'precision':2/3,'recall':.5,'f1':4/7,'fpr':.2,'fnr':.5}
    for k,v in expected.items(): assert np.isclose(m[k],v), f'指标 {k} 有误'
    m=fn([0,0,1,1],[0,0,0,0])
    assert m['precision']==m['recall']==m['f1']==0
    assert np.isnan(fn([1,1],[0,1])['fpr']), '没有正常请求时 FPR 记为 NaN'
    try: fn([],[])
    except ValueError: pass
    else: raise AssertionError('空输入应报错')
    print('TODO 4 性能评价：检查通过')


def check_todo5(fn):
    y=np.array([0,0,1,1]);s=np.array([.1,.4,.35,.8])
    assert np.isclose(fn(y,s,0),.8)
    assert np.isclose(fn(y,s,.5),.35)
    assert fn([0,1],[1.,.9],0)>1, '需要覆盖全部放行的候选阈值'
    try: fn([0,0],[.2,.4],.05)
    except ValueError: pass
    else: raise AssertionError('单类别验证集应报错')
    print('TODO 5 阈值选择：检查通过')


def check_todo6(fn):
    assert fn(.2,.5)=='ALLOW' and fn(.8,.5)=='BLOCK'
    assert fn(.5,.5)=='BLOCK', '统一使用 score >= threshold'
    assert fn(1.,np.nextafter(1.,np.inf))=='ALLOW'
    for invalid in (np.nan,-.1,1.1):
        try: fn(invalid,.5)
        except ValueError: pass
        else: raise AssertionError('非法分数应报错')
    print('TODO 6 WAF 决策：检查通过')


def plot_confusions(table):
    cols=min(3,len(table)) if len(table)<=3 else 2
    rows=int(np.ceil(len(table)/cols))
    fig,axes=plt.subplots(rows,cols,figsize=(4*cols,3.5*rows),squeeze=False)
    for ax,(name,row) in zip(axes.flat,table.iterrows()):
        matrix=np.array([[row.tn,row.fp],[row.fn,row.tp]],dtype=int)
        ax.imshow(matrix,cmap='Blues')
        for (i,j),v in np.ndenumerate(matrix): ax.text(j,i,str(v),ha='center',va='center')
        ax.set(xticks=[0,1],yticks=[0,1],xticklabels=['Normal','Anomalous'],yticklabels=['Normal','Anomalous'],xlabel='Predicted',ylabel='True',title=name)
    for ax in list(axes.flat)[len(table):]:
        ax.set_visible(False)
    fig.tight_layout()
    return fig


def error_examples(frame,scores,predictions,kind,n=3):
    truth=frame.label.to_numpy()
    mask=(truth==0)&(predictions==1) if kind=='FP' else (truth==1)&(predictions==0)
    result=frame.loc[mask,['sample_id',*FIELDS,'label']].copy()
    result['score']=np.asarray(scores)[mask]
    result=result.sort_values('score',ascending=(kind=='FN')).head(n)
    print(f'{kind}: 实际共有 {int(mask.sum())} 条；展示 {len(result)} 条。')
    return result
