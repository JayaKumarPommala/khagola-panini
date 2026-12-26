"""Final native mapping batch: local proposals, not a full derivation scheduler.

Morphological structure, lexical groups and Tripadi visibility are supplied
by the caller. Ordered instructions stay typed when execution needs a
constituent coordinate unavailable in Context. No reference trace is read.
"""
import csv
from dataclasses import replace
from functools import lru_cache
from importlib.resources import files
from .context_proposals import Context, Rule, Event, _surface
from .native_031 import matches
from .native_033 import execute as prior_execute, LONG, SHORT
from .phonology import VOWELS, CONSONANTS, parse

@lru_cache(maxsize=1)
def rules():
    with files('sanskrit_engine').joinpath('data/native_034.tsv').open(encoding='utf8',newline='') as f:
        rows=tuple(Rule(r['id'],r['text'],r['action'],r['guard'],'','','','saved_E3',r['conditions']) for r in csv.DictReader(f,delimiter='\t'))
    if len({r.id for r in rows})!=len(rows):raise ValueError('duplicate native rule')
    return rows

@lru_cache(maxsize=1)
def by_id():return {r.id:r for r in rules()}

GUNA={'a':('a',),'ā':('ā',),'i':('e',),'ī':('e',),'u':('o',),'ū':('o',),'ṛ':('a','r'),'ṝ':('a','r'),'ḷ':('a','l')}
VRDDHI={'a':('ā',),'ā':('ā',),'i':('ai',),'ī':('ai',),'e':('ai',),'ai':('ai',),'u':('au',),'ū':('au',),'o':('au',),'au':('au',),'ṛ':('ā','r'),'ṝ':('ā','r'),'ḷ':('ā','l')}
ROWS=(('k','kh','g','gh','ṅ'),('c','ch','j','jh','ñ'),('ṭ','ṭh','ḍ','ḍh','ṇ'),('t','th','d','dh','n'),('p','ph','b','bh','m'))
CLASSES={x:row for row in ROWS for x in row}
COMPARATIVE=dict(zip('प्रिय स्थिर स्फिर उरु बहुल गुरु वृद्ध तृप्र दीर्घ वृन्दारक'.split(),'प्र स्थ स्फ वर बंहि गर वर्षि त्रप् द्राघि वृन्द'.split()))
PAGHRA=dict(zip('पा घ्रा ध्मा स्था म्ना दाण् दृश् ऋ सृ शद् सद्'.split(),'पिब जिघ्र धम तिष्ठ मन यच्छ पश्य ऋच्छ धौ शीय सीद'.split()))
PRONOUNS={'dual':('युव','आव'),'jas':('यूय','वय'),'su':('त्व','अह'),'nge':('तुभ्य','मह्य'),'ngasi':('तव','मम'),'single':('त्व','म')}
CLITICS={'dual':('वाम्','नौ'),'gen_dat':('ते','मे'),'acc':('त्वा','मा')}
RETRO=dict(zip(('s',)+ROWS[3],('ṣ',)+ROWS[2]))
PALATAL=dict(zip(ROWS[0]+('h',),ROWS[1]+('jh',)))

# These are explicit downstream operation contracts, not generic "applicable" flags.
# The named target needs constituent ownership/coordinates not in Context.
INSTRUCTIONS={
 'perfect_e_delete_abhyasa':('abhyasa_and_root_vowel','replace_qualified_a_with_e_and_delete_abhyasa'),
 'yan_tail_guna':('yan_initial_tail','delete_tail_and_guna_preceding_vowel'),
 'fixed_174':('qualified_lexical_derivation','select_attested_6_4_174_fixed_form'),
 'nishtha_fixed':('qualified_causative_nishtha','select_correlated_fixed_nishtha_form'),
 'phulladi':('qualified_nishtha','phulla_t_to_l_or_other_listed_t_deletion'),
 'affix_initial_map':('affix_initial','pha_to_ayan_dha_to_eya_kha_to_ina_cha_to_iya_gha_to_iya_short'),
 'nu_or_luk':('causative_base','li_nuk_or_la_luk'),
 'rad_nishtha_n':('nishtha_t_and_preceding_d','t_to_n_and_d_to_n_if_present'),
 'delete_initial_sk':('visible_cluster_initial','delete_initial_s_or_k'),
 'retroflex_contact':('dental_retroflex_contact','dental_to_corresponding_retroflex'),
 'delete_middle_yam':('consonant_yam_yam','delete_middle_yam'),
 'delete_middle_jhar':('consonant_jhar_savarna_jhar','delete_middle_jhar'),
 'double_yar_after_rh':('vowel_rh_yar','duplicate_yar'),
 'double_yar_after_vowel':('vowel_yar_nonvowel','duplicate_yar'),
 'abhyasa_car_jash':('abhyasa_jhal','select_corresponding_car_or_jash'),
 'dental_to_l':('dental_before_l','oral_l_or_nasal_l'),
}

def transform(r,c,val,opt):
    s=c.phonemes; vs=[i for i,x in enumerate(s) if x in VOWELS]
    right=parse(c.right,'devanagari') if c.right else ()
    def ev(kind,changed=None,**kw):
        return Event(r.id,kind,val,c.stem if changed is None else _surface(changed),segments=() if changed is None else changed,optional=opt,evidence=c.evidence,**kw)
    def sub(i,new):
        if i<0:i+=len(s)
        if not 0<=i<len(s):return ()
        return (ev('rewrite_segments',s[:i]+tuple(new)+s[i+1:],target=str(i)),)
    def mv(i,table):
        if len(s)<abs(i) or not table.get(s[i]):return ()
        return sub(i,table[s[i]])
    def replace_last(old,new,nonfinal=False):
        inds=[i for i,x in enumerate(s) if x in old and (not nonfinal or i<len(s)-1)]
        return sub(inds[-1],new if isinstance(new,tuple) else (new,)) if inds else ()
    def word(w):return (ev('substitute_stem',parse(w,'devanagari')),)
    def aff(w):return (ev('replace_affix',affix=w,target=c.a),) if c.a else ()
    def instr(target,value):return (Event(r.id,'structural_instruction',value,c.stem,target=target,optional=opt,evidence=c.evidence),)
    if val in INSTRUCTIONS:return instr(*INSTRUCTIONS[val])
    if val.startswith(('guna_','vrddhi_')):
        table=GUNA if val.startswith('guna') else VRDDHI
        i=-1 if val.endswith('final') else (vs[0] if val.endswith('first_vowel') else vs[-1]) if vs else -999
        return mv(i,table) if i!=-999 else ()
    if val in {'lengthen_last_vowel','shorten_last_vowel','lengthen_prepen'}:
        i=-3 if val=='lengthen_prepen' else vs[-1] if vs else -999
        table=SHORT if val=='shorten_last_vowel' else LONG
        return mv(i,{k:(v,) for k,v in table.items()}) if i!=-999 else ()
    if val=='delete_ti':return (ev('rewrite_segments',s[:vs[-1]],target=str(vs[-1])),) if vs else ()
    if val in {'num','num_by_prefix'}:
        if not vs:return ()
        i=len(s)-1 if c.root=='मस्ज्' else vs[-1]+1
        return (replace(ev('insert_base_augment',s[:i]+('n',)+s[i:],affix='नुम्',target=str(i)),optional=opt or (val=='num_by_prefix' and not c.prefix)),)
    finals={'final_a':'a','final_e':'e','final_i':'i','final_ii':'ī','final_anusvara':'ṃ','final_ch':'ch','final_d':'d','final_k':'k','final_ss':'ṣ'}
    if val in finals:return sub(-1,(finals[val],))
    if val=='final_a_or_i':return (replace(sub(-1,('ā',))[0],optional=True),replace(sub(-1,('i',))[0],optional=True))
    if val in {'pen_to_i','pen_to_r'}:return sub(-2,('i' if val=='pen_to_i' else 'ṛ',))
    if val=='first_vowel_aa':return sub(vs[0],('ā',)) if vs else ()
    lastv={'last_vowel_a':('a',),'last_vowel_i':('i',),'last_vowel_ii':('ī',),'last_vowel_is':('i','s'),'last_vowel_u':('u',)}
    if val in lastv:return sub(vs[-1],lastv[val]) if vs else ()
    if val=='long_r_to_u':return replace_last({'ṝ'},'u')
    if val=='r_to_ra':return replace_last({'ṛ'},('r','a'))
    if val=='r_to_l':return replace_last({'r'},'l') or replace_last({'ṛ','ṝ'},'ḷ')
    if val=='pad_to_pat':return sub(-1,('t',)) if s[-3:]==('p','ā','d') else ()
    if val=='vas_to_us':
        return (ev('rewrite_segments',s[:-3]+('u','s')),) if s[-3:]==('v','a','s') else ()
    if val=='comparative_stem':return word(COMPARATIVE[c.stem]) if c.stem in COMPARATIVE else ()
    if val=='paghra_substitution':return word(PAGHRA[c.root]) if c.root in PAGHRA else ()
    if val=='denominative':return word({'hunger':'अशनाय','thirst':'उदन्य','wealth_craving':'धनाय'}[c.rel])
    if val=='feminine_numeral':return word({'त्रि':'तिसृ','चतुर्':'चतसृ'}[c.stem])
    if val.startswith('pronoun_'):
        pref=PRONOUNS[val[8:]][0 if c.stem=='युष्मद्' else 1]
        if 'm' not in s:return ()
        return (ev('rewrite_segments',parse(pref,'devanagari')+s[s.index('m')+1:],target='prefix_through_m'),)
    if val.startswith('clitic_'):
        w=CLITICS[val[7:]][0 if c.stem=='युष्मद्' else 1]
        seg=parse(w,'devanagari')
        return (ev('substitute_stem',seg,tones=tuple((i,'anudatta') for i in range(sum(x in VOWELS for x in seg)))),)
    if val=='yu_vu':return aff({'यु':'अन','वु':'अक'}[c.a])
    if val=='smat_smin':return aff({'ङसि':'स्मात्','ङि':'स्मिन्'}[c.a])
    if val.startswith('jh_to_'):
        return instr('affix_jh',{'jh_to_anta':'jh_to_anta','jh_to_a':'jh_to_a','jh_to_at':'jh_to_at'}[val])
    if val in {'delete_affix_final','delete_affix_initial','affix_initial_aa','affix_initial_ii','affix_initial_n','affix_initial_v'}:
        if not c.a:return instr('qualified_affix',val)
        a=parse(c.a,'devanagari')
        if val=='delete_affix_final':new=a[:-1]
        elif val=='delete_affix_initial':new=a[1:]
        else:new=({'affix_initial_aa':'ā','affix_initial_ii':'ī','affix_initial_n':'n','affix_initial_v':'v'}[val],)+a[1:]
        return aff(_surface(new))
    if val.startswith('idam_id_'):
        first={'idam_id_delete':(),'idam_id_to_ana':('a','n','a'),'idam_id_to_ay':('a','y')}[val]
        return (ev('rewrite_segments',first+s[2:]),) if s[:2]==('i','d') else ()
    pairs={'idam_d_to_m':({'d'},'m'),'idam_d_to_y':({'d'},'y'),'nonfinal_s_to_ss':({'s'},'ṣ'),'s_to_ss':({'s'},'ṣ'),'n_to_nn':({'n'},'ṇ'),'h_to_gh':({'h'},'gh'),'j_to_g':({'j'},'g'),'c_to_k':({'c'},'k'),'y_to_i':({'y'},'i'),'nonfinal_td_to_s':({'t','d'},'s'),'th_to_nth':({'th'},('n','th'))}
    if val in pairs:
        old,new=pairs[val];return replace_last(old,new,val.startswith('nonfinal'))
    if val in {'initial_s_to_d','initial_s_to_ss'}:return sub(0,('d' if val.endswith('_d') else 'ṣ',)) if s[0]=='s' else ()
    if val=='all_n_to_nn':return (ev('rewrite_segments',tuple('ṇ' if x=='n' else x for x in s)),) if 'n' in s else ()
    if val=='a_before_k_to_i':
        inds=[i for i in range(len(s)-1) if s[i:i+2]==('a','k')]
        return sub(inds[-1],('i',)) if inds else ()
    if val=='abhyasa_a_or_ii':return (replace(sub(vs[-1],('a',))[0],optional=True),replace(sub(vs[-1],('ī',))[0],optional=True)) if vs else ()
    if val=='abhyasa_r_to_ar':return sub(-1,('a','r'))
    if val=='abhyasa_initial_consonant':return (ev('rewrite_segments',tuple(x for i,x in enumerate(s) if i==0 or x in VOWELS)),)
    if val=='abhyasa_shar_khay':
        inds={i for i in range(1,len(s)) if s[i-1] in {'ś','ṣ','s'} and s[i] in {x for row in ROWS for x in row[:2]}}
        return (ev('rewrite_segments',tuple(x for i,x in enumerate(s) if i in inds or i==0 or x in VOWELS)),) if inds else ()
    if val=='abhyasa_palatalize':return (ev('rewrite_segments',tuple(PALATAL.get(x,x) for x in s)),)
    if val=='aspirate_bash':
        for i,x in enumerate(s):
            if x in {'b','g','ḍ','d'}:return sub(i,(CLASSES[x][3],))
        return ()
    if val in {'adas_mu','adas_mii'}:
        for i in range(len(s)-1):
            if s[i]=='d' and s[i+1] in VOWELS and (val!='adas_mii' or s[i+1]=='e'):
                new='ī' if val=='adas_mii' else 'ū' if s[i+1] in {'ā','ī','ū','e','o','ai','au','ṝ'} else 'u'
                return (ev('rewrite_segments',s[:i]+('m',new)+s[i+2:]),)
        return ()
    if val=='kaskadi_visarga':return sub(-1,('ṣ' if len(s)>1 and s[-2] in {'i','ī','u','ū','ṛ','ṝ'} else 's',))
    if val=='insert_k_t_after_nasal':return (ev('insert_boundary_augment',s+('k' if s[-1]=='ṅ' else 'ṭ',),target='stem_final'),)
    if val=='duplicate_final_nasal':return (ev('insert_boundary_augment',s+(s[-1],),target='following_initial'),)
    if val in {'final_velar','final_voiced_stop','final_voiceless_stop','final_homorganic_nasal'}:
        if s[-1] not in CLASSES:return ()
        row=CLASSES[s[-1]]
        new=ROWS[0][row.index(s[-1])] if val=='final_velar' else row[{'final_voiced_stop':2,'final_voiceless_stop':0,'final_homorganic_nasal':4}[val]]
        return sub(-1,(new,))
    if val=='anusvara_homorganic':
        return sub(-1,(CLASSES[right[0]][4],)) if right and right[0] in CLASSES else instr('following_yay_class','homorganic_anusvara')
    if val in {'right_h_to_aspirate','right_initial_dh','right_sh_to_ch'}:
        if not right:return ()
        new='dh' if val=='right_initial_dh' else 'ch' if val=='right_sh_to_ch' else CLASSES[s[-1]][3] if s[-1] in CLASSES else None
        return (ev('boundary_rewrite',s+(new,)+right[1:],members=(c.stem,c.right),target='right_initial'),) if new else ()
    raise ValueError('unknown native 034 transform '+val)

def execute(r,c):
    events=[]
    for spec in r.action.split(','):
        op,val=spec.rstrip('?').split(':',1)
        if op=='K':events.extend(transform(r,c,val,spec.endswith('?')))
        else:events.extend(prior_execute(replace(r,action=spec),c))
    return tuple(events)

def propose(context, *, rule_id=None):
    if not isinstance(context,Context):raise TypeError('Context required')
    candidates=rules() if rule_id is None else (by_id()[rule_id],) if rule_id in by_id() else ()
    return tuple(dict.fromkeys(e for r in candidates if matches(r,context) for e in execute(r,context)))
