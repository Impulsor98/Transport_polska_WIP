# czyta rozkład linii z PDF: dla każdej strony trasa (przystanki × odmiany) i odjazdy (dzień, godzina, minuty, litera)
import subprocess,re,sys,glob,html,json,collections as C
def words(f):
    s=subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True,text=True).stdout;P=[]
    for pg in s.split('<page ')[1:]:
        P.append([(float(a),float(b),float(c),float(d),html.unescape(t)) for a,b,c,d,t in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg)])
    return P
def rows(W,tol=3):
    R=[]
    for w in sorted(W,key=lambda w:(w[1]+w[3])/2):
        y=(w[1]+w[3])/2
        if R and abs(R[-1][0]-y)<tol:R[-1][1].append(w)
        else:R.append([y,[w]])
    return [(y,sorted(r)) for y,r in R]
if __name__=='__main__':
    for y,r in rows(words(sys.argv[1])[int(sys.argv[2])]):print(round(y),' '.join(f'{w[4]}@{w[0]:.0f}' for w in r))
