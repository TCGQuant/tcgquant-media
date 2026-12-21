import json,re
d=json.load(open('raw.json'))
def era(n):
    if n.startswith('ME'): return 'Mega Evolution'
    if n.startswith('SV'): return 'Scarlet & Violet'
    if n.startswith('SWSH') or n in('Shining Fates',"Champion's Path",'Celebrations','Pokemon GO'): return 'Sword & Shield'
    if n.startswith('SM') or n in('Hidden Fates','Shining Legends','Dragon Majesty','Detective Pikachu'): return 'Sun & Moon'
    if n.startswith('XY') or n in('Generations','Double Crisis'): return 'XY'
    if n in('Black and White','Emerging Powers','Noble Victories','Next Destinies','Dark Explorers','Dragons Exalted','Boundaries Crossed','Plasma Storm','Plasma Freeze','Plasma Blast','Legendary Treasures','Dragon Vault'): return 'Black & White'
    if n.startswith('EX '): return 'EX era'
    if n in('Diamond and Pearl','Mysterious Treasures','Secret Wonders','Great Encounters','Majestic Dawn','Legends Awakened','Stormfront','Platinum','Rising Rivals','Supreme Victors','Arceus'): return 'Diamond & Pearl'
    if n in('HeartGold SoulSilver','Unleashed','Undaunted','Triumphant','Call of Legends'): return 'HeartGold SoulSilver'
    return 'WOTC vintage'
def cset(n):
    n=re.sub(r'^(SWSH\d*|SV\d*|ME\d*|OP\d+(-EB\d+)?|EB\d+|PRB\d+): ','',n); n=re.sub(r'^(XY|SM) - ','',n)
    return n.replace('SM Base Set','Sun & Moon').replace('XY Base Set','XY').replace(' Base Set','') if n not in('Base Set','Base Set (Shadowless)','Base Set 2') else n
items=[]
ALT={'Black and White':98552}
extra={91594:('XY - Flashfire','Flashfire Booster Box'),111278:('XY - BREAKpoint','BREAKpoint Booster Box'),624679:('SV10: Destined Rivals','Destined Rivals Booster Box'),624675:('SV10: Destined Rivals','Destined Rivals Pokemon Center Elite Trainer Box'),624676:('SV10: Destined Rivals','Destined Rivals Elite Trainer Box'),
97747:('XY Base Set','XY Elite Trainer Box [Xerneas]'),97748:('XY Base Set','XY Elite Trainer Box [Yveltal]'),120697:('XY - Steam Siege','Steam Siege Elite Trainer Box'),95284:('XY - Furious Fists','Furious Fists Elite Trainer Box'),118331:('XY - Fates Collide','Fates Collide Elite Trainer Box'),97786:('XY - Phantom Forces','Phantom Forces Elite Trainer Box'),97762:('XY - Primal Clash','Primal Clash Elite Trainer Box [Groudon]'),97763:('XY - Primal Clash','Primal Clash Elite Trainer Box [Kyogre]'),100495:('XY - Ancient Origins','Ancient Origins Elite Trainer Box'),
98593:('Arceus',0),98548:('Emerging Powers',0),98552:('Black and White',0),107597:('Base Set (Shadowless)','Base Set Booster Box (Shadowless)'),98539:('Next Destinies',0),285314:('Gym Challenge',0),98592:('Platinum',0),208708:('Gym Heroes',0),98571:('Noble Victories',0),107610:('Base Set 2',0),185731:('Base Set',0),107600:('Fossil',0),98572:('Plasma Blast',0),107599:('Jungle',0),563755:('Neo Destiny',0),193335:('Neo Genesis',0),209437:('Team Rocket',0),98524:('Diamond and Pearl',0),98551:('EX Team Magma vs Team Aqua',0),98544:('Great Encounters',0),98596:('EX Hidden Legends',0),98520:('Dark Explorers',0),98523:('EX Holon Phantoms',0),98547:('EX Emerald',0),691155:('Legendary Collection',0),98555:('Boundaries Crossed',0),98945:('EX FireRed & LeafGreen',0),98568:('Secret Wonders',0),98527:('Plasma Storm',0),98584:('Majestic Dawn',0),98576:('EX Unseen Forces',0),98563:('EX Deoxys',0),98943:('EX Delta Species',0),98532:('EX Dragon Frontiers',0),634445:('Neo Revelation',0),98575:('Supreme Victors',0),98518:('EX Dragon',0),98514:('Call of Legends',0),98536:('Legends Awakened',0),98559:('EX Ruby and Sapphire',0),98528:('EX Power Keepers',0),98564:('EX Sandstorm',0),98580:('Legendary Treasures',0),98588:('Stormfront',0),98531:('HeartGold SoulSilver',0),98556:('EX Legend Maker',0),98535:('Triumphant',0),98579:('EX Team Rocket Returns',0),98567:('EX Crystal Guardians',0),98587:('Undaunted',0),98583:('Unleashed',0),98543:('Rising Rivals',0),98540:('Dragons Exalted',0)}
seen=set()
def sealed(pid,game,st,name,price):
    if pid in seen or pid in(738951,678555,670607,637417,679564,732728,123741*0): return
    kind='Booster box' if 'Booster Box' in name else 'Elite Trainer Box' if 'Elite Trainer' in name else 'Booster bundle' if 'Bundle' in name else 'Collection box'
    if kind=='Collection box' and not re.search('Ultra-Premium|Super-Premium',name): return
    seen.add(pid); name=re.sub(r' \((Exclusive|LGS|International Version)\)','',name).replace(' - Booster',' Booster').replace('Pokemon Center Elite','PC Elite')
    if not name.startswith(('Elite',)): pass
    else: name=cset(st)+' '+name
    items.append(dict(id=str(pid),n=name,g=game,k=kind,s=cset(st),e=era(st) if game=='Pokemon' else 'One Piece',p=price))
for k,g in(('ps','Pokemon'),('oss','One Piece')):
    for n,r in d[k]:
        for i,x,p in r: sealed(i,g,n,x,p)
for i,(s,x) in extra.items(): sealed(i,'Pokemon',s,x or cset(s)+' Booster Box',None)
modern={'Mega Evolution','Scarlet & Violet','Sword & Shield','Sun & Moon','XY'}
for k,g in(('pc','Pokemon'),('oc','One Piece')):
    for n,r in d[k]:
        e=era(n) if g=='Pokemon' else 'One Piece'
        lim=12 if g=='One Piece' else 8 if e in modern else 5
        c=0
        for i,x,p,rar,num in r:
            if c>=lim or i in seen: continue
            if g=='Pokemon' and (rar in('Code Card',None) or re.search(r'Code|Jumbo|\[|Error|No Symbol|Staff|Prerelease|Cosmos',x)): continue
            seen.add(i); c+=1
            nm=re.sub(r' - [\w/]+( |$)',' ',x).strip()
            items.append(dict(id=str(i),n=nm,g=g,k='Card',s=cset(n),e=e,p=p,r=rar,num=num))
json.dump(items,open('items.json','w'),ensure_ascii=False)
from collections import Counter
print(len(items),Counter((i['g'],i['k']) for i in items)); print([i['n'] for i in items if i['k']=='Card'][:40])
