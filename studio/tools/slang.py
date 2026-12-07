#!/usr/bin/env python3
"""Thumbnail slang bank — 1000+ starred (censored) bodycam slang lines, har run par random.

  python3 studio/tools/slang.py --count          # kitni lines
  python3 studio/tools/slang.py --sub dui --n 10 # 10 random lines (sub-niche wali + general)

Maqsad: 1000 student ek hi case banayen to bhi sab ke thumbnail ka text alag ho.
Sirf * wali gaaliyan. Nasli / mazhabi / jinsi-shanakht wale slurs KABHI nahi.
"""
import argparse, random

NOUN = ['B*TCH', 'B*STARD', 'A**HOLE', 'D*CKHEAD', 'SH*THEAD', 'JACK*SS', 'DUMB*SS', 'PR*CK', 'SCUMB*G',
        'MOTHERF*CKER', 'SON OF A B*TCH', 'PIECE OF SH*T', 'D*CK', 'SMART*SS', 'BADA**']
EX = ['F*CK', 'SH*T', 'D*MN', 'H*LL', 'GODD*MN', 'HOLY SH*T', 'OH SH*T', 'F*CK ME', 'B*LLSH*T']
ADV = ['F*CKING', 'D*MN', 'GODD*MN', 'MOTHERF*CKING', 'D*MN F*CKING']

G_NOUN = ["YOU {N}!", "GET OUT, {N}!", "LISTEN, {N}!", "SIT DOWN, {N}!", "SHUT UP, {N}!", "WHO'S THE {N} NOW?",
          "DON'T TOUCH ME, {N}!", "YOU LYING {N}!", "BACK OFF, {N}!", "NOT TODAY, {N}!", "YOU LITTLE {N}!",
          "WHAT'S UP NOW, {N}?", "HANDS UP, {N}!", "YOU DUMB {N}!", "GOODBYE, {N}!", "NICE TRY, {N}!",
          "LOOK AT THIS {N}!", "KARMA, {N}!", "I'M DONE WITH YOU, {N}!", "CALM DOWN, {N}!", "YOU'RE NOT THE BOSS, {N}!",
          "TURN AROUND, {N}!", "WATCH YOUR MOUTH, {N}!", "SAY THAT AGAIN, {N}!", "YOU PICKED THE WRONG COP, {N}!"]
G_EX = ["{E}!", "OH {E}!", "WHAT THE {E}?!", "{E}, HE'S GOT A GUN!", "{E}, NOT AGAIN!", "{E}... IT'S OVER!",
        "{E}! RUN!", "{E}, I'M DONE!", "{E} NO!", "{E}, HE'S RUNNING!", "{E}, THAT'S MY CAR!", "{E}, I'M CAUGHT!",
        "{E}, CALL BACKUP!", "{E}, HE LIED!", "{E}, SHE LIED!", "{E}, WRONG HOUSE!", "{E}, IT'S THE COPS!",
        "{E}, I'M GOING TO JAIL!", "{E}, THAT WAS FAST!", "{E}, THEY GOT ME!"]
G_ADV = ["YOU'RE {A} DONE!", "THIS IS {A} CRAZY!", "ARE YOU {A} SERIOUS?", "GET OUT OF THE {A} CAR!",
         "I DIDN'T DO {A} NOTHING!", "DON'T {A} MOVE!", "I'M NOT {A} GOING!", "SHUT YOUR {A} MOUTH!",
         "DROP THE {A} GUN!", "GET ON THE {A} GROUND!", "PUT YOUR {A} HANDS UP!", "STOP {A} RESISTING!",
         "I KNOW MY {A} RIGHTS!", "THIS IS {A} ILLEGAL!", "YOU CAN'T {A} DO THAT!", "I'LL HAVE YOUR {A} BADGE!",
         "STOP THE {A} CAR!", "OPEN THE {A} DOOR!", "THAT'S MY {A} PHONE!", "NOT MY {A} FAULT!",
         "FOR NO {A} REASON!", "LEAVE ME THE {A} ALONE!", "WHAT ARE YOU {A} DOING?", "GIVE ME THE {A} KEYS!",
         "I'M NOT {A} LYING!", "WHO THE {A} ARE YOU?", "THIS {A} GUY!", "THIS {A} LADY!", "YOU {A} IDIOT!",
         "SO {A} STUPID!", "GET YOUR {A} HANDS OFF ME!", "I DON'T {A} CARE!", "THAT'S {A} IT!"]
SUB = {
    'sovereign': ["I'M {A} TRAVELING!", "I DON'T NEED A {A} LICENSE!", "I'M NOT {A} DRIVING!", "I DON'T {A} CONSENT!",
                  "I'M A {A} PRIVATE CITIZEN!", "WHAT {A} JURISDICTION?", "I'M NOT A {A} PERSON!", "NO {A} LICENSE, NO PLATE!",
                  "THIS ISN'T A {A} CAR!", "AM I {A} DETAINED?"],
    'dui': ["I'M NOT {A} DRUNK!", "I HAD TWO {A} BEERS!", "I CAN {A} WALK!", "I'M NOT BLOWING IN YOUR {A} TUBE!",
            "I'M FINE TO {A} DRIVE!", "IT'S JUST {A} WATER!", "I'M NOT {A} HIGH!"],
    'karen': ["DO YOU KNOW WHO THE {A} I AM?", "I WANT YOUR {A} MANAGER!", "I PAY YOUR {A} SALARY!", "I'M CALLING MY {A} LAWYER!",
              "THIS IS MY {A} STORE!", "I DIDN'T STEAL {A} ANYTHING!", "GET OUT OF MY {A} WAY!"],
    'chase': ["PULL THE {A} CAR OVER!", "HE'S NOT {A} STOPPING!", "SPIKE THE {A} TIRES!", "HE'S DOING 120, {E}!",
              "CATCH ME IF YOU {A} CAN!", "{E}, HE CRASHED!"],
    'murder': ["I DIDN'T {A} KILL ANYONE!", "SHE WAS {A} FINE!", "I WASN'T {A} THERE!", "WHO {A} DID THIS?", "THAT'S NOT MY {A} BLOOD!"],
    'interrogation': ["I DIDN'T {A} DO IT!", "I WANT A {A} LAWYER!", "YOU CAN'T {A} PROVE IT!", "AM I {A} FREE TO GO?", "I'M NOT SAYING {A} NOTHING!"],
    'court': ["THIS IS {A} UNFAIR!", "I DIDN'T {A} DO IT, JUDGE!", "LIFE? ARE YOU {A} KIDDING?", "{E}, GUILTY!", "THE JUDGE IS {A} DONE!"],
    'audit': ["I'M NOT GIVING YOU MY {A} ID!", "I'M FILMING YOUR {A} FACE!", "THIS IS PUBLIC {A} PROPERTY!", "WHAT {A} CRIME?",
              "YOU'RE A {A} TYRANT!"],
    'shooting': ["DROP THE {A} KNIFE!", "SHOTS {A} FIRED!", "HE'S GOT A {A} GUN!", "{E}, SHOTS FIRED!", "DON'T {A} REACH!"],
    'jail': ["I'M NOT GOING IN THERE, {N}!", "GET ME OUT OF THIS {A} CELL!", "I WANT MY {A} PHONE CALL!", "TAKE THESE {A} CUFFS OFF!"],
    'mixed': [], 'spanish': [],
}


def bank(sub=None):
    out = set()
    for p in G_NOUN:
        out.update(p.format(N=n) for n in NOUN)
    for p in G_EX:
        out.update(p.format(E=e) for e in EX)
    for p in G_ADV:
        out.update(p.format(A=a) for a in ADV)
    for k, L in SUB.items():
        if sub and k != sub:
            continue
        for p in L:
            for a in ADV:
                for e in EX[:5]:
                    for n in NOUN[:6]:
                        out.add(p.format(A=a, E=e, N=n))
    return sorted(x for x in out if '*' in x and len(x.split()) <= 7)


def pick(sub=None, n=6, avoid=()):
    """sub-niche wali lines zyada (60%), baqi general — har call alag (random, koi seed nahi)."""
    S = [x for x in bank(sub) if x not in avoid] if sub in SUB and SUB[sub] else []
    sub_only = set(S) - set(bank('none'))
    G = [x for x in bank('none') if x not in avoid]
    r = random.SystemRandom()
    k = min(len(sub_only), round(n * 0.6))
    res = r.sample(sorted(sub_only), k) + r.sample(G, n - k)
    r.shuffle(res)
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--sub'); ap.add_argument('--n', type=int, default=10)
    ap.add_argument('--count', action='store_true'); a = ap.parse_args()
    if a.count:
        print('total lines:', len(bank()), '| general:', len(bank('none')))
        for k in SUB:
            print(f'  {k}: {len(set(bank(k)) - set(bank("none")))}')
    else:
        print('\n'.join(pick(a.sub, a.n)))
