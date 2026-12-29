from pathlib import Path
out=Path('../../exports/Alcatraz')
# Timecode in original George recording, in seconds
cuts=[(0,9.43),(13.10,32.33),(87.18,95.82),(119.31,124.44)]
def edit(short):
    start=.15
    for a,b in cuts if short else [(0,126.85)]:
        yield start,a,b
        start+=b-a
def duration(short):
    return round((.15+sum(b-a for start,a,b in edit(short))+(.93 if short else 0))*30)/30
def source(t,short):
    for start,a,b in edit(short):
        if t<start+b-a: break
    return max(0,t-start+a)
# Phrases hand spotted on the chosen, single take
table='''0.07 4.05 An Alcatraz guard|reached through the bars|and nudged a|sleeping prisoner.
4.63 6.41 The man's head|rolled off the bed.
7.04 8.02 When it hit the floor,
8.27 9.10 the nose broke.
9.75 11.39 It was the morning|of June twelfth,
11.56 12.69 nineteen sixty-two.
13.31 15.89 Guards found|painted heads|in three cells.
16.35 17.60 Even the hair was real.
18.14 20.46 It came from the floor|of the prison barbershop.
21.08 22.76 Frank Morris|and two brothers,
22.95 24.40 John and Clarence Anglin,
24.62 25.16 were gone.
25.75 27.76 But four men|had worked on this escape.
28.23 29.97 And the fourth|was still inside.
30.54 32.10 His name was|Allen West.
32.59 35.15 His account helped|investigators piece it together.
35.79 37.09 Look at the back|of the cell.
37.58 38.63 Just above the floor,
38.79 39.85 there's a little air vent.
40.41 42.72 Behind it runs a passage|full of pipes.
43.20 44.40 It connects the cells.
44.97 47.42 And there's a locked|steel door at each end.
47.98 49.22 So how do you get out?
49.78 50.46 You go up.
51.11 53.96 For months, the men had been|working around those vents.
54.43 57.33 Their drill ran on a broken|vacuum cleaner's motor.
57.92 59.11 When the guards came by,
59.34 61.68 a false section of wall|could hide the damage.
62.25 63.17 Above the cells,
63.36 64.59 still inside the prison,
64.90 66.10 the men had a workshop.
66.62 67.63 One kept watch.
68.07 70.18 The others tackled|their biggest obstacle.
70.61 71.93 San Francisco Bay.
72.56 74.67 They collected more than|fifty raincoats.
75.11 76.64 They stitched|the fabric together
76.86 78.84 and sealed the seams|on hot pipes.
79.34 80.49 They made life jackets,
80.76 82.59 and a raft|fourteen feet long.
83.23 84.55 On the night|of June eleventh,
84.82 86.89 Morris and the Anglins|slipped through.
87.47 89.56 West couldn't get|his grille out in time.
90.02 91.67 The other three|climbed the pipes,
91.87 93.53 squeezed through|a rooftop vent
93.77 95.48 and made their way|down to the shore.
96.05 97.35 Then came the search.
98.02 99.02 Within two days,
99.19 102.16 searchers recovered a packet|of letters sealed in rubber.
102.68 105.81 The search also turned up|photographs belonging to the brothers.
106.33 108.00 Pieces of their equipment turned up.
108.56 109.76 The men never did.
110.39 111.62 After seventeen years,
111.84 114.61 the FBI handed the case|to the U.S. Marshals.
115.11 117.58 The prison bureau|lists the three as missing,
117.92 118.95 presumed drowned.
119.54 121.37 We know how they got|out of Alcatraz.
121.83 124.12 We still don't know|if they got out of the water.'''
def lines(short):
    for at,a,b in edit(short):
        for row in table.splitlines():
            s,e,p=row.split(' ',2)
            s,e=float(s),float(e)
            if s<a or s>=b: continue
            pp=p.split('|') if short or len(p)>42 else [p.replace('|',' ')]
            j=0
            for i,chunk in enumerate(pp):
                before=j/len(p)
                j+=len(chunk)+1
                yield at+s-a+before*(e-s), at+(s-a+j/len(p)*(e-s) if i<len(pp)-1 else e-a+.10),chunk
def stamp(n):
    n=round(n*1000)
    return '00:%02d:%02d,%03d'%(n//60000,n//1000%60,n%1000)
if __name__=='__main__':
    import re
    assert re.sub(r'\s','',Path('narration.txt').read_text())==re.sub(r'\s','',''.join(p for s,e,p in lines(False)))
    for i,f in enumerate(['Alcatraz','Short']):
        print(f,duration(i),list(edit(i)))
        (out/(f+'.en.srt')).write_text(''.join(f'{j+1}\n{stamp(s)} --> {stamp(e)}\n{p}\n\n' for j,(s,e,p) in enumerate(lines(i))))
