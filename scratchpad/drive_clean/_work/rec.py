import json,sys,os
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_clean/_work/up_results.json'
d=json.load(open(F)) if os.path.exists(F) else {}
for a in sys.argv[1:]:
    i,fid,kind=a.split('|')
    link=('https://docs.google.com/document/d/%s/edit'%fid) if kind=='doc' else ('https://drive.google.com/file/d/%s/view'%fid) if kind=='file' else kind
    d[i]={'id':fid,'link':link}
json.dump(d,open(F,'w'),indent=1)
print(len(d))
