import zipfile,csv,io,sys,glob,os,collections as C
def rd(z,n):
    m=[x for x in z.namelist() if x.split('/')[-1]==n]
    return csv.DictReader(io.TextIOWrapper(z.open(m[0]),'utf-8-sig',errors='replace')) if m else iter(())
def one(f):
    n=os.path.basename(f)[:-4]
    try:z=zipfile.ZipFile(f)
    except Exception as e:return n+' ZŁY '+str(e)[:40]
    ag=[a.get('agency_name','') for a in rd(z,'agency.txt')];R=list(rd(z,'routes.txt'));ty=C.Counter(r.get('route_type') for r in R)
    st=[s for s in rd(z,'stops.txt') if s.get('stop_lat')];cal={}
    for c in rd(z,'calendar.txt'):
        if '1' in[c.get(d) for d in('monday','tuesday','wednesday','thursday','friday','saturday','sunday')]:cal[c['service_id']]=(c['start_date'],c['end_date'])
    cd=[c['date'] for c in rd(z,'calendar_dates.txt') if c['exception_type']=='1'];d=[v[0] for v in cal.values()]+cd;e=[v[1] for v in cal.values()]+cd
    nt=sum(1 for _ in rd(z,'trips.txt'));sh='shapes' if any(x.endswith('shapes.txt') and z.getinfo(x).file_size>200 for x in z.namelist()) else '-'
    fi=[(x.get('feed_publisher_name'),x.get('feed_license') or x.get('license')) for x in rd(z,'feed_info.txt')][:1]
    xs=[float(s['stop_lon']) for s in st if s['stop_lon']];ys=[float(s['stop_lat']) for s in st]
    return f"{n} | {len(ag)}: {'; '.join(ag[:5])[:110]} | linie {dict(ty)} | przyst {len(st)} | kursy {nt} | {min(d) if d else '?'}–{max(e) if e else '?'} | {sh} | {min(ys):.1f}-{max(ys):.1f} {min(xs):.1f}-{max(xs):.1f} | {fi}"
from multiprocessing import Pool
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(one,sorted(glob.glob('z/*.zip'))):print(r)
