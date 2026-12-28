import sys
sys.path.insert(0,'guest')
from input import Pointer
for slot in (0,1,7):
    p=Pointer(False,(0,1439),(0,2303))
    for code,value in [(47,slot),(57,72),(53,1424),(54,50)]:
        p.event(3,code,value)
    assert p.event(0,0,0)==(50,15,1)
    for code,value in [(47,2),(57,73),(53,1100),(54,500)]:
        p.event(3,code,value)
    assert p.event(0,0,0)==(50,15,1)
    p.event(3,47,slot)
    p.event(3,57,-1)
    assert p.event(0,0,0)==(50,15,0)
    p.event(3,47,2)
    p.event(3,57,-1)
    assert p.event(0,0,0)==(50,15,0)
print('PASS Wingpanel tap and release on slots 0, 1, 7 with secondary contact ignored')
