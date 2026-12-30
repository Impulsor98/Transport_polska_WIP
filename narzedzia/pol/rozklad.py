# Rozkład PKS Polonus przepisany z PDF-ów z https://pkspolonus.pl/strefa-pasazera/mapa-polaczen (pobrano 30.12.2026)
# trasa: (nazwa linii, [(symbol dni, kierunek)], przystanki: (nazwa na mapie, klucz położenia, godziny))
# 'x/y' = przyjazd/odjazd; '-' = nie staje
W='Warszawa, dworzec autobusowy Zachodnia'
T=[]
def r(kod,kier,dni,txt):T.append((kod,kier,dni.split(),[[c.strip() for c in l.split('|')] for l in txt.strip().split('\n')]))
# Giżycko
r('Giżycko','>','b','''Warszawa Zachodnia|07:00
Warszawa Wschodnia|07:30
Warszawa Wileńska|07:35
Ostrów Mazowiecka, dworzec|08:45
Łomża, dworzec|09:40
Kolno, dworzec|10:25
Pisz, Klementowskiego|10:53
Ruciane-Nida, dworzec|11:12
Ukta|11:28
Mikołajki, plac Kościelny|11:50
Ryn, plac Wolności|12:07
Wilkasy|12:23
Giżycko, Kolejowa|12:32''')
r('Giżycko','<','b','''Giżycko, Kolejowa|14:10
Wilkasy|14:19
Ryn, plac Wolności|14:35
Mikołajki, plac Kościelny|15:00
Ukta|15:25
Ruciane-Nida, dworzec|15:53
Pisz, Klementowskiego|15:55
Kolno, dworzec|16:25
Łomża, dworzec|17:15
Ostrów Mazowiecka, dworzec|18:05
Warszawa Wileńska|19:20
Warszawa Centralna|19:33
Warszawa Zachodnia|19:40''')
r('Grudziądz','>','a an','''Warszawa Zachodnia|09:45|16:00
Warszawa Marymont|09:55|16:10
Płońsk, dworzec|10:55|17:10
Drobin|11:27|17:42
Sierpc, Konstytucji 3 Maja|12:05|18:20
Rypin, dworzec|12:40|18:55
Brodnica, Sądowa|13:10|19:25
Jabłonowo Pomorskie, Grudziądzka|13:37|19:52
Radzyń Chełmiński, plac Towarzystwa Jaszczurczego|13:51|20:06
Grudziądz, dworzec kolejowy|14:15|20:30''')
r('Grudziądz','<','d a','''Grudziądz, dworzec kolejowy|07:00|16:10
Radzyń Chełmiński, plac Towarzystwa Jaszczurczego|07:24|16:34
Jabłonowo Pomorskie, Grudziądzka|07:38|16:48
Brodnica, Sądowa|08:05|17:15
Rypin, dworzec|08:40|17:50
Sierpc, Konstytucji 3 Maja|09:15|18:25
Drobin|09:42|18:52
Płońsk, dworzec|10:15|19:25
Warszawa Marymont|11:07|20:17
Warszawa Centralna|11:19|20:29
Warszawa Zachodnia|11:25|20:35''')
r('Inowrocław','>','b','''Warszawa Zachodnia|07:15
Warszawa Marymont|07:30
Czerwińsk nad Wisłą|08:20
Wyszogród, Mickiewicza|08:30
Płock, dworzec|09:25
Włocławek, dworzec|10:20
Ciechocinek, dworzec|11:05
Toruń, dworzec|11:35
Inowrocław, dworzec|12:20''')
r('Inowrocław','<','b','''Inowrocław, dworzec|14:00
Toruń, dworzec|14:50
Ciechocinek, dworzec|15:20
Włocławek, dworzec|16:00
Płock, dworzec|17:00
Wyszogród, Mickiewicza|17:45
Czerwińsk nad Wisłą|17:55
Warszawa Marymont|18:45
Warszawa Centralna|18:57
Warszawa Zachodnia|19:05''')
r('Konin','>','b','''Warszawa Zachodnia|13:20
Łódź, Fabryczna|15:15
Poddębice, Łęczycka|16:14
Uniejów, Kilińskiego|16:30
Turek, Dworcowa|17:00
Tuliszków|17:20
Konin, dworzec|17:45''')
r('Konin','<','b','''Konin, dworzec|06:40
Tuliszków|07:05
Turek, Dworcowa|07:25
Uniejów, Kilińskiego|07:55
Poddębice, Łęczycka|08:13
Łódź, Fabryczna|09:10
Warszawa Zachodnia|11:00''')
r('Krynica-Zdrój','>','b','''Warszawa Zachodnia|07:30
Grójec, aleja Niepodległości|08:10
Białobrzegi, Poświętna|08:32
Radom, Warszawska rondo|09:00
Radom, Kusocińskiego|09:05
Radom, dworzec|09:25
Skarżysko-Kamienna, Krakowska|10:00
Kielce, dworzec|10:50
Busko-Zdrój, Waryńskiego|12:20
Stopnica, Piotrowskiego|12:40
Szczucin, Rynek|12:58
Dąbrowa Tarnowska, Joselewicza|13:15
Tarnów, dworzec|13:50
Czchów|14:25
Łososina Dolna|14:40
Nowy Sącz, dworzec|15:25
Łabowa|15:45
Krynica-Zdrój, centrum|16:05
Krynica-Zdrój, dworzec PKP|16:10''')
r('Krynica-Zdrój','<','b','''Krynica-Zdrój, dworzec PKP|08:00
Krynica-Zdrój, centrum|08:05
Łabowa|08:25
Nowy Sącz, dworzec|08:45
Łososina Dolna|09:08
Czchów|09:25
Tarnów, dworzec|10:20
Dąbrowa Tarnowska, Joselewicza|10:49
Szczucin, Rynek|11:06
Stopnica, Piotrowskiego|11:25
Busko-Zdrój, Waryńskiego|12:20
Kielce, dworzec|13:20
Skarżysko-Kamienna, Krakowska|13:50
Radom, dworzec|14:30
Radom, Kusocińskiego|14:35
Radom, Warszawska rondo|14:38
Białobrzegi, Poświętna|15:15
Grójec, aleja Niepodległości|15:40
Warszawa Zachodnia|16:25''')
r('Kudowa-Zdrój','>','b','''Warszawa Zachodnia|08:15
Rawa Mazowiecka, dworzec|09:25
Tomaszów Mazowiecki, dworzec|10:10
Piotrków Trybunalski, dworzec|10:50
Bełchatów, węzeł przesiadkowy|11:20
Osjaków, zajazd|12:05/12:20
Wieluń, dworzec|12:40
Wieruszów, Wrocławska|13:20
Kępno, Broniewskiego|13:40
Syców, Kolejowa|14:05
Oleśnica, dworzec|14:35
Wrocław, dworzec|15:55
Ząbkowice Śląskie, dworzec|17:05
Kłodzko, plac Jedności|17:35
Kłodzko, Kościuszki|17:40
Polanica-Zdrój, dworzec|17:55
Szczytna, Sienkiewicza|18:05
Duszniki-Zdrój|18:15
Kudowa-Zdrój, Główna|18:30
Kudowa-Zdrój, 1 Maja|18:35''')
r('Kudowa-Zdrój','<','b','''Kudowa-Zdrój, 1 Maja|08:35
Kudowa-Zdrój, Główna|08:40
Duszniki-Zdrój|08:50
Szczytna, Sienkiewicza|09:00
Polanica-Zdrój, dworzec|09:10
Kłodzko, Kościuszki|09:30
Kłodzko, plac Jedności|09:35
Ząbkowice Śląskie, dworzec|10:05
Wrocław, dworzec|11:45
Oleśnica, dworzec|12:25
Syców, Kolejowa|13:00
Kępno, Broniewskiego|13:25
Wieruszów, Wrocławska|13:45
Wieluń, dworzec|14:25
Osjaków, zajazd|14:45/15:10
Bełchatów, węzeł przesiadkowy|15:55
Piotrków Trybunalski, dworzec|16:30
Tomaszów Mazowiecki, dworzec|17:15
Rawa Mazowiecka, dworzec|17:50
Warszawa Zachodnia|18:55''')
r('Mrągowo','>','a','''Warszawa Zachodnia|06:15
Warszawa Bonifraterska|06:30
Warszawa Rondo Starzyńskiego|06:35
Legionowo, Sielankowa|06:55
Pułtusk, Nowy Rynek|07:40
Maków Mazowiecki, Moniuszki|08:00
Maków Mazowiecki, Przasnyska|08:03
Szczuki, Krasiniec|08:13
Przasnysz, dworzec|08:25/08:40
Chorzele, dworzec|09:10
Wielbark, Jagiełły|09:25
Szczytno, dworzec|09:45/09:50
Dźwierzuty, Sienkiewicza|10:07
Biskupiec, dworzec|10:27
Sorkwity|10:42
Mrągowo, dworzec|10:55''')
r('Mrągowo','<','a','''Mrągowo, dworzec|13:00
Sorkwity|13:13
Biskupiec, dworzec|13:28
Dźwierzuty, Sienkiewicza|13:48
Szczytno, dworzec|14:05/14:20
Wielbark, Jagiełły|14:40
Chorzele, dworzec|15:00
Przasnysz, dworzec|15:30/15:45
Szczuki, Krasiniec|16:00
Maków Mazowiecki, Przasnyska|16:10
Maków Mazowiecki, Moniuszki|16:13
Pułtusk, Nowy Rynek|16:30
Legionowo, Sielankowa|17:15
Warszawa Rondo Starzyńskiego|17:35
Warszawa Gdańska|17:40
Warszawa Centralna|17:50
Warszawa Zachodnia|17:55''')
r('Kętrzyn','>','b an','''Warszawa Zachodnia|08:00|15:30
Warszawa Bonifraterska|08:15|15:48
Warszawa Rondo Starzyńskiego|08:20|15:52
Warszawa Białołęka-Ratusz|08:32|16:04
Legionowo, Sielankowa|08:44|16:16
Zegrze Południowe|08:53|16:25
Zegrze, Juzistek|08:57|16:28
Pułtusk, Nowy Rynek|09:25/09:30|16:56/16:58
Laski|-|17:11
Stary Szelków|09:45|17:15
Łaś|-|17:22
Różan, Przemysłowa|10:00|17:30
Młynarze|-|17:38
Ostrołęka, Grabowo|-|17:54
Ostrołęka, Mostowa|-|17:58
Ostrołęka, dworzec|10:30/10:40|17:59/18:20
Kadzidło, dworzec|11:05|18:40
Łyse|11:23|-
Myszyniec, dworzec|11:40|19:00
Rozogi, Rynek|11:53|19:13
Spychowo|12:07|19:27
Stare Kiełbonki|12:15|19:35
Mojtyny|12:20|19:40
Nawiady|12:25|19:43
Piecki, Zwycięstwa|12:32|19:50
Mrągowo, dworzec|12:45|20:05
Szestno|12:54|20:15
Wilkowo|13:05|20:25
Kętrzyn, Dworcowa|13:15|20:40''')
r('Kętrzyn','<','d b','''Kętrzyn, Dworcowa|08:20|15:40
Wilkowo|08:35|15:50
Szestno|08:45|16:00
Mrągowo, dworzec|09:00|16:10
Piecki, Zwycięstwa|09:12|16:25
Nawiady|09:18|16:30
Mojtyny|09:22|16:35
Stare Kiełbonki|09:27|16:40
Spychowo|09:35|16:50
Rozogi, Rynek|09:50|17:05
Myszyniec, dworzec|10:05|17:20
Łyse|-|17:37
Kadzidło, dworzec|10:25|17:55
Ostrołęka, dworzec|10:50/11:00|18:15/18:45
Młynarze|11:22|-
Różan, Przemysłowa|11:32|19:15
Łaś|11:41|-
Stary Szelków|11:48|19:30
Laski|11:52|-
Pułtusk, Nowy Rynek|12:05|19:45
Legionowo, Sielankowa|12:45|20:25
Warszawa Białołęka-Ratusz|12:57|20:37
Warszawa Rondo Starzyńskiego|13:05|20:45
Warszawa Gdańska|13:10|20:50
Warszawa Centralna|13:20|21:00
Warszawa Zachodnia|13:40|21:05''')
r('Olsztyn','>','c','''Warszawa Zachodnia|10:10
Warszawa Bonifraterska|10:25
Warszawa Rondo Starzyńskiego|10:30
Legionowo, Sielankowa|10:50
Serock, centrum|11:10
Pułtusk, Nowy Rynek|11:35
Maków Mazowiecki, Moniuszki|11:55
Maków Mazowiecki, Przasnyska|11:59
Szczuki, Krasiniec|12:09
Bogate|12:12
Przasnysz, dworzec|12:30
Chorzele, dworzec|13:00
Wielbark, Jagiełły|13:20
Szczytno, dworzec|13:50
Szczytno, Pasymska|13:54
Pasym, Rynek|14:10
Olsztyn, dworzec|14:40''')
r('Olsztyn','<','c','''Olsztyn, dworzec|15:45
Pasym, Rynek|16:18
Szczytno, Pasymska|16:38
Szczytno, dworzec|16:45
Wielbark, Jagiełły|17:05
Chorzele, dworzec|17:25
Przasnysz, dworzec|18:00
Bogate|18:10
Szczuki, Krasiniec|18:12
Maków Mazowiecki, Przasnyska|18:22
Maków Mazowiecki, Moniuszki|18:25
Pułtusk, Nowy Rynek|18:50
Serock, centrum|19:15
Legionowo, Sielankowa|19:35
Warszawa Rondo Starzyńskiego|19:55
Warszawa Gdańska|19:58
Warszawa Centralna|20:10
Warszawa Zachodnia|20:15''')
r('Ostrołęka','>','b b','''Warszawa Zachodnia|07:00|11:40
Warszawa Bonifraterska|07:15|11:55
Warszawa Rondo Starzyńskiego|07:18|11:58
Warszawa Białołęka-Ratusz|07:26|12:06
Legionowo, Sobieskiego|07:36|12:16
Legionowo, Sielankowa|07:38|12:18
Legionowo, osiedle Piaski|07:40|12:20
Zegrze Południowe|07:46|12:26
Zegrze, Juzistek|07:49|12:29
Serock, centrum|07:56|12:36
Pułtusk, Nowy Rynek|08:20/08:25|13:00/13:05
Laski|08:38|13:18
Stary Szelków|08:42|13:22
Łaś|08:48|13:28
Różan, Przemysłowa|08:56|13:36
Młynarze|09:04|13:44
Ostrołęka, Grabowo|09:20|14:00
Ostrołęka, Mostowa|09:23|14:03
Ostrołęka, dworzec|09:25|14:05''')
r('Ostrołęka','<','b b','''Ostrołęka, dworzec|12:30|16:00
Ostrołęka, Grabowo|12:35|16:05
Młynarze|12:51|16:21
Różan, Przemysłowa|12:59|16:29
Łaś|13:07|16:37
Stary Szelków|13:13|16:43
Laski|13:17|16:47
Pułtusk, Nowy Rynek|13:30/13:40|17:00/17:10
Serock, centrum|14:04|17:34
Zegrze, Juzistek|14:11|17:41
Zegrze Południowe|14:14|17:44
Legionowo, osiedle Piaski|14:20|17:50
Legionowo, Sielankowa|14:22|17:52
Legionowo, Sobieskiego|14:24|17:54
Warszawa Białołęka-Ratusz|14:34|18:04
Warszawa Rondo Starzyńskiego|14:42|18:12
Warszawa Gdańska|14:46|18:16
Warszawa Centralna|14:58|18:28
Warszawa Zachodnia|15:04|18:34''')
r('Tomaszów Mazowiecki','>','b b','''Warszawa Zachodnia|12:45|18:15
Babsk|13:40|19:10
Rawa Mazowiecka, dworzec|13:51/13:55|19:21/19:25
Zubki Duże|14:04|19:34
Wólka Jagielczyńska|14:07|19:37
Czerniewice|14:10|19:40
Lechów|14:12|19:42
Emilianów|14:16|19:46
Lubochnia Dworska, Tomaszowska|14:20|19:50
Tomaszów Mazowiecki, dworzec|14:30|20:00
Tomaszów Mazowiecki, Warszawska – Szeroka|14:33|20:03
Tomaszów Mazowiecki, Warszawska – Galeria|14:35|20:05
Tomaszów Mazowiecki, św. Antoniego – PSS|14:36|20:06
Tomaszów Mazowiecki, św. Antoniego – Sikorskiego|14:39|20:09
Tomaszów Mazowiecki, Arena Lodowa|14:41|20:11''')
r('Tomaszów Mazowiecki','<','b b','''Tomaszów Mazowiecki, Arena Lodowa|05:40|15:30
Tomaszów Mazowiecki, św. Antoniego – Głowackiego|05:42|15:32
Tomaszów Mazowiecki, św. Antoniego – DH Tomasz|05:44|15:34
Tomaszów Mazowiecki, Warszawska – Konstytucji 3 Maja|05:45|15:35
Tomaszów Mazowiecki, Warszawska – Grota-Roweckiego|05:46|15:36
Tomaszów Mazowiecki, dworzec|05:52|15:42
Lubochnia Dworska, Tomaszowska|06:01|15:51
Emilianów|06:05|15:55
Lechów|06:10|16:00
Czerniewice|06:12|16:02
Wólka Jagielczyńska|06:15|16:05
Zubki Duże|06:18|16:08
Rawa Mazowiecka, dworzec|06:27/06:30|16:17/16:20
Babsk|06:41|16:31
Warszawa Zachodnia|07:40|17:30''')
if __name__=='__main__':
    import re
    m=lambda s:int(s[:2])*60+int(s[3:]);n=0;S=set()
    for kod,k,dni,l in T:
        for c in range(len(dni)):
            n+=1;p=-1
            for row in l:
                S.add(row[0]);v=row[1+c]
                if v=='-':continue
                for x in v.split('/'):
                    assert re.fullmatch(r'\d\d:\d\d',x),row;assert m(x)>=p,(kod,k,row);
                    if m(x)==p:print('zero',kod,k,row)
                    p=m(x)
    print('kursów',n,'przystanków',len(S))
