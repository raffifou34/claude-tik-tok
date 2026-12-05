# Wallet p1 : words.json EN reconstruit a la main depuis les sous-titres incrustes lus image par image (Whisper bloque).
import json,sys
D=sys.argv[1]
# (start, text) chunks; None text = blank
C=[(0.2,"You just"),(0.4,"found a"),(0.8,"wallet on"),(1.2,"the last"),(1.6,"train home,"),(2.2,"and there's"),(2.6,"eight"),(2.8,"hundred"),(3.0,"pounds in"),(3.4,"cash"),(3.8,"inside."),(4.3,None),
(4.4,"Nobody saw"),(5.0,"you pick"),(5.4,"it up."),(5.8,None),
(6.2,"Eight"),(6.4,"hundred is"),(6.8,"exactly"),(7.2,"what you"),(7.6,"owe in"),(7.8,"rent."),(8.3,None),
(8.4,"And your"),(8.6,"landlord"),(9.0,"says if"),(9.6,"he doesn't"),(10.0,"have it"),(10.2,"by Friday,"),(11.2,"you're out."),(11.5,None),
(12.0,"Your"),(12.2,"daughter"),(12.4,"has already"),(12.8,"started"),(13.0,"packing her"),(13.6,"toys."),(14.0,None),
(14.4,"There's a"),(14.8,"driving"),(15.0,"licence in"),(15.6,"the wallet"),(15.8,"too."),(16.1,None),
(16.8,"The owner"),(17.2,"lives up"),(17.6,"on the"),(17.8,"hill,"),(18.0,"in a"),(18.2,"mansion"),(18.4,"behind big"),(19.0,"iron gates."),(19.5,None),
(20.4,"He'd"),(20.6,"probably"),(20.8,"never even"),(21.4,"miss it."),(21.7,None),
(22.2,"So you"),(22.6,"walk up"),(22.8,"there,"),(23.4,"just to"),(23.8,"see."),(24.0,None),
(24.6,"But taped"),(25.0,"to his"),(25.2,"gates is"),(25.6,"a bailiff's"),(26.0,"notice."),(26.3,None),
(26.6,"He's about"),(27.0,"to lose"),(27.2,"his house,"),(27.8,"just like"),(28.2,"you."),(28.5,None),
(29.0,"That cash"),(29.4,"might be"),(29.8,"all he"),(30.0,"has left."),(30.5,None),
(31.2,"If you"),(31.4,"keep it,"),(32.0,"your"),(32.2,"daughter"),(32.4,"keeps her"),(32.8,"home."),(33.0,None),
(33.2,"If you"),(33.4,"give it"),(33.8,"back,"),(34.2,"he might"),(34.4,"keep his."),(35.0,None),
(35.6,"So,"),(36.0,None),(36.2,"standing at"),(36.6,"his gate"),(36.8,"tonight,"),(37.2,None),(37.4,"do you"),(37.6,"post it"),(38.0,"through,"),(38.2,"or take"),(38.8,"it home?"),(40.28,None)]
W=[]
for i,(t,txt) in enumerate(C):
    if txt is None: continue
    e=C[i+1][0]; ws=txt.split(); d=(e-t)/len(ws)
    if C[i+1][1] is None: e=e
    for j,w in enumerate(ws): W.append([round(t+j*d,3),round(t+(j+1)*d,3),w])
json.dump(W,open(f"{D}/words.json","w"))
lines,cur=[],[]
for w in W:
    cur.append(w)
    if w[2][-1] in ".?!": lines.append(cur); cur=[]
with open(f"{D}/en_sentences.txt","w") as f:
    for i,l in enumerate(lines): f.write(f"{i:02d}  {l[0][0]:6.2f}-{l[-1][1]:6.2f}  {' '.join(x[2] for x in l)}\n")
print(open(f"{D}/en_sentences.txt").read())
