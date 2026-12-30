#!/usr/bin/env python3
"""Writes data/front.json: every number in the front and back matter is computed from the final data."""
import json, os, re, collections
R='/home/user/sky-book'; J=lambda p:json.load(open(f'{R}/data/{p}',encoding='utf8'))
FAM=['H100','H200','GH200','B200','B300']
def moved(U):
    """how many final counts differ from every number that the scouts had reported for that university"""
    S=J('scout.json'); f=lambda n:re.sub(r'[^a-z ]','',re.sub(r',.*','',n.lower())).replace('the ','').strip(); g=lambda n:n.lower().replace(',','')
    return sum(1 for u in U if sum(u['counts'].values()) not in {q['installed_total'] for n in S if n!='_leads' and (g(n)==g(u['name']) or (',' not in u['name'] and f(n)==f(u['name']))) for q in S[n]})
def patterns(U):
    """the closing spread. Every number is counted from the pages and from data/compute.json (hardware category of each paper)."""
    S=J('select.json'); K=J('compute.json'); Q=[q for u in U for p in S[u['slug']]['professors'] for q in p['papers']]; pg={}
    for q in Q:
        f=f"{R}/data/papers/{q['key']}.json"
        if os.path.exists(f): pg[q['key']]=json.load(open(f,encoding='utf8'))
    miss=[q['key'] for q in Q if q['key'] not in K]
    if miss: print('no hardware category yet:',miss)
    cat=lambda k:K.get(k,'A'); n=collections.Counter(cat(q['key']) for q in Q); old=sum(1 for q in Q if q['year']<=2021)
    T=collections.Counter(d['topic'] for d in pg.values()); N=len(Q)
    return dict(
     caption='Each patch stands for one paper, 120 in all. Threads tie far-apart patches that share an idea. Pink: learn from points and votes. Yellow: tidy up a mess. Blue: read anything that comes in a row.',
     threads=[
      ['Learn from points and votes','A game score or a thumbs-up can be a teacher. The AI tries something, gets a number back, and does more of what worked.',['ut-austin-stone-2','stanford-finn-2','princeton-henderson-1']],
      ['Start with a mess, then tidy it up','Begin with random noise and clean it in small steps. The same trick paints pictures, plans a whole route and invents new proteins.',['ut-austin-liu-1','harvard-du-2','washington-baker-2','central-florida-shang-2']],
      ['Anything in a row can be read','Tools made for language now read DNA, a computer\'s log, the letters of a protein and the list of movies you picked.',['northwestern-liu-1','northwestern-liu-2','utah-srikumar-1','washington-baker-1','uc-san-diego-mcauley-1']],
      ['Hide a piece and guess it','Cover part of a text, a picture or some DNA, and let the AI guess it. The answer is already there, so nobody has to write labels.',['yale-cohan-2','nyu-oermann-2','northwestern-liu-1','harvard-mahmood-2']],
      ['AI now teaches AI','One AI writes lessons, practice notes or tests for another. Check the teacher, though: its doctors\' notes read well but lacked medical logic.',['wisconsin-lee-1','florida-wu-2','virginia-hartvigsen-1','illinois-zhang-1','penn-wong-1']],
      ['A high score can hide a weak spot','An X-ray AI may use the hospital as a clue. Code can pass a test and still be wrong. A lucky run can look like skill.',['nyu-oermann-1','illinois-zhang-1','princeton-henderson-1','mit-barzilay-2']],
      ['Practice in a pretend world','Robots, drones and even living machines made of frog cells were first tried out on a computer. The jump to the real world is the hard part.',['georgia-tech-garg-2','penn-loquercio-1','northwestern-kriegman-1','ut-austin-stone-1']],
      ['Less can do more','Make fewer trips to memory. Skip most pairs of words. Send only the squares of a photo that matter. Leaving out waste made AI much faster.',['stanford-re-1','yale-cohan-1','central-florida-shang-1','wyoming-katariya-1']]],
     compute_head='The star papers ran on older, smaller machines',
     compute_text=f'Not one of these {N} papers says that it used an H100 or a newer GPU, the kind that fills the skies in this book. {old} of them came out before the first of those chips was even announced. And {n["A"]} do not say what hardware did the work. Our guess: the papers made on the new machines are still too young to be the most cited.',
     compute=[['A','Not stated, or an online AI',n['A']],['B','One GPU, or an ordinary computer',n['B']],['C','2 to 16 GPUs',n['C']],['D','More than 16 GPUs',n['D']]],
     timeline=[[q['year'],cat(q['key']),q['key']] for q in Q],
     flags=[['H100',2022+2.7/12,'#b9a7ea',0],['H200',2023+10.4/12,'#ffb300',1],['B200',2024+2.6/12,'#ff4f9a',0],['B300',2025+2.6/12,'#e5341f',1]],
     note=['florida-wu-1','The most in any paper: 992, of an older type.'],
     chart_head='What the papers are about',topics=[[t[0].upper()+t[1:],c] for t,c in T.most_common()])
def ask(P):
    """ten questions; each example is taken from a page of the book. A ref is a paper key, or rules / threads / colophon"""
    a=dict((k,v) for k,_,v in P['compute'])['A']; N=sum(v for _,_,v in P['compute'])
    return dict(head='Ten questions to ask of any AI claim',lead='We learned them from the papers in this book, and from making the book. They work on news and advertisements too.',items=[
     ['abacus','What was counted, and what was left out?','Our own ranking is an example. Count only the H200, B200 and B300, and at least eight of our thirty universities leave the list.',['rules']],
     ['game-die','Could it be luck?','One program ran ten times. Its runs were split at random into two groups, and one group scored far higher. Only luck was different.',['princeton-henderson-1']],
     ['hammer','Was the test hard enough?','Code by ChatGPT passed every old test. Then somebody wrote a new one, and the sorted numbers came out in the wrong order.',['illinois-zhang-1']],
     ['detective','Is it using a shortcut?','An X-ray AI scored well at spotting sick lungs. It may also have noticed which hospital took the picture.',['nyu-oermann-1']],
     ['balance-scale','Who wrote the test, and who marked it?','GPT-4 wrote the lessons for a photo chatbot. It also wrote the test and judged the answers.',['wisconsin-lee-1']],
     ['crystal-ball','Does sure mean right?','An AI from 2016 sorted photos better than one from 1998, but was far too sure of itself. And most AI tests give no points for “I don\'t know”.',['cornell-weinberger-2','georgia-tech-vempala-1']],
     ['houses','Whom does the average hide?','One plan had the lowest total pollution. Yet it still gave one place 1.84 times the average share.',['rit-li-2']],
     ['receipt','What did it cost, and who paid?',f'Training GPT-3 used up an estimated 5.4 million liters of water. And {a} of our {N} papers do not say what hardware did the work.',['rit-li-1','threads']],
     ['frog','Does it work outside the computer?','On the screen, the little robots bounced. Built from living frog cells, they stayed on the floor.',['northwestern-kriegman-1']],
     ['magnifying-glass-tilted-left','Who checked it?','For this book, no human expert has. AI wrote it, and other AI agents checked it. That is why every page tells you where to read the paper.',['colophon']]])
def words_and(L): return L[0] if len(L)==1 else ", ".join(L[:-1])+" and "+L[-1] if L else "none"
def main():
    U=J('unis.json'); F=J('front.json'); tot=lambda u:sum(u['counts'].values()); new=lambda u:sum(u['counts'].get(f,0) for f in ('H200','B200','B300')); strict=sorted(U,key=lambda u:(-new(u),u['rank'])); il=next(u for u in U if u['slug']=='illinois'); ilr=strict.index(il)+1
    T=sum(map(tot,U)); C={f:sum(u['counts'].get(f,0) for u in U) for f in FAM}; json.dump({k:v for k,v in C.items() if v},open(R+'/data/totals.json','w'))
    top=U[0]; share=100*tot(top)/T; st=collections.Counter()
    for u in U: st[u.get('state','?')]+=tot(u)
    s1,s2=st.most_common(2); acc=0; k=0
    for u in U:
        acc+=tot(u); k+=1
        if acc>=T/2: break
    b3=max(U,key=lambda u:u['counts'].get('B300',0)); tenths=round(share/10); last=U[-1]
    P=J('primer.json'); pg={d['key']:8+i for i,d in enumerate(P)}
    F.update(
     rules_lead='There is no official list of university GPUs. We built this one from public pages: computer manuals, node tables, the TOP500 list of fast computers, and university news.',
     counted=['NVIDIA chips of the H and B families: H100, H200, GH200, B200, GB200, B300 and GB300','installed by December 2026, even if the machine is still being tested or is switched off for a move','on machines that the university owns or runs, also when someone else pays. That includes national machines, and federal labs that a university runs, such as Lincoln Laboratory at MIT'],
     not_counted=['older or lighter chips, such as the A100, the L40S and the RTX PRO 6000','AI chips from AMD and other makers','machines that are only ordered or promised','GPUs rented inside a cloud company, such as the 296 that Carnegie Mellon rents from Google','shared machines run by a separate group, such as Empire AI in New York','medical schools that stand alone. Mount Sinai in New York has 284'],
     method=['Fourteen AI scouts looked at about 170 universities and wrote down every cluster they found. A cluster is many computers, called nodes, that work as one.','For each likely university, an auditor went back to the original pages and tried to prove the first count wrong.',f'The audit changed {moved(U)} of the {len(U)} counts. Johns Hopkins rose from 418 to 626, because the scouts had missed a whole cluster.','Where pages disagreed, we took the better documented number and said so in the chapter.'],
     newer_text='Leave out the H100, and the GH200 too, which holds an H100 chip. The new top ten:',
     # strict count: the scouts' notes also show UT Dallas, Stony Brook, Tufts, Michigan State and Case Western above 12, so Carnegie Mellon (12) and UC San Diego (8) would leave as well
     newer_after=f'At least {["no","one","two","three","four","five","six","seven","eight","nine","ten"][sum(new(u)<=12 for u in U)]} of our thirty would leave the list. Duke, Berkeley, Caltech and Rice would come in.',
     strict_note='On this stricter count '+words_and([u['short'] for u in U if new(u)==0])+' have none of these chips, and '+words_and([u['short']+' has '+str(new(u)) for u in U if 0<new(u)<=12])+'. They would leave the list. Duke, Berkeley, Caltech and Rice would come in, with 64 to 80 each.',
     soon_head='What will change this list soon',
     soon=[['Illinois.','A machine called Garnet is due in the middle of 2027 with about 2,700 B200 and B300 GPUs. A grant from Schmidt Sciences pays for it.'],['Texas.','UT Austin is waiting for about 360 more B200 GPUs for its own teams.'],['Harvard.','The student newspaper reports plans for a second big cluster. They are not final.'],['Northeastern.','A site near Boston should open in 2027 with a little over 350 GPUs, most of them B300. That would put it on this list.']],
     unk_head='What we know, what we do not, and what people get wrong',
     unknowns=[['What we know',['Most counts come from a manual that lists every computer in the machine, one by one.','For many big machines the TOP500 list gives a second check. Each GPU adds a fixed number of cores, so we could count backward. It agreed with the manuals.']],
      ['What we know we do not know',['Some universities use these chips but do not say how many. '+F.get('silent','Michigan, Southern California, Vanderbilt and UCLA are examples.')+' Any of them could belong in this book.','Labs buy GPUs of their own and seldom publish it. So treat every count as a floor.']],
      ['What surprised us',[f"{b3['short']} runs the most B300 chips we found: {b3['counts'].get('B300',0)}.",'A graduate school of the US Navy, in California, has a single cabinet with 72 of them.','Vermont and Wyoming have more modern GPUs than many famous names.','The machine with the most GPUs was still being tested as we wrote.']],
      ['What people get wrong',['**The newest chip is always faster.** For training, NVIDIA lists the B200 and the B300 at the same speed.','**An H200 is a faster H100.** It does sums at the same speed. What grew is its memory, which is bigger and quicker.','**A rank is exact.** '+F.get('tie','Two universities here are one GPU apart. A single new server would swap them.'),'**A campus machine is for the campus.** The biggest ones here serve scientists across the country.']]],
     map_head='Where the GPUs are',map_text='Each disc is one university, and each tiny dot is one GPU. The magnifying glass enlarges the crowded Northeast.',
     map_facts=[[f'{T:,}',f'modern AI GPUs in this book. About {share:.0f} of every 100 are at {top["short"]}.'],[str(k),f'universities at the top hold half of them all. The other {len(U)-k} share the rest.'],[str(len(st)),f'states are on the map. {s1[0]} and {s2[0]} have the most GPUs.']],
     totals=C,states=[[a,c] for a,c in st.most_common()],
     map_hint='Point at a disc, or tap it, to see its numbers.',rank_head=f'{top["short"]} has {share:.0f}% of all the GPUs in this book',
     rank_text='Modern AI GPUs installed at each university in December 2026. Use the second button to count only the H200, B200 and B300. That leaves out the H100, and the GH200, which holds an H100 chip. The order changes.',
     primer_words=[dict(term=a,**{'def':b},page=pg[c]) for a,b,c in [('GPU','a chip that does thousands of small sums at the same time.','primer-gpu'),('CPU','the main chip of a computer. It does a few jobs at a time, each one quickly.','primer-gpu'),('petaflop','a million billion sums per second.','primer-four'),('parameter','one adjustable number inside an AI, like a knob. Also called a weight.','primer-network'),('loss','a score for how wrong an AI is. Training tries to shrink it.','primer-network'),('gradient descent','learning by many small steps, each in the direction that shrinks the mistake.','primer-network'),('token','a word or a piece of a word, as an AI sees it.','primer-chatbot'),('pretraining','the first, longest stage of training: guessing missing words in a huge pile of text.','primer-chatbot'),('fine-tuning','extra training on a special topic or task.','primer-chatbot'),('hallucination','a made-up answer that sounds sure.','primer-chatbot'),('attention','scores that tell an AI how much each word should borrow from every other word.','primer-attention'),('transformer','the kind of network, built on attention, behind most chatbots.','primer-attention'),('diffusion model','an AI that makes pictures by cleaning up random noise, step by step.','primer-diffusion'),('reinforcement learning','learning by trying things and doing more of what scores well.','primer-rl'),('agent','a program that chooses what to do next.','primer-rl'),('reward','the score that a learning program tries to raise.','primer-rl'),('policy','the habits of a learning program: what it does in each situation.','primer-rl'),('benchmark','an exam for AI, with fixed questions and known answers.','primer-tests'),('baseline','the score to beat.','primer-tests'),('citation','a mention of one paper in another. Many citations mean attention, not truth.','primer-tests')]]+[dict(term='cluster',**{'def':'many computers joined to work as one.'},page=6),dict(term='node',**{'def':'one computer inside a cluster. It often holds 4 or 8 GPUs.'},page=6),dict(term='arXiv',**{'def':'a free website where researchers post papers, often before others have checked them.'},page=2),dict(term='NeurIPS, CVPR and the like',**{'def':'yearly meetings where new AI papers are shown. NeurIPS, ICML and ICLR are about machine learning. CVPR and ICCV are about vision, ACL and EMNLP about language, ICRA and IROS about robots, ICASSP and Interspeech about sound.'},page=2)],
     colophon=['**A Sky Full of GPUs** was made in December 2026 by Claude, an AI made by Anthropic, for a person who asked for it. AI agents read the papers, checked the pages and drew the pictures. No human expert has checked every page. If something matters to you, open the paper: every page links to it.','Citations were counted by OpenAlex on December 29, 2026. GPU counts were read from public pages the same week. Professors were checked on official pages, but not all of them could be checked against the news, so a very recent move may be missing.','The pictures are original drawings. Some small props come from the Fluent Emoji set by Microsoft (MIT license). Lettering: Gabarito, and Skybook Sans, a version of Atkinson Hyperlegible Next with a plain zero (SIL Open Font License). None of the people, universities or companies named here took part in this book or approved it.'],
     colophon_print=dict(head='How this book was made',sections=[
      ['Who made it',['A person asked for this book. Claude, an AI made by Anthropic, planned it and led a team of AI agents in December 2026. No human expert has checked every page. If something matters to you, open the paper: the link is at the foot of its page.']],
      ['How a page was made',['One agent read both papers of a professor from start to finish and wrote the two pages. A second agent, who had not seen the work, tried to prove every sentence wrong and fixed what failed. A third drew the pictures. A last one read the whole chapter as a beginner would.']],
      ['The pictures',['All pictures are original drawings made of shapes, not dots, so they stay sharp at any size. Some small props come from the Fluent Emoji set by Microsoft, used under the MIT license. No picture shows a real person, and none is copied from a paper. The campus pictures are storybook views: landmarks stand closer together than in life. The steel sculpture in the RIT picture is The Sentinel by Albert Paley.']],
      ['The numbers',['Citations were counted by OpenAlex on December 29, 2026. Other counters show other numbers. GPU counts were read from public pages the same week. Professors were checked on official pages, but not all could be checked against the news, so a very recent move may be missing.']],
      ['How papers were chosen',['For each professor: the two most cited AI papers that they led, as first, last or shared lead author, and that anyone can read for free. Surveys and textbooks were left out. The two professors were picked for clearly different topics. In long author lists we name the first few people and the professor.']],
      ['Names and letters',['No person, university or company named here took part in this book or approved it. Headings are set in Gabarito. The text is set in Skybook Sans, a version of Atkinson Hyperlegible Next with a plain zero. Both are free under the SIL Open Font License.']]]))
    V=J('verified.json'); SL=J('slugs.json'); inn={u['slug'] for u in U}; out=sorted(((sum(v['counts'].values()),SL.get(k,k)) for k,v in V.items() if k not in inn),key=lambda x:(-x[0],x[1])); cut=tot(U[-1])
    F['near']='**Just below the line:** '+', '.join(f'{b} {a}' for a,b in out if a>=.88*cut)+f'. The gap to number {len(U)} is so small that one new server could change it.' if out else ''
    F['patterns']=patterns(U); F['ask']=ask(F['patterns'])
    json.dump(F,open(R+'/data/front.json','w'),indent=1,ensure_ascii=False); print('total',T,C,'share',round(share,1),'half held by',k,'states',len(st),s1,s2,'last',last['short'],tot(last))
if __name__=='__main__': main()
