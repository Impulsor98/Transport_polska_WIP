import zipfile,csv,io,random,re,math
random.seed(3);KX=111.32*math.cos(math.radians(52))
for f in 'gorzow koszalin legnica tarnow walbrzych walbrzych_ska siedlce zamosc wsilesia powiat_wodzislawski jaroslaw pksjaroslaw krosno zakopane szczytno mlawa goleniow bytow augustow bielskp opoczno pabianice bochnia wolsztyn swiecie nowydwor gpa powiat_minski powiat_olecki swietokrzyskie wschod_express turosn_koscielna zabki sulejowek halinow lomianki wieliszew czosnow powiat_nowodworski aleksandrow_lodzki strykow skawina oborniki_slaskie bardo lodz_of elblag'.split():
    z=zipfile.ZipFile(f'dl/{f}.zip');R=lambda n:list(csv.DictReader(io.TextIOWrapper(z.open([x for x in z.namelist() if x.endswith(n)][0]),'utf-8-sig')))
    S=R('stops.txt');s=[r['stop_name'] for r in S];o=[n for n in s if re.search(r'[()\[\]_;"]|\d{2}|  |[A-ZĄĆĘŁŃÓŚŹŻ]{4}|/',n)];q=R('routes.txt')
    xy=[((float(r['stop_lon'])-19.3)*KX,-(float(r['stop_lat'])-52)*111.32) for r in S if float(r['stop_lat'])>40]
    print('##',f,[a['agency_name'] for a in R('agency.txt')],[(r.get('route_short_name'),r.get('route_long_name','')[:22]) for r in random.sample(q,min(3,len(q)))],[round(g(p[i] for p in xy)) for i in(0,1) for g in(min,max)]);print('   ',len(o),'/',len(s),' ; '.join(random.sample(s,min(5,len(s)))),' ## ',' ; '.join(random.sample(o,min(8,len(o)))))
