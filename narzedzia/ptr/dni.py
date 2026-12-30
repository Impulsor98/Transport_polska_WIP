# typ dnia na każdą datę: z widoku „dni kalendarzowe” ruchliwego przystanku
import re,sys,html,subprocess,time
D=sys.argv[1]
for d in ['2026-12-30','2026-12-31']+[f'2027-01-{i:02}' for i in (1,2,3,4,5,6,7,8,9,10,11,15,16,17,18,19,22,23,24,25,28)]:
    s=subprocess.run(['curl','-s','-m','15',f'https://rozklad.mzk.piotrkow.pl/TimeTable?day=true&stopId=587&routeId=11647&dir=1&date={d}&start={d}'],capture_output=True,text=True).stdout
    i=s.find('tt-deparuters');print(d,[html.unescape(x) for x in re.findall(r'typu dnia: ([^"]*)"',s)],len(re.findall('class="minute"',s)),re.sub(r'<[^>]*>|\s+',' ',s[i:i+300])[:0],flush=True);time.sleep(.3)
