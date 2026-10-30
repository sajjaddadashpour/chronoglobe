"""Semantic guard for polity cards: accept only states, peoples, cultures, dynasties, places and periods."""
import re
BAD_DESC=re.compile(r'\b(film|movie|television|TV series|sitcom|episode|album|song|single by|novel|book|video game|(?:rock|pop|music|metal|boy|girl) band|musical|mascot|surname list|typographic|opera|play by|fictional|character|comic|manga|anime|actor|actress|singer|rapper|footballer|politician|businessman|software|magazine|newspaper|board game|painting|poem|short story|documentary|racehorse|ship|aircraft|given name|surname|disambiguation)\b',re.I)
BAD_P31={'Q11424','Q5398426','Q482994','Q134556','Q7366','Q7725634','Q571','Q8261','Q7889','Q215380','Q5','Q95074','Q15416','Q21191270','Q1004','Q4830453','Q202444','Q101352','Q4167410','Q24862','Q105543609','Q47461344','Q24856','Q1667921','Q5741069'}
def bad(c):
    """Return a reason string if this card's article is not a polity/people/place/period, else None."""
    d=c.get('description') or ''
    if BAD_DESC.search(d):return 'description: '+d
    hit=BAD_P31.intersection(c.get('p31') or [])
    if hit=={'Q5'}:  # a person is fine only when the map polity is named after them, e.g. 'Rome (Diocletianus)' -> Diocletian
        t=(c.get('title') or '').split()[-1 if (c.get('title') or '').startswith(('Marshal','King','Emperor')) else 0][:5].lower()
        if t and t in (c.get('name') or '').lower():return None
    if hit:return 'instance of '+','.join(sorted(hit))
    return None

# A plain-name Wikipedia match that is a modern administrative unit (US state, Philippine town, ...) must never stand in
# for a historical polity before that unit existed. Used by server.py only on the live-fallback path (no registry match).
MODERN_ADMIN=re.compile(r"(U\.S\. state|[Ss]tate of the United States|[Pp]rovince of (Canada|the Philippines)|Canadian province|[Mm]unicipality (in|of)|[Ss]tate (of|in) (Australia|Germany|Mexico|India|Brazil|Nigeria|Venezuela)|Australian state|German state|[Pp]rovince of (Argentina|Spain|Italy|Indonesia)|[Cc]ounty (in|of) )")
def modern_admin(c,year):
    d=(c.get('description') or '')
    return bool(MODERN_ADMIN.search(d)) and year<1900
