"""Isolated readings. Number and mood belong to the source analysis."""
JOINS = {
    # RV 1.58.1 ni tundate, the padapāṭha splits ni. DCS lemma tud.
    ('01.2284','a','Lat',0):('tund','ate'),
    ('04.2016','a','AshirLin',0):('mfkz','Izwa'),
    ('02.2036','a','Lit',0):('cikit','e'),
    ('02.2036','a','Lit',6):('cikit','e'),
    ('06.2014','p','Lat',2):('fYj','anti'),
    ('06.2014','a','Lat',0):('fYj','ate'),
    ('06.2014','a','Lat',3):('fYj','ase'),
    ('06.2014','a','Lat',6):('fYj','e'),
    ('04.2019','a','Lat',0):('fjy','ate'),
    ('02.2014','a','VidhiLin',0):('duDuv','Ita'),
    ('02.2006','a','Lit',0):('pipy','e'),
    ('02.2009','a','Lit',0):('pipy','e'),
}

# pi/pī share witnesses under pyā. This cannot identify their present class.
SUBJ = {('02.2006','a','Lit'):('pIpay',False),
        ('02.2009','a','Lit'):('pIpay',False)}
