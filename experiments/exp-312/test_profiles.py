"""Partial-bank high profiles and their triangular monomial representation."""
from high_profiles import high_profile,anf_terms

n=19;lb=2;h=5
def expand(profile):
    first=sum(((profile>>(a>>lb))&1)<<a for a in range(n))
    return first|(first<<n)

for profile in range(1<<h):
    value=expand(profile)
    assert high_profile(value,n,lb)==profile
    terms=anf_terms(profile,h)
    rebuilt=sum((sum((bank&m)==m for m in terms)%2)<<bank for bank in range(h))
    assert rebuilt==profile
assert high_profile(expand(1<<4)^(1<<17),n,lb) is None
assert high_profile(expand(3)^(1<<n),n,lb) is None
assert anf_terms((1<<h)-1,h)==(0,)
assert anf_terms(sum(int((bank&3)==3)<<bank for bank in range(h)),h)==(3,)
print('PASS: all32 partial-domain high functions, canonical inversion, mixed-bank and pass-dependence rejection')
