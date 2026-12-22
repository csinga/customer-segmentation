"""Customer segments from purchase history."""

from collections import defaultdict
from datetime import date

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


def analyze(data):
    cutoff=date.fromisoformat(data["as_of"])
    groups=defaultdict(list)
    seen=set()
    for receipt,customer,day,amount in data["sales"]:
        when=date.fromisoformat(day)
        if when>cutoff:
            continue
        if receipt in seen or not 0<amount<float("inf"):
            raise ValueError("Use one positive payment per unique receipt")
        seen.add(receipt)
        groups[customer].append(((cutoff-when).days,amount))
    ids=sorted(groups)
    rfm=np.asarray([[min(d for d,v in groups[c]),len(groups[c]),sum(v for d,v in groups[c])]
                    for c in ids],dtype=float)
    if len(ids)<6 or len(np.unique(rfm,axis=0))<3:
        raise ValueError("Too few distinct customers")
    x=StandardScaler().fit_transform(np.log1p(rfm))
    candidates={}
    for k in range(2,min(6,len(ids)-1,len(np.unique(x,axis=0)))+1):
        labels=KMeans(n_clusters=k,random_state=42,n_init=20).fit_predict(x)
        candidates[k]=(silhouette_score(x,labels),labels)
    best=max(candidates,key=lambda k:candidates[k][0])
    score,labels=candidates[best]
    profiles=[]
    for group in range(best):
        mask=labels==group
        d,f,m=np.median(rfm[mask],axis=0)
        profiles.append({"members":[c for c,include in zip(ids,mask) if include],
                         "days_since_last":float(d),"orders":float(f),"spend":round(float(m),2)})
    return dict(k=best,silhouette=round(float(score),3),
                profiles=sorted(profiles,key=lambda p:p["days_since_last"]))

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
