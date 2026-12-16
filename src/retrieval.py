"""Technical-note hybrid retrieval: 30% BM25 + 70% semantic relevance."""
import json
import re
from pathlib import Path
from functools import lru_cache

DATA=Path(__file__).resolve().parents[1]/"knowledge_base/project_notes.json"
def cards():
    return json.loads(DATA.read_text(encoding="utf-8"))
def tokens(text):
    return re.findall(r"[a-z0-9]+",text.lower())
def normalize(values):
    low=min(values)
    high=max(values)
    return [(v-low)/(high-low) if high>low else 0.0 for v in values]
def rank(scores_lexical,scores_semantic,top_k=3):
    if len(scores_lexical)!=len(scores_semantic) or not scores_lexical or top_k<1:
        raise ValueError("Invalid score vectors")
    bm=normalize(scores_lexical)
    # Cosine similarities map from [-1, 1] to [0, 1].
    semantic=[max(0.0,min(1.0,(v+1.0)/2.0)) for v in scores_semantic]
    combined=[0.3*b+0.7*s for b,s in zip(bm,semantic)]
    return [(i,combined[i],bm[i],semantic[i]) for i in sorted(range(len(combined)),key=lambda i:(-combined[i],i))[:top_k]]
@lru_cache(maxsize=1)
def _index():
    import faiss
    import numpy as np
    from rank_bm25 import BM25Okapi
    from sentence_transformers import SentenceTransformer
    records=cards()
    docs=[x["text"] for x in records]
    encoder=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    vectors=encoder.encode(docs,normalize_embeddings=True).astype(np.float32)
    index=faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return records,BM25Okapi([tokens(t) for t in docs]),encoder,index
def search(query,top_k=3):
    import numpy as np
    if not query.strip():
        raise ValueError("Enter a technical query")
    records,bm25,encoder,index=_index()
    scores=encoder.encode([query],normalize_embeddings=True).astype(np.float32)
    cosine,indices=index.search(scores,len(records))
    raw=[0.0]*len(records)
    for i,cos in zip(indices[0],cosine[0]):
        raw[int(i)]=float(cos)
    lexical=bm25.get_scores(tokens(query)).tolist()
    return [dict(records[i],hybrid_score=score,bm25_normalized=bm,semantic_scaled=sem)
            for i,score,bm,sem in rank(lexical,raw,top_k)]
