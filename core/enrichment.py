"""Conservative offline NLP: extract evidence, never infer permission."""
import re

CITIES = {'Bengaluru': r'bengaluru|bangalore', 'Mysuru': r'mysuru|mysore', 'Shivamogga': r'shivamogga|shimoga', 'Mangaluru': r'mangaluru|mangalore', 'Hubballi': r'hubballi|hubli'}
PRODUCTS = {'Oncology': r'oncology|cancer', 'Diagnostics': r'diagnostics?|diagnostic testing', 'Cardiology': r'cardiology|cardiac', 'Vaccines': r'vaccines?|vaccination'}
TYPES = {'Hospital': r'hospital', 'Laboratory': r'laborator(?:y|ies)|labs?', 'Clinic': r'clinic', 'Distributor': r'distributor', 'Pharmacy': r'pharmacy'}
INTENTS = {'Quotation request': r'quotation|quote|pricing', 'Demo request': r'demonstration|demo', 'Product inquiry': r'interested in|inquiry|enquiry|requires?|seeking'}

def extract_inquiry(text):
    if not isinstance(text, str) or not text.strip() or len(text) > 5000:
        raise ValueError('Enter an inquiry of 1–5000 characters')
    fields, evidence, warnings = {}, {}, []
    def find(field, vocabulary):
        hits = [(name, m.group()) for name, pattern in vocabulary.items() if (m := re.search(r'\b(?:'+pattern+r')\b', text, re.I))]
        if len(hits) == 1:
            fields[field], evidence[field] = hits[0]
        elif hits:
            warnings.append(f'{field}: multiple mentions; select manually')
    find('city', CITIES)
    find('organization_type', TYPES)
    # Oncology diagnostics is a single catalog category in this prototype.
    product_text = re.sub(r'\boncology\s+diagnostics?\b', 'oncology', text, flags=re.I)
    hits = [(n,m.group()) for n,p in PRODUCTS.items() if (m:=re.search(r'\b(?:'+p+r')\b',product_text,re.I))]
    if len(hits)==1:
        fields['product_interest'], evidence['product_interest']=hits[0]
    elif hits:
        warnings.append('product_interest: multiple mentions; select manually')
    # Require explicit organization label or a capitalized name ending in a type.
    m = re.search(r'(?im)^\s*(?:organization|company)\s*:\s*([^\n;,]+)', text)
    if not m:
        m = re.search(r'\b(?:[A-Z][A-Za-z0-9&.-]*\s+){1,5}(?:Hospital|Clinic|Laboratory|Labs|Diagnostics|Distributors|Pharmacy)\b', text)
    if m:
        name = (m.group(1) if m.lastindex else m.group()).strip()
        if len(name)<=250 and name.casefold().split()[0] not in {'a','an','the','our','this'}:
            fields['organization']=name
            evidence['organization']=m.group()
    emails = list(dict.fromkeys(re.findall(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', text)))
    if len(emails)==1:
        fields['email']=evidence['email']=emails[0]
    elif emails:
        warnings.append('Multiple email addresses; select manually')
    intents = [n for n,p in INTENTS.items() if re.search(r'\b(?:'+p+r')\b',text,re.I)]
    fields['inquiry_text']=text.strip()
    fields['consent_status']='unknown'
    return {'fields':fields,'evidence':evidence,'intent_mentions':intents,'warnings':warnings}
