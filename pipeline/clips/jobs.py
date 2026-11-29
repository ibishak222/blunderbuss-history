import json, datetime, meta
plan=json.load(open('plan_c.json'))
order=[]; pending=["ep2","ep5","ep3","ep4","ep1"]; active=[pending.pop(0),pending.pop(0)]; idx={e:0 for e in plan}
while active:
    for e in list(active):
        order.append((e,idx[e])); idx[e]+=1
        if idx[e]>=len(plan[e]['clips']):
            active.remove(e)
            if pending: active.append(pending.pop(0))
SLOTS=[f"{h:02d}:00" for h in range(10,20)]
jobs=[]; day=datetime.date(2026,11,30); s=0
for k,(e,i) in enumerate(order):
    if k==0: pd,slot="2026-11-29","23:00"
    else:
        pd,slot=day.isoformat(),SLOTS[s]; s+=1
        if s==len(SLOTS): s=0; day+=datetime.timedelta(days=1)
    c=plan[e]['clips'][i]; n=len(plan[e]['clips']); st=meta.STORY[e]; ov,title,line=meta.CLIPS[e][i]
    fn=f"BB_{e}_{i+1:02d}.mp4"
    jobs.append(dict(id=f"s-{e}-{i+1:02d}",src=plan[e]['file']+".mp4",start=c[0],end=c[1],overlay=ov,
        part=f"{st['short']} · PART {i+1}/{n}",video=fn,publish_date=pd,slot=slot,
        title=f"{title} #shorts",
        description=f"{line}\n\nPart {i+1} of {n}: {st['name']}. Follow Blunderbuss History for the rest of the story.\n\n#shorts #history #historyfacts #blunderbusshistory",
        tags=["history","shorts","history facts","blunderbuss history"]+st['tags']))
json.dump(jobs,open('jobs.json','w'),ensure_ascii=False,indent=0)
print(len(jobs)); [print(j['id'],j['publish_date'],j['slot'],j['title']) for j in jobs[:14]]; print(jobs[-1]['publish_date'],jobs[-1]['slot'])
