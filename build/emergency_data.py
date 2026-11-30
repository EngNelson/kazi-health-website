"""Emergency-number dataset for the Kazi Health emergency finder.

Numbers come from the public reference list "List of emergency telephone numbers" (Wikipedia), read 2026-10-22.
It is crowd-sourced, so every number is shown as "confirm locally". Crisis lines with ok=True were checked
against the page named in `src` on 2026-10-22.

Row: ISO|general|police|ambulance|fire|other     (lists comma separated; other = key:number;key:number)
"""
import json

CHECKED = "2026-10-22"
REFERENCE_TITLE = "List of emergency telephone numbers (Wikipedia)"
REFERENCE_URL = "https://en.wikipedia.org/wiki/List_of_emergency_telephone_numbers"
ITU_REFERENCE_TITLE = "ITU-T E.129 national-only important numbers"
ITU_REFERENCE_URL = "https://www.itu.int/net/itu-t/inrdb/e129_important_numbers.aspx"

ROWS = {
"africa": """
DZ||1548|14||gendarmerie:1055
AO||113|112,116|115|
AC||999|||
BJ||117|112|118|
BI||117|112|118|
BW||999|997|998|mobile:112
BF||17|112|18|
CM|112|117|119|118|
CV||132|130|131|
CF||117|1220|118|
TD||17|2251-4242,2251-1237|18|
KM||17|772-03-73,773-26-04|18|
CG||117||118|
CD|112||118||
DJ||17|19|18|
EG||112,122|123|180|tourist:126;traffic:128;mobile:112
GQ||114|115|112|traffic:116
ER|112|113|114|116|traffic:115
SZ||999|977|933|
ET|911|991|907|939|traffic:945
GA||1730|1300|18|
GM||117,112|116|118|
GH|112|191|193|192|
GN||117|18|442-020|coast:19
GW|112|117|119|118|
CI||110,111,170|185|180|
LR|911||||
KE|112,999,911||||
LY||1515|193||
LS||123|121|122|
MG||117|124|118|traffic:3600
MW||997|998|999|police:990
ML||17|15,112|18,112|
MR||117|101|118|gendarmerie:116;traffic:119
MU|112|999|114|115,995|
YT|112|17|15|18|
MA||19|15||gendarmerie:177
MZ||119|117|198|
NA||10111|||
NE||17|15|18|
NG|112||||
RE|112|17|15|18|
RW|112||912||traffic:113
SH||999|||
ST|112||||
SN||17|18|1515|
SC|112,999|133|151||
SL||019|999||
SO||888|999|555|traffic:777
ZA||10111|10177||mobile:112;capetown:107
SD||999|||traffic:777777
SS||999|||
TZ|112|999|114|115|health:199
TG||117|8200|118|
TA||999|911|999|
TN||197|190|198|nationalguard:193
UG|112|999|911|999|
EH||150|||
ZM|112|999,911|992|993|
ZW|112|999,995|994|993|
""",
"americas": """
CA|911||||crisis:988
MX|911||||
PM|112|17|15|18|
US|911||||crisis:988
BZ|911||||
CR|911||||mobile:112
SV||911|132|913|
GT||110|122,123,1554||
HN||911|195|198|
NI||118|128|115|
PA|911|104||103|
AR|911|101|107|100|civil:103;coast:106
BO|911|110|118|119|civil:114
BR||190|192|193|crisis:188
CL||133|131|132|
CO|123|112|125|119|
EC|911|101|131|102|
FK|112,999||||
GF|112|17|15|18|
GY|911||913|912|dv:914
PY|911|912|141|132|rescue:131
PE|911|105|106|116|civil:115;dv:100
GS||999|||
SR||115|113|110|
UY|911|109|105|104|
VE|911,171||||
AI|911||||
AG|911,999||||
AW|911||||
BS|911,919||||mobile:112
BB||211|511|311|
BM|911||||
VG|911,999||||
BQ|911||||
KY|911||||
CU||106|104|105|
CW|911||910,912|911|
DM|999||||
DO|911||||
GD|911||||
GP|112|17|15|18|
HT||114|116|115|
JM||119|110||
MQ|112|17|15|18|
MS|911,999||||
PR|911||||
BL||17||18|
KN|911||||
LC|911,999||||
MF||17|15|18|
VC|999,911,112||||
SX|911||912|919|
TT|999,911||811|990|
TC|911||||
VI|911||||
""",
"asia": """
AF||119|112|119|
BH|999||||mobile:112;traffic:199;coast:994
BD|999||||health:16263;dv:109
BT||113|112|110|
IO|112,999||||
BN||993|991|995|rescue:998
KH||117|119|118|child:1280
CN||110|120|119|traffic:122;coast:95110
CX|000||||
CC|000||||
TL|112||||
HK|999||||mobile:112
IN|112|100|108|101|child:1098;dv:181;tourist:1363;crisis:14416
ID|112|110|118,119|113,1131|rescue:115;crisis:1500 454
IR||110|115|125|
IQ|112,911|104|122|115|
IL||100|101|102|mobile:112;child:105
JP||110|119||coast:118
JO|911||||mobile:112
KZ|112|102|103|101|
KR||112|119||
KW|112||||
KG|112||||
LA||191|195|190|
LB|112,999|160|140|175|civil:125
MO|999||||mobile:112
MY|999||||mobile:112
MV|911|119|100|118|coast:191
MN|105|102|103|101|
MM|999|199|192|191|
NP||100|102|101|traffic:103;mobile:112
OM|9999||||mobile:112
PK||15|115,1122|16|mobile:112;traffic:1915;tourist:1422;child:1121
PS||100|101|102|
PH|911||||mobile:112;child:163
QA|999||||mobile:112
SA|911|999|997|998|traffic:993
SG||999|995||mobile:112
LK||119|110||
SY||112|110|113|traffic:115
TW||110|119||dv:113;coast:118
TJ|112|102|103|101|
TH||191|1669|199|mobile:112;tourist:1155
TR|112|153|||poison:114;child:183;health:184
TM||02|03|01|
AE||999|998|997|coast:996
UZ||102|103|101|
VN||113|115|114|child:111;rescue:112
YE||194|191||
AM|112,911|102|103|101|rescue:108
AZ|112|102|103|101|
""",
"europe": """
AL||129|127|128|traffic:126;coast:125;mobile:112
AD||110|116|118|rescue:112
AT|112|133|144|122|rescue:140;crisis:142;child:147;poison:01 406 43 43
BY||102|103|101|
BE|112|101|112||
BA||122|124|123|civil:121
BG|112|166|150|160|
HR|112|192|194|193|coast:195
CY|112|199|||rescue:1441;poison:1401
CZ|112|158|155|150|rescue:1210
DK|112||||
EE|112||||
FO|112||||
FI|112||||health:116117;poison:0800 147 111
FR|112|17|15|18|deaf:114;child:119;missing:116000;coast:196;crisis:3114
GE|112||||
DE|112|110|112||health:116117
GI|112,199,999||||
GR|112|100|166|199|coast:108;child:1056;missing:116000
GL|112||||
GG|112,999||||
HU|112|107|104|105|
IS|112||||
IE|112,999||||crisis:116123
IM|112,999||||
IT|112|113|118|115|child:114;dv:1522;coast:1530
JE|112,999||||
XK||192|194|193|
LV|112|110|113||
LT|112|022|033|011|
LI||117|144|118|
LU|112|113|||
MT|112||||
MD|112||||
MC||17|112,18|112,18|
ME|112|122|124|123|coast:129
NL|112||||crisis:0800 0113;child:0900 123 12 30
MK|112|192|194|193|
NO|112|112|113|110|coast:120;child:116111;health:116117
PL|112|997|999|998|
PT|112||||
RO|112||||
RU|112|102|103|101|
SM|112,113||118|115|
RS|112|192|194|193|civil:1985
SK|112|158|155|150|
SI|112|113|112||
ES|112||||health:061
SE|112||||health:1177
CH||117|144|118|crisis:143;child:147;poison:145;rescue:1414
UA|112|102|103|101|
GB|999,112||||health:111;crisis:116123
VA|112||||
""",
"oceania": """
AS|911||||
AU|000||||mobile:112
CK|999||||
FJ|911|917||910|
PF|112|17|15|18|
GU|911||||
KI|100,999|192|194,195|193|
MH|911||||
FM|911||||
NR||110|111|112|
NC|112|17|15|18|
NZ|111||||
NU||+683 4333|+683 4202|+683 4133|
MP|911||||
PW|911||||
PG||112|111|110|
WS|999|995|996|994|
SB|911,999|999|111|988|
TK||+690 2116|+690 2112||
TO|911|922|933|999|
TV|911||||
VU||111|112|113|
WF||15|||
""",
}

CRISIS = {
 "US": [dict(en="988 Suicide & Crisis Lifeline", fr="988 Suicide & Crisis Lifeline", num="988", text="988",
             chat="https://988lifeline.org", hrs="24/7", ok=True, src="https://www.samhsa.gov/sites/default/files/988-factsheet.pdf")],
 "CA": [dict(en="988 Suicide Crisis Helpline", fr="988 Ligne d’aide en cas de crise suicidaire", num="988", text="988", hrs="24/7", ok=False, src="")],
 "GB": [dict(en="Samaritans", fr="Samaritans", num="116 123", hrs="24/7", free=True, ok=True,
             src="https://www.samaritans.org/samaritans-cymru/about-samaritans-cymru/cymru-contact/")],
 "IE": [dict(en="Samaritans", fr="Samaritans", num="116 123", hrs="24/7", ok=False, src="")],
 "FR": [dict(en="3114, national suicide prevention line", fr="3114, numéro national de prévention du suicide",
             num="3114", hrs="24/7", free=True, ok=True, src="https://www.sante.fr/le-numero-national-de-prevention-du-suicide-0")],
 "AU": [dict(en="Lifeline", fr="Lifeline", num="13 11 14", text="0477 13 11 14",
             chat="https://www.lifeline.org.au/crisis-support/", hrs="24/7", ok=True, src="https://www.lifeline.org.au/crisis-support/")],
 "NZ": [dict(en="1737, Need to talk?", fr="1737, Need to talk ?", num="1737", text="1737", hrs="24/7", free=True,
             ok=True, src="https://healthpoint.co.nz/mental-health-addictions/mental-health/1737-need-to-talk/")],
 "IN": [dict(en="Tele-MANAS", fr="Tele-MANAS", num="14416", num2="1800 891 4416", hrs="24/7", free=True, ok=True,
             src="https://iitk.ac.in/counsel/TeleManas.php")],
}

KEYS_OK = {"mobile","police","ambulance","fire","traffic","coast","child","crisis","dv","poison","tourist",
           "rescue","health","missing","deaf","civil","gendarmerie","capetown","nationalguard"}


def split(v):
    return [x.strip() for x in v.split(",") if x.strip()]


def build():
    out = {}
    for region, block in ROWS.items():
        for line in block.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            assert len(parts) == 6, line
            iso, g, p, a, f, o = [x.strip() for x in parts]
            rec = {"r": region}
            for k, v in (("g", g), ("p", p), ("a", a), ("f", f)):
                if split(v):
                    rec[k] = split(v)
            if o:
                oo = []
                for pair in o.split(";"):
                    k, n = pair.split(":", 1)
                    assert k.strip() in KEYS_OK, (iso, k)
                    oo.append([k.strip(), n.strip()])
                rec["o"] = oo
            if iso in CRISIS:
                rec["c"] = [{k: v for k, v in c.items() if v != ""} for c in CRISIS[iso]]
            assert iso not in out, iso
            out[iso] = rec
    for iso in CRISIS:
        assert iso in out, iso
    return out


if __name__ == "__main__":
    d = build()
    print(len(d), "countries")
