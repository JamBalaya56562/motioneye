import json, re, subprocess, sys, glob, os
GH = r"C:/Users/Jam/AppData/Local/mise/installs/github-cli/latest/bin/gh.exe"
# usage: build-issues-index.py issues.tsv  (rewrites it; keeps record_note, adds new issues we got involved in)
OUT = sys.argv[1]
def gql(query, **v):
    a = [GH, "api", "graphql", "-f", "query=" + query]
    for k, x in v.items():
        a += ['-F' if isinstance(x, int) else '-f', f'{k}={x}']
    r = subprocess.run(a, capture_output=True, text=True)
    return json.loads(r.stdout)['data']
F = '''number state stateReason closedAt status{name} duplicateOf{number repository{name}}
 labels(first:15){nodes{name}}
 timelineItems(itemTypes:[CLOSED_EVENT],last:1){nodes{... on ClosedEvent{actor{login}}}}
 comments(last:30){nodes{author{login} createdAt body}}'''
SQ = 'query($q:String!,$c:String){search(type:ISSUE,query:$q,first:50,after:$c){pageInfo{hasNextPage endCursor} nodes{... on Issue{' + F + '}}}}'
issues = {}
for a, b in [('2010', '2016'), ('2017', '2018'), ('2019', '2020'), ('2021', '2022'), ('2023', '2024'), ('2025', '2027')]:
    c = None
    while True:
        v = dict(q=f'repo:motioneye-project/motioneye is:issue involves:JamBalaya56562 created:{a}-01-01..{b}-12-31')
        if c: v['c'] = c
        d = gql(SQ, **v)['search']
        for n in d['nodes']:
            if n: issues[n['number']] = n
        if not d['pageInfo']['hasNextPage']: break
        c = d['pageInfo']['endCursor']
# record notes are kept from the current file; they are written by hand
notes = {}
for line in open(OUT, encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if f[0].isdigit() and len(f) > 9 and f[9] != '-':
        notes[int(f[0])] = [f[9]]
# issues only in the notes (no comment of ours)
IQ = 'query($n:Int!){repository(owner:"motioneye-project",name:"motioneye"){issueOrPullRequest(number:$n){__typename ... on Issue{' + F + '}}}}'
for n in sorted(set(notes) - set(issues)):
    d = gql(IQ, n=n)['repository']['issueOrPullRequest']
    if d and d.get('__typename') == 'Issue': issues[n] = d
rows = []
for n in sorted(issues):
    x = issues[n]
    st = x['state'].lower()
    if st == 'closed':
        st += ':' + (x['stateReason'] or '').lower()
    s = (x.get('status') or {}).get('name') or '-'
    dup = x.get('duplicateOf')
    dup = ('' if dup['repository']['name'] == 'motioneye' else dup['repository']['name']) + '#' + str(dup['number']) if dup else '-'
    ce = x['timelineItems']['nodes']
    closer = (ce[0]['actor'] or {}).get('login', '-') if ce and x['state'] == 'CLOSED' else '-'
    closed = (x['closedAt'] or '')[:10] or '-'
    labels = ','.join(l['name'] for l in x['labels']['nodes'])
    ours = [c for c in x['comments']['nodes'] if c['author'] and c['author']['login'] == 'JamBalaya56562']
    last = ours[-1] if ours else None
    cdate = last['createdAt'][:10] if last else '-'
    ctext = re.sub(r'\s+', ' ', re.sub(r'```.*?```', '[code]', last['body'], flags=re.S)).strip()[:110] if last else '-'
    note = ' / '.join(dict.fromkeys(notes.get(n, [])))or '-'
    rows.append('\t'.join([str(n), st, s, closed, closer, dup, labels, cdate, ctext.replace('\t', ' '), note.replace('\t', ' ')]))
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('# number\tstate:reason\tstatus\tclosed\tcloser\tdup_of\tlabels\tour_last_comment\tour_comment_start\trecord_note\n')
    f.write('\n'.join(rows) + '\n')
print(len(rows), 'rows;', len(notes), 'with record notes')
