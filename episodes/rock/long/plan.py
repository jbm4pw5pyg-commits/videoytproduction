"""Conform by exact start frame; each insert is 150 frames."""
from pathlib import Path
out=Path('../../exports/Alcatraz-Extended')
L=Path('long')
script="""398|island|THE ROCK|Two other men vanished from this island 25 years earlier.
398|see|DECEMBER 1937|Theodore Cole and Ralph Roe got through a workshop window during a storm.
398|drift|THE FIRST MYSTERY|They reached the water. Neither man was ever found.
398|arch0|THE ISLAND|This aerial photo predates the federal prison by two years.
398|ruler|THE CROSSING|The nearest mainland shore was at least a mile and a quarter away.
630|arch6|CLARENCE ANGLIN’S CELL|Look just above the blanket in this photograph of the cell.
630|arch5|MORRIS’S DECOY|See the pale patch on the nose? That’s where it hit the floor.
630|layers|INSIDE THE DECOY|The FBI lists cardboard, toilet paper and cement chips among the materials.
630|clock|THE COUNT|Guards checked the prisoners a dozen times a day.
630|lamps|THE NIGHT SHIFT|A head only had to look convincing until someone tried to wake it.
1071|timeline|JANUARY 1960|Frank Morris arrived first. He’d already escaped from other prisons.
1071|tickets|THE BROTHERS|John arrived later that year. Clarence followed in early 1961.
1071|triad|OLD ACQUAINTANCES|The three had met in prison before. Now their cells were side by side.
1071|arch1|CELL BLOCK B|This later photograph shows the block on the left through the guard station bars.
1071|calendar|DECEMBER 1961|The FBI traced the plan back to the previous December.
1071|blade|THE FIRST CLUE|One of the men had come across some old saw blades.
1071|line|THE OBSTACLE|A guard looking through the bars could see right to the back wall.
1210|arch9|THE OPENING|This FBI photograph shows the hole behind a cell’s ventilation grille.
1210|section|BETWEEN THE WALLS|That gap opened into a space the guards didn’t routinely patrol.
1531|arch11|THE CLIMB|Look between the pipes. This was the route up from the cell block.
1531|height|THE CEILING|The men still had about thirty feet of vertical space to conquer.
1531|split|TWO DIFFERENT ROOFS|First came the roof of the cell block. Above that stood the prison roof.
1865|pieces|THE COVER-UP|A suitcase or even a piece of cardboard could cover the holes.
1865|count|THE RISK|One missing patch during a count could give away months of work.
2041|arch10|ABOVE THE CELLS|This cluttered space was inside the prison. Here’s the actual workshop.
2041|periscope|THE LOOKOUT|They built a crude periscope to watch for guards.
2041|mirror|THE LAST COUNT|They took turns watching in the evening, before the final count.
2041|pages|A CLUE IN PRINT|Investigators found magazines that may have inspired the men’s next idea.
2175|giles|AN EARLIER ATTEMPT|In 1945, a prisoner had already found a way to leave by boat.
2175|uniform|THE LAUNDRY DETAIL|Handling army laundry, John Giles collected a complete uniform, piece by piece.
2175|boat|A RIDE OFF THE ROCK|Dressed as a soldier, he boarded an army launch bound for Angel Island.
2175|wrong|THE WRONG DESTINATION|Giles had expected San Francisco. Officers met him as he stepped ashore.
2175|empty|JUNE 1962|This time the prisoners would have to bring their own boat.
2496|arch8|THE LIFE PRESERVER|Look at the dark seams on this homemade life preserver.
2496|pressure|HEAT AND PRESSURE|The FBI describes a heavy plank pressing the fabric against a hot pipe.
2496|plan|SIX BY FOURTEEN|Seen from above, the raft was more than twice as long as it was wide.
2496|pump|HOW TO FILL IT|They even converted a musical instrument into a tool for inflating the raft.
2496|bolt|ONE LAST OBSTACLE|They had already pried the ventilator open. How could they hide that?
2496|soap|THE FALSE BOLT|A fake bolt made of soap held the cover in place temporarily.
2701|two|ONE VENT TOO MANY|Three men got through. West hadn’t finished removing his grille.
2701|still|LEFT BEHIND|By the morning count, he was still in his cell.
2880|arch12|THE ROOFTOP|The FBI photographed this ventilator cover on the roof of the prison.
2880|accounts|TWO ACCOUNTS|The FBI describes a smokestack. The prison bureau describes a drainpipe.
2880|shore|THE COMMON GROUND|Both accounts put the three men at the water’s edge.
2880|route|THE INTENDED ROUTE|According to the FBI, the first planned stop was Angel Island.
2880|strait|A SECOND CROSSING|From there, they planned to cross Raccoon Strait to Marin County.
2880|unknown|THE GAP|Investigators never established how far along that route the men got.
2945|wire|A CALL FOR HELP|Investigators asked boat operators around the bay to watch for debris.
2945|files|ON LAND|Agents interviewed relatives and checked records of the men’s previous escapes.
3310|arch7|THE PRISON PADDLE|This paddle was recovered at the prison. Look at the brass bolts.
3310|pair|ANGEL ISLAND|A similar paddle washed up there. Its brass bolts matched.
3310|flow|THE PROBLEM WITH DEBRIS|A paddle can drift without a passenger. Where did the men end up?
3310|beach|CRONKHITE BEACH|A homemade life vest washed ashore outside the Golden Gate.
3310|temp|THE WATER|The prison bureau gives an average water temperature of 50 to 55 degrees Fahrenheit.
3310|tide|A TEST OF SURVIVAL|Six months later, two other prisoners put those waters to the test.
3310|scott|DECEMBER 16, 1962|Darl Parker was found on a rock close to Alcatraz. John Paul Scott kept swimming.
3310|point|FORT POINT|The current pulled Scott out to sea. Teenagers found him beneath the Golden Gate Bridge.
3310|rescue|A SURVIVOR|Scott survived shock and hypothermia. After hospital treatment, he went back to Alcatraz.
3310|car|THE LAND TRAIL|An informant said the June escapees planned to steal clothes and a car.
3310|search|NO MATCH|The FBI found no matching thefts and couldn’t verify any outside help.
3310|fate|THE LIMIT OF THE EVIDENCE|Scott survived the crossing. The fate of the June escapees was still unknown."""
inserts={}
for line in script.splitlines():
    point,scene,head,story=line.split('|')
    inserts.setdefault(int(point),[]).append((scene,head,story))
def plan():
    first=at=0
    for end,seq in inserts.items():
        yield at,end-first,'narration',first
        at+=end-first
        for item in seq:
            yield at,150,'case',item
            at+=150
        first=end
    yield at,3810-first,'narration',first
N=sum(n for at,n,_,info in plan())
if __name__=='__main__':
    print(N,N/30,len(script.splitlines()),len(script.split()))
    for t,n,k,s in plan():
        if k=='narration':print('George',round(t/30,1),round(s/30,1),round((s+n)/30,1))
