import json
R=[[{"face":1,"smug":8,"sulky":2,"shy":1,"confident":8,"bitchy":6,"flirty":6,"femme":7,"masculine":3},{"face":2,"smug":4,"sulky":6,"shy":2,"confident":6,"bitchy":7,"flirty":3,"femme":6,"masculine":4},{"face":3,"smug":3,"sulky":7,"shy":2,"confident":5,"bitchy":7,"flirty":2,"femme":6,"masculine":4}],
[{"face":1,"smug":8,"sulky":2,"shy":1,"confident":8,"bitchy":5,"flirty":6,"femme":8,"masculine":2},{"face":2,"smug":5,"sulky":6,"shy":2,"confident":6,"bitchy":6,"flirty":3,"femme":7,"masculine":3},{"face":3,"smug":4,"sulky":7,"shy":2,"confident":5,"bitchy":6,"flirty":2,"femme":7,"masculine":3}],
[{"face":1,"smug":7,"sulky":2,"shy":2,"confident":7,"bitchy":5,"flirty":5,"femme":8,"masculine":2},{"face":2,"smug":4,"sulky":5,"shy":2,"confident":5,"bitchy":6,"flirty":2,"femme":7,"masculine":3},{"face":3,"smug":3,"sulky":6,"shy":3,"confident":4,"bitchy":6,"flirty":2,"femme":7,"masculine":3}]]
key={1:'MB',2:'MA',3:'Now (T7_E2)'}
ks=["smug","sulky","shy","confident","bitchy","flirty","femme","masculine"]
out={}
for f in (1,2,3):
    rows=[r[f-1] for r in R]; assert all(x['face']==f for x in rows)
    out[key[f]]={k:round(sum(x[k] for x in rows)/3,2) for k in ks}
print(json.dumps(out,indent=1))
json.dump(out,open('vibe_means.json','w'),indent=1)
