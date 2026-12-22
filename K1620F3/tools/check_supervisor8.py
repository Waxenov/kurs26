"""Учебный автомат К1620Ф3. Запуск без КОМПАСа. Не является программой ПЛК."""
from itertools import product
from dataclasses import dataclass

# Код задания ПР (3 бита одним словом), пуск станка, открыть и закрыть патрон.
OUTPUT = {1:(0,1,0,0), 2:(4,0,0,0), 3:(0,0,0,0), 4:(5,0,0,0),
          5:(0,0,1,0), 6:(6,0,0,0), 7:(0,0,0,1), 8:(7,0,0,0)}

def transition(q, done, step, m, e1, e2):
    """Пять входов. e1/e2 — взаимоисключающие подтверждения."""
    if (e1,e2) != ((1,0) if q in (5,6) else (0,1)):
        return q
    if q >= 3 and not m:
        return q
    if done != (q in (2,4,6,8)) or step != (q == 1):
        return q
    return q%8 + 1

@dataclass
class Plant:
    # Установившийся режим. Номер изделия не меняется при его обработке.
    A:int=1
    B:int=1
    C:int=1
    D1:int=0
    D2:int=2
    E:int=1
    chuck:bool=True
    pocket:int=3
    m:bool=True
    index:int=0
    starts:int=0
    done:bool=True  # На границе 8→1 ещё удерживается ответ последней программы.
    step:bool=False
    f1:bool=True
    def pose(self):
        return (self.A,self.B,self.C,bool(self.D1),bool(self.D2),bool(self.E),
                self.chuck,bool(self.pocket),self.m,self.done,self.step,self.f1)
    def event(self,op):
        if op=='start':
            assert self.m and self.E and self.chuck and (self.A,self.B)==(1,1)
            self.m=False
            self.starts+=1
            assert self.f1 and not self.step
            self.f1=False  # Начало индексации после приёма пуска.
        elif op=='index':
            assert self.starts==self.index+1 and not self.f1 and not self.step and self.A==1
            self.index+=1
            self.pocket=self.index+3
            self.f1=True
            self.step=True
        elif op=='extend':
            assert self.A==1 and (self.B==1 or (self.B==2 and self.m))
            self.A=2
        elif op=='retract':
            assert self.A==2
            if self.B==2: assert self.chuck and self.E and not self.D1
            self.A=1
        elif op=='pick':
            assert (self.A,self.B,self.C)==(2,1,1) and self.f1 and self.pocket and not self.D1
            self.D1=self.pocket
        elif op=='clear':
            assert self.pocket==self.D1!=0
            self.pocket=0
            self.event('retract')
        elif op=='turn2':
            assert (self.A,self.B,self.C)==(1,1,1) and self.D1 and self.D2
            self.C=2
        elif op=='deposit':
            assert (self.A,self.B,self.C)==(2,1,2) and self.f1 and self.D2 and not self.pocket
            self.pocket,self.D2=self.D2,0
        elif op=='approach':
            assert (self.A,self.B,self.C)==(1,1,2) and self.m and self.chuck
            self.B=2
        elif op=='take':
            assert (self.A,self.B,self.C)==(2,2,2) and self.E and self.chuck and not self.D2
            self.D2=self.E
        elif op=='open':
            assert self.chuck and self.m and self.D2==self.E!=0
            self.chuck=False
        elif op=='away':
            assert (self.A,self.B,self.C)==(2,2,2) and not self.chuck and self.D2==self.E!=0
            self.B,self.E=3,0
        elif op=='turn1':
            assert (self.A,self.B,self.C)==(2,3,2) and self.D1 and self.D2
            self.C=1
        elif op=='insert':
            assert (self.A,self.B,self.C)==(2,3,1) and self.D1 and not self.chuck and not self.E
            self.B,self.E=2,self.D1
        elif op=='close':
            assert self.D1==self.E!=0 and not self.chuck
            self.chuck=True
        elif op=='release':
            assert self.chuck and self.D1==self.E!=0
            self.D1=0
        elif op=='return':
            assert self.A==1 and self.B==2 and self.C==1 and self.D2 and not self.D1
            self.B=1
        else:
            raise ValueError(op)

PROGRAM={4:'extend pick clear turn2 extend deposit retract',
         5:'approach extend take',6:'away turn1 insert',7:'release retract return'}

def run(duration, index_delay, reset_delay, cycles=3):
    p=Plant()
    initial=p.pose()
    q=1
    for cycle in range(cycles):
        old,ready=p.E,p.D2
        clock=0
        for expected in range(1,9):
            assert q==expected
            word,start,opn,cl=OUTPUT[q]
            queue=PROGRAM.get(word,'').split()
            if word: assert not p.done
            if start:
                assert not p.step
                p.event('start')
            for tick in range(200):
                clock+=1
                if clock>=duration: p.m=True
                if not word and tick>=reset_delay: p.done=False
                if not start and tick>=reset_delay: p.step=False
                if start and tick==index_delay: p.event('index')
                if queue:
                    p.event(queue.pop(0))
                    if not queue: p.done=True
                if tick==1 and opn: p.event('open')
                if tick==1 and cl: p.event('close')
                nxt=transition(q,p.done,p.step,p.m,not p.chuck,p.chuck)
                if nxt!=q:
                    assert not queue
                    q=nxt
                    break
            else: raise AssertionError('Нет выхода из такта')
        assert q==1 and p.pose()==initial
        assert p.index==p.starts==cycle+1
        assert (p.D2,p.E,p.pocket)==(old,p.index+3,ready)

def verify():
    assert len(set(OUTPUT.values()))==8
    for word,start,opn,cl in OUTPUT.values():
        assert not (opn and cl) and sum([bool(word),start,opn,cl])<=1
    accepted=0
    for q in OUTPUT:
        for inp in product((False,True),repeat=5):
            done,step,m,e1,e2=inp
            advance=transition(q,*inp)!=q
            if advance:
                accepted+=1
                assert done==bool(OUTPUT[q][0]) and step==bool(OUTPUT[q][1])
                assert m or q in (1,2)
                assert e1!=e2 and e1==(q in (5,6))
    assert accepted==10
    cases=list(product((1,3,7,10,14,30,65),(0,1,3,8),(0,1,4,11)))
    for case in cases: run(*case)
    print(len(cases),'delay cases,',len(cases)*3,'cycles, 256 transition checks,',accepted,'allow progression')

if __name__=='__main__':verify()
