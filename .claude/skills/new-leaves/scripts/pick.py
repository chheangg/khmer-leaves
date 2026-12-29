"""Which manuscripts to fetch next: groups the open titles by work, cures, spells and manuals are a group of their own.
python pick.py   needs data/work/ia_list.json (see SKILL.md), writes data/work/groups.json"""
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); S = ROOT + '/data/work/'; os.makedirs(S, exist_ok=True); os.chdir(ROOT)
S_ = S
import json,re,collections,os,random
P=ROOT+'/data/femc_photos/'
have={f.split('-')[0] for d in ('many','new','more') if os.path.isdir(P+d) for f in os.listdir(P+d)}
def n(t):
    t=t if isinstance(t,str) else t[0]
    t=re.sub(r'\(.*?(\)|$)|[\u200b\s.,]','',t); return t
def s(t): # loose spelling
    t=t.replace('ដ្ឋ','ឋ').replace('្ត','្ដ').replace('ត្រៃ្យ','ត្រៃ').replace('ត្រ្យៃ','ត្រៃ').replace('អព្ភី','អភិ').replace('អព្ភិ','អភិ').replace('អភី','អភិ').replace('ូ','ុ').replace('ី','ិ').replace('ឹ','ិ').replace('ឺ','ិ').replace('៊','').replace('៉','').replace('័','').replace('៌','').replace('៏','').replace('៍','').replace('ណ','ន').replace('ំ','ម').replace('្យ','').replace('ឌ','ត').replace('ដ','ត').replace('ទ','ត').replace('្ដ','្ត').replace('្ល្ល','្ល')
    return re.sub(r'(.)្\1',r'\1',t)
# work, kind, patterns (in normal spelling; matched after s())
W='''chronicle|chronicle|ពង្សាវ,ពុង្សាវ,ពុង្សសាវ,មហាវង្ស,ស្ដេចក្មេង,ជិនកាល,ពុទ្ធវង្ស,ពោធិវង្ស
anagatavamsa|chronicle|អនាគតវង្ស,អនាគត្ត់វង្ស,អនាគតទស
champubadi|tale|ជុំពូ,ជម្ពូ,ជុំម្ពូ
chbab-krom|chbab|ច្បាប់ក្រម,ច្បាប់ក្រំម,ច្បាបក្រំម,ក្រិតក្រំម,ច្បាព្វក្រំម
chbab-srei|chbab|ច្បាប់ស្រី,ច្បាបស្រី
chbab-pros|chbab|ច្បាប់ប្រុះ,ច្បាប់ប្រុស,ច្បាបប្រុះ,ឆ្បាប់ប្រុះ
chbab-kerkal|chbab|កេរកាល,កេរ្តិ៍កាល
chbab-kmeng|chbab|ច្បាប់ក្មេង
chbab-kaunchau|chbab|កូនចៅ
chbab-thmei|chbab|ច្បាប់ថ្មី
chbab-peakchas|chbab|ពាក្យចាស់
chbab-reachneti|chbab|រាជនេតិ,រាជ្ជានេត
chbab-trineti|chbab|ត្រីនេតិ
chbab-subhasit|chbab|សុភាសិត
chbab-other|chbab|ច្បាប់,ច្បាប
reamker|reamker|រាមកេរ,រាមកេរ្តិ៍,រាមលក្សណ,រាវណ,ហនុមាន,ពាលី,សុគ្រីព
vessantara|vessantara|វេស្សន្តរ,វេស្សន្ដរ,វេសន្តរ,មហាជាតក,មហាជាតិ
vess-jujaka|vessantara|ជុចក,ជុច,ជូជក
vess-jali|vessantara|ជាលី,គាថាពាន់
vess-kan|vessantara|ទសពរ,ហិមពាន្ត,ហេមពាន្ត,ទានខាន់,ទានកណ្ឌ,វនបវេស,វនុប្បវេស,ចុល្លពន,ចុលពន,មហាពន៨,កុមារបព៌,មទ្រី,សក្កបព៌,មហារាជ,ឆក្សត្រ,នគរកណ្ឌ
temiya|jataka|តេមិយ,តេមេ,តេម៉ែ
mahajanaka|jataka|ជីនុក,មហាជនក,ជិនុក
suvannasama|jataka|សុវណ្ណសាម,សុពារសិយាម,សុពារស្យិាម,សាម្បិន
nemi|jataka|និម្មរាជ,និមរាជ,នេមិ
mahosadha|jataka|មហោសថ,មហោសុថ
bhuridatta|jataka|ភូរិទត្ត
canda|jataka|ចន្ទកុមារ,ចន្ទកុម៉ា
narada|jataka|នារទ
vidhura|jataka|វិធូរ,ពិធូរ,ព្យធូរ
dasajataka|jataka|ទសជាតក,ទសជាត
chaddanta|jataka|ឆទ្ទន្ត
sudhana|jataka|សុធន
maranamata|jataka|មរណមាតា,មរណមាត្តា
pannasajataka|jataka|បញ្ញាសជាតក
jataka-other|jataka|ជាតក
preah-chinavong|tale|ជិនវង្ស
vorvong-sorvong|tale|វរវង្ស
hangsayon|tale|ហង្សយន្ត,ហង្សយ័ន្ត
sang-selachey|tale|សិលជ័យ,ស្ងាំសិល,សាងសីលជ
subin-kumar|tale|សុបិន
bhin-sovann|tale|ភិនសុវណ្ណ,ភិនសូវណ្ន
lin-thong|tale|លិនថោង
sokunthong|tale|គុនថោង,គន្ធថោង
champathong|tale|ចំប៉ាថោង,ចម្ប៉ា,ចំម្ប៉ា
tossavong|tale|ទសវង្ស,ទេវវង្ស
laksanavong|tale|លក្ខិណវង្ស,លក្សណវង្ស,លក្ខ្សិន្នវង្ស,ល័ក្ខសិន្នវង្ស,លក្ខិណាវង្ស,លក្សិណវង្ស
krong-supeamit|tale|សព្ភមិត,សព្វមិត,សុភមិត
chau-om|tale|ចៅឱម
chau-krapeu|tale|ចោវក្រពត,ចៅក្រព
chau-other|tale|ចៅ,ចោវ
sovannahong|tale|សុវណ្ណហង្ស,សុវណ្ណហុង,សូវាន្នហុង,សូរវាន្នហុង
kangkap|tale|កងកប
pimpea|tale|ពិម្ពាភិលាព,ពិម្ពា
puthisen|tale|ពុទ្ធិសែន,រថសែន,កង្រី
dukkata|tale|ទុគ្គត
mea-yoeng|tale|មាយើង
makhabucha|buddha-life|មាឃ,វិសាខ
tumteav|tale|ទុំទាវ
preah-vong|tale|វង្ស
srivijaya|tale|ស្រីវិជ័យ
sasa|tale|សាស្ត្រា
ka-ek|lboek|ក្អែក
kdam|lboek|ក្ដាម
tonsay|lboek|ទន្សាយ
lboek|lboek|ល្បើក,ល្បើត
swa|lboek|ស្វា
kaki|tale|កាកី
thmenhchey|tale|ធ្នេញជ័យ,ធ្នេញជៃ,ធ្នេញ្ជៃ
milinda|sutta|មិលិន្ទ,មាលិន,មិលិន
law|law|រាជក្រឹត,ធម្មសាស្ត្រ,ព្រះរាជក្រម,អាជ្ញា
chronicle|chronicle|ពង្សាវតារ,ពង្សាវត្តារ,រាជពង្ស,មហាវង្ស,រឿងព្រះរាជ,ព្រះបាទនរោត្តម,ស្ដេចក្មេង,ជិនកាល
anagatavamsa|chronicle|អនាគតវង្ស
asokavamsa|chronicle|អសោក
an-pnuos|anisang|សង្សផ្នួស,សង្សផ្នូស,សង្ឃផ្នួស,បព្វជ្ជា
an-khmaoch|anisang|សង្សខ្មោច,សង្ឃខ្មោច
an-bangkon|anisang|បង្គន់,បង្គុន
an-bon|anisang|ចំម្លងបុន,ចម្លងបុណ្យ
an-bin|anisang|សង្សបិណ្ឌ,មហាបិណ្ឌ,មហាបិន
an-khsach|anisang|ខ្សាច់,ខ្សេច,ខ្សាច
an-kathin|anisang|កថិន,កឋិន,ក៊ថិន,កាថិន
an-thom|anisang|ធម្មគោរព,ធម្មគោរុ
an-sabbadan|anisang|សព្វទាន,សប្បទាន
an-sabbasut|anisang|សង្សសព្វសូត្រ
an-other|anisang|អានិសង្ស,អានិស័ង្ស,អនិសង្ស,អន្នីសឃ,អនិសង្ឃ,អន្និសង្ឃ,អានិសង្ឃ
matugun|sutta|មាតុគុណ,មាតុគុន,មាត្តុគុន
bitugun|sutta|បិតុគុណ,បិតុគុន
nibbana|sutta|និព្វាន,និពាន
mangala|sutta|មង្គលសូត្រ,មង្គល្លសូត្រ,មង្គលសូត
mangaladipani|sutta|ទីបនី,ទិប្បនី,ទិព្វនី,ទិព្ភនី
satipatthana|sutta|សតិមហាប,មហាសតិ,សត្តិមហា,មហាសត្តិ,សតិបដ្ឋាន,សត្តិបដ្ឋាន,សតិព្រះមហា
mahasamaya|sutta|មហាសមយ,មហាសម័យ,មហាស្មៃ
isigili|sutta|ឥសិគិលិ,ឥសីគិលី
girimananda|sutta|គិរិមានន្ទ
dhammacakka|sutta|ធម្មចក្ក,ធម្មចក្ខ,ធម្មចក
tirokudda|sutta|តិរោកុឌ្ឌ
atanatiya|sutta|អាដានាដិយ
anatta|sutta|អនត្តលក្ខណ
paritta|sutta|បរិត្ត,ភាណវារ
pahum|sutta|ពាហុំ
bhogakula|sutta|ភោគកុល
parabhava|sutta|បរាភវ
canda-giri|sutta|ចន្ទសុកគិរី
bojjhanga|sutta|ពោជ្ឈង្គ
dasadhamma|sutta|ទសធម្ម
petavatthu|sutta|បេត្តវត្ថុ,បេតវត្ថុ,បេត្តវិនី,បេតវេណី,ភេតនរគរ
vimana|sutta|វិមាន
anguttara|sutta|អង្គុត្តរ,ទីឃនិកាយ,មជ្ឈិម,សំយុត្ត
ariyasacca|sutta|អរិយសច្ច
ariyapuggala|abhidhamma|អរិយបុគ្គល,អរិយ្យបុគ្គល
dhammapada|sutta|ធម្មបទ
sammasambodhi|buddha-life|សម្ពោធ,បឋមត្រាស់
buddhaghosa|buddha-life|ពុទ្ធឃោស,ពុទ្ធប្រវត្តិ,ពុទ្ធបវត្ត
vingsung|buddha-life|វិងស៊ុង,វឹងស៊ុង
mahabandha|buddha-life|មហាពន្ធ,មារពាន្ធ,មាពាន្ធ
trailokya|cosmology|ត្រៃភូម,ត្រៃលោក,លោកវិថាន,លោកវិតថាន
trailakkhana|kammatthan|ត្រៃលក្ខ,ត្រៃល័ក្ខ
kammatthan|kammatthan|កម្មដ្ឋាន
abh-traitrung|abhidhamma|អភិធម្មត្រៃ,អភិធម៌ត្រៃ
vipassana|kammatthan|វិបស្សនា
nokor-kay|kammatthan|នគរកាយ,កាយនគរ,មូលនគរ
jhana|kammatthan|ធម្មឈាន,ជ្ឈាន
dhammatrai|kammatthan|ធម្មត្រៃ,ធម្មត្រាស
visuddhimagga|kammatthan|វិសុទ្ធិមគ្គ
metta|kammatthan|មេត្តាភាវនា,មេត្រី,មេត្តិ
sangayana3|vinaya|សង្គាយនាគ្រែ៣,ទេសនាគ្រែ៣
sangayana5|vinaya|សង្គាយនាគ្រែ៥,ទេសនាគ្រែ៥
sangayana|vinaya|សង្គាយនា
patimokkha|vinaya|បាដិមោក្ខ,បាតិមោក្ខ,បដិមោក្ខ
sikkhapada|vinaya|សិក្ខាបទ
parivasa|vinaya|បរិវាស
anagaravinaya|vinaya|អនាគារវិន័យ
sila|vinaya|សុទ្ធសីល,សុទ្ធិសីល,ធុតង្គ
adikamma|vinaya|អាទិកម្ម,បាចិត្ត,មហាវគ្គ,ចុល្លវគ្គ,បរិវារ
bopvasikkha|vinaya|បុព្វសិក្ខា
vinaya|vinaya|វិន័យ,វិនយ
upasampada|vinaya|ឧបសម្បទា,បំបួស,បវារណា
kaccayana|grammar|កច្ចាយ,អាខ្យាត,ឧណាទិ,បាលប្បពោធ
abhidhamma9|abhidhamma|អភិធម្ម៩,៩បរិច្ឆេទ
abhidhamma7|abhidhamma|អភិធម្ម៧,៧គម្ពីរ
abh-traitrung|abhidhamma|អភិធម្មត្រៃ
patthana|abhidhamma|មហាបដ្ឋាន,មហាបថ្ថាន
sangani|abhidhamma|សង្គណី,សង្គនី,សង្ខនី
vibhanga|abhidhamma|វិភង្គ
dhatukatha|abhidhamma|ធាតុកថា,ធាតុកថ្ថា
puggala|abhidhamma|បុគ្គលប
kathavatthu|abhidhamma|កថាវត្ថុ,កថ្ថាវត្ថុ
yamaka|abhidhamma|យមក,យមគ្គ
paticca|abhidhamma|បដិច្ចស,អវិជ្ជា
dhammadhatu|abhidhamma|ធម្មធាតុ
abhidhamma|abhidhamma|អភិធម្ម
sarattha|sutta|សារសង្គហ,សារត្ថសង្គហ,វិវិធធម្ម
mahavipaka|sutta|មហាវិបាក
anantagun|sutta|អនន្ទគុ,អនន្តគុ
buddhagun|sutta|ពុទ្ធគុ,គុណកែវបិដក,គុនកែវបីដក
pakavatt|vinaya|បកវត្ត
sutta-other|sutta|សូត្រ,សូត្ត,សុត្ត,សុតន្ត'''
W=[(a,b,[s(n(x)) for x in c.split(',')]) for a,b,c in (l.split('|') for l in W.split('\n'))]
CAP={'chbab-other':9,'jataka-other':12,'lboek':9,'an-other':15,'sutta-other':14,'preah-vong':12,'chau-other':8,'vess-kan':6,'chronicle':8,'law':8,'sangayana3':3,'dhammapada':4,'craft':400}
ok_words=[s(x) for x in ('អវិជ្ជា','ហង្សយន្ត','ហង្សយ័ន្ត','មហាជាតិ')]
MED=['ថ្នាំ','ថ្នាម','តម្រា','តំរា','រោគ','ជំងឺ','ឱសថ','ដម្ងឺ','កុមារអាឡ','ពិសពុល']
MAG=['មន្ត','រម្ងាប','រំងាប','យន្ត','យ័ន្ត','យ័ន្ដ','អាគម','វិជ្ជា','ធ្នូ','គាថាអា','គ្រោះ','យាម','មើល','ទាយ','សាបព','បណ្ដាសា','កាឡកិណី','រាសី','ហោរា','អារក្ខ','ខ្មោចព្រាយ','ស្នេហ៍','កាត់ឆុត','សំពៅ','ក្រឡា','ពិធី','សែន','លាបាប','ទីពិសា','ជីវិទាន','ជិវិទាន','មហាមេឃ','នគរធាន','ឧណ្ហ','អាធារណ','ទំនា','ទុំនា','តារតក់','ខ្វាន់','សិទ្ធិការ','សិទ្ធីការ','សិទ្ធការ','ទីនាំង','ឱង្កា','អាគ្នេយ','ជីពចរ','ជីបចរ','សម្ពង្ស','ចេកមាស','សំម្នែហ','ដង្ហើមរស់','វិវាទ្ទ','អុជ','ដាំដើមឈើ','ក្រុងពាលី','ហ៊ានប៊ុន','ធជគ្គកម្ម','សព្វវិធ្យា']
def craft(t):  # cures, spells, fortune-telling, manuals: wanted like any other book (the owner's decision, 29 Dec 2026)
    for w in ('អវិជ្ជា','ហង្សយន្ត','ហង្សយ័ន្ត','សុពារស្យិាម'): t=t.replace(w,'')
    if any(w in t for w in MED): return 'medicine'
    if any(w in t for w in MAG): return 'magic/divination'
    if t.startswith('ក្បួន') : return 'manual (kbuon)'
AN=[('an-pnuos','ផ្នួស ផ្នូស ភ្នួ'),('an-khmaoch','ខ្មោច'),('an-bangkon','បង្គន់ បង្គុន'),('an-bin','បិណ្ឌ បិន បីន'),('an-khsach','ខ្សាច ខ្សេច ខ្សែច'),('an-kathin','កថិន កឋិន ក៊ថិន កូថឹន កាថិន កថើន'),('an-tripitaka','បិដក បីដក'),('an-sabbadan','ទាន'),('an-sabbasut','សព្វសូត'),('an-sema','សិម្មារ សេម្ម សេម៉ារ'),('an-thom','ធម្ម')]
def kind(t):
    u=s(t)
    if re.match('(អានិ|អនិ|អន្និ)(ស|ឥស)',u):
        for a,c in AN:
            if any(s(x) in u for x in c.split()): return a,'anisang'
        return 'an-other','anisang'
    for a,b,c in W:
        if any(x and x in u for x in c): return a,b
def load():
    d=json.load(open(S_+'ia_list.json'))['response']['docs']; out=collections.OrderedDict()
    for x in d: out[x['identifier'][6:]]=x['title'] if isinstance(x['title'],str) else x['title'][0]
    return out
if __name__=='__main__':
    D=load(); left=collections.Counter(); G=collections.defaultdict(list); un=collections.Counter(); already=0; notcol=0
    for i,raw in D.items():
        if not i.startswith('1FEMC03'): notcol+=1; continue
        if i in have: already+=1; continue
        t=n(raw); r=craft(re.sub('[\u200b\\s]','',raw))
        k=kind(t) or (r and ('craft',r))
        if not k: un[t]+=1; continue
        G[k].append((i,raw))
    print('have',already,'film',notcol,'left',left,'unclassified',sum(un.values()))
    random.seed(11); order=[]
    for (a,b),v in G.items():
        random.shuffle(v); 
        seen=collections.Counter(); w=[]; rest=[]
        for i,raw in v: # different first, spread over id hundreds
            (w if seen[i[:8]]==0 else rest).append((i,raw)); seen[i[:8]]+=1
        order.append((a,b,w+rest))
    print(len(G),sum(min(CAP.get(a,3),len(v)) for (a,b),v in G.items()))
    c=collections.Counter()
    for (a,b),v in G.items(): c[b]+=min(CAP.get(a,3),len(v))
    print(c); print({a:len(v) for (a,b),v in G.items()})
    json.dump({'groups':order,'left':left},open(S_+'groups.json','w'),ensure_ascii=False)
    print(' | '.join(k[:30] for k,_ in un.most_common(420)))
    for g in ('sutta-other','jataka-other','preah-vong','chau-other','an-other','chbab-other','lboek','law','chronicle','reamker','vess-kan','swa','sasa'):
        print('##',g,[n(r)[:26] for (a,b),v in G.items() if a==g for i,r in v][:35])
