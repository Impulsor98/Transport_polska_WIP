import pickle,json,re,math
from scipy.spatial import cKDTree
s=open('data.pre.js').read();D=json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1]));S=D['stations']
L=pickle.load(open('lay.pkl','rb'));E=L['E'];T=cKDTree([(x[1],-x[2]) for x in S])
m={}
for (a,b),p in E.items():
    da,i=T.query(p[0]);db,j=T.query(p[-1])
    if da<.003 and db<.003 and i!=j: m[(min(i,j),max(i,j))]=p if i<j else p[::-1]
K={tuple(map(int,k.split(','))) for k in D['tracks']}
def dec(k):
    x,y=[round(c*100) for c in S[k[0]][1:3]];o=[(S[k[0]][1],-S[k[0]][2])];f=D['tracks'][f'{k[0]},{k[1]}']
    for i in range(0,len(f),2): x+=f[i];y+=f[i+1];o.append((x/100,-y/100))
    return o+[(S[k[1]][1],-S[k[1]][2])]
from shapely.geometry import LineString
far=[]
for k in K:
    if k in m:
        h=LineString(dec(k)).hausdorff_distance(LineString(m[k]))
        if h>.06: far.append((round(h,2),k,S[k[0]][0],S[k[1]][0]))
print(len(S),len(K),'w E',len(K&set(m)),'bez',len(K-set(m)),'różne',len(far),sorted(far)[-8:])
print([(S[a][0],S[b][0]) for a,b in list(K-set(m))[:12]])
for k in((48,49),(48,106),(106,217),(48,224),(254,255),(74,106)):
    p=m.get(k);print(k,p and [(round((x-114.08)*1000),round((-y+24.567)*1000)) for x,y in p])
