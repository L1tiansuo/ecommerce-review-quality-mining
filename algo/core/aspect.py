"""Aho-Corasick 多模式匹配，窗口情感与句内特性去重。词表可由请求快照覆盖。

v3：词表 + 弱监督分类器融合。模型（algo/models/aspect_clf.joblib）负责召回词表覆盖不到的
隐含表达，词表命中的特性优先保留其词面位置与强度；模型新增的特性用整句情感定极性。
模型缺失时自动退化为纯词表，不影响服务启动。
"""
import json,math,re
from pathlib import Path
import ahocorasick
from .sentiment import local_score, raw_score
DICT_PATH=Path(__file__).resolve().parents[1]/'data/aspect_dict.json'
DEFAULT=json.loads(DICT_PATH.read_text(encoding='utf-8'))
CODE2DIM={f['code']:d['code'] for d in DEFAULT['dimensions'] for f in d['features']}
MODEL_PATH=Path(__file__).resolve().parents[1]/'models/aspect_clf.joblib'
MODEL_TH=0.55
_MODEL=None
_BUILT={}
def _automaton(dictionary):
    """按词表对象缓存自动机；批量分析时省掉每条评论重建一次的开销。"""
    key=id(dictionary)
    ac=_BUILT.get(key)
    if ac is None:
        ac=ahocorasick.Automaton()
        for d in dictionary['dimensions']:
            for f in d['features']:
                for word in f['synonyms']:ac.add_word(word,(word,f['code'],d['code']))
        ac.make_automaton();_BUILT[key]=ac
    return ac
def _model():
    """懒加载弱监督模型；任何异常都退化为 None（纯词表）。"""
    global _MODEL
    if _MODEL is None:
        try:
            import joblib
            _MODEL=joblib.load(MODEL_PATH) if MODEL_PATH.exists() else {}
        except Exception:
            _MODEL={}
    return _MODEL
def extract(text,dictionary=None,use_model=True):
    dictionary=dictionary or DEFAULT
    ac=_automaton(dictionary);hits={}
    # 整条评论的情感先验：让同一条评论里的各方面强度随全句语气连续变化，
    # 而不是所有方面都取同一个量化值。
    whole=raw_score(text)
    for end,(word,feature,dim) in ac.iter(text):
        start=end-len(word)+1
        # 窗口不跨越标点，降低相邻方面的情感串扰。
        left=max([text.rfind(p,0,start) for p in '，。！？；,!?;']+[-1])+1
        rights=[i for p in '，。！？；,!?;' if (i:=text.find(p,end+1))>=0]
        right=min(rights) if rights else len(text)
        window=text[max(left,start-12):min(right,end+13)]
        # 极性由窗口决定（窗口里有褒贬词时以它为准），幅度由窗口与全句融合，
        # 这样同一句里不同方面的强度连续变化，且不会被全句语气翻转极性。
        w=raw_score(window)
        sign=(w if w else whole)
        strength=math.copysign(1.,sign)*math.tanh(abs(.65*w+.35*whole)) if sign else 0.
        key=(left,feature)
        item={'word':word,'feature_code':feature,'dimension':dim,'polarity':1 if strength>.2 else -1 if strength<-.2 else 0,'strength':strength,'start':start,'end':end+1,'source':'dict'}
        if key not in hits or abs(strength)>abs(hits[key]['strength']):hits[key]=item
    if use_model and len(text)>=8:
        m=_model();vec=m.get('vectorizer');clfs=m.get('clfs') or {}
        if clfs:
            try:
                X=vec.transform([text])
                have={h['feature_code'] for h in hits.values()}
                base=local_score(text)
                for code,clf in clfs.items():
                    if code in have:continue
                    p=float(clf.predict_proba(X)[0,1])
                    if p<MODEL_TH:continue
                    # 模型新增的特性没有词面位置，极性取整句情感，强度按置信度缩放。
                    hits[(1e6,code)]={'word':'','feature_code':code,'dimension':CODE2DIM.get(code,''),'polarity':1 if base>.2 else -1 if base<-.2 else 0,'strength':base,'start':0,'end':0,'source':'model','prob':p}
            except Exception:
                pass
    return sorted(hits.values(),key=lambda a:a['start'])
