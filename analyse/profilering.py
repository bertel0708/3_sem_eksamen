import pandas as pd
import json
import matplotlib.pyplot as plt
# from kald_bisview_api import hent_historik


# df_companies = pd.read_csv(r'C:\Programmering\3_Semester\Eksamen\Companies.csv')
# print(100*'-')
# # print(df_companies.head())
# # print(100*'-')
# # df_companies.info()
# # print(100*'-')
# # print(df_companies.isnull().sum())
# # print(100*'-')
# '''-------------------------------------------------------------------------------'''
# #Fjerner mellemrum, fordi der er mellemrum foran Postnummer, CVR og Status
# df_companies.columns = df_companies.columns.str.strip()
# df_companies.info()
# #Laver postnummer om til Int64, ellers kommer der .0 bag postnumre
# df_companies['Postnummer'] = df_companies['Postnummer'].astype('Int64')
# df_companies['Postnummer'].info()
# #Fjerner alle null værdier i navn rækken
# df_companies = df_companies.dropna(subset=['Navn'])
# kommunenavn = df_companies.dropna(subset=['kommuneNavn', 'Postnummer']).groupby('Postnummer')['kommuneNavn'].first()
# df_companies['kommuneNavn'] = df_companies['kommuneNavn'].fillna(df_companies['Postnummer'].map(kommunenavn))
# df_companies = df_companies.dropna(subset=['kommuneNavn'])
# df_companies['Branche'] = df_companies['Branche'].replace(['Uoplyst', 'Ukendt'], pd.NA)
# print(100*'-')
# fjern1 = df_companies['Branche'].isna() & df_companies['Status'].isin(['NORMAL', 'AKTIV'])
# print(fjern1.sum())
# df_companies = df_companies.dropna(subset=['Branche'])
# print(100*'-')
# print(df_companies.isnull().sum())
# print(100*'-')

# #Fjerner entires hvor opløstefterfusion og opløstefterfrivilliglikvidation er med
# df_companies['Status'] = df_companies['Status'].str.strip().str.upper()

# df_fuldcompanies = df_companies.copy()

# '''--------------------------------------------------------------'''
# '''Det der printes'''

# print(df_companies['Status'].nunique())
# print(df_companies['Status'].unique())
# listeafbehold = ['NORMAL', 'AKTIV']                                              #Vi har valgt disse to, der var en anden man kunne inkludere (Under rekonstruktion), men vi valgte den fra
# print(f"Antal virksomheder før statusfilter: {len(df_companies)}")
# df_companies = df_companies[df_companies['Status'].isin(listeafbehold)]
# print(f"Antal virksomheder efter statusfilter: {len(df_companies)}")
# print(df_companies['Branche'].nunique())
# print(100*'-')


# df_companies.loc[df_companies['Postnummer'] == 0, 'Postnummer'] = pd.NA
# df_companies = df_companies.dropna(subset=['Postnummer'])
# print(f'Det mindste postnummer er {df_companies['Postnummer'].min()} og det største postnummer er {df_companies['Postnummer'].max()}')
# print(f'Der er {(df_companies['Cvr'].astype(str).str.len() != 8).sum()} CVR numre der ikke har 8 cifre')
# print(f'Der er {(df_companies['Postnummer'] < 1000).sum()} postnumre der er under 1000, men disse er lovlige')
# print(f'Der er {len(df_companies[df_companies['Postnummer'] < 1000])} virksomheder med CVR mindre end 1000, men det går nok fordi det er københavn C')
# print(100*'-')

# print(df_companies.isnull().sum())
# df_companies.info()



# '''---------------------------------------------------------------------------'''
# '''Finance'''

df_finance = pd.read_csv(r'C:\Programmering\3_Semester\Eksamen\Finance.csv')

print(df_finance.head())
print(100*'-')
df_finance.info()
print(100*'-')
print(df_finance.isnull().sum())
print(100*'-')

df_finance['SlutDato'] = pd.to_datetime(df_finance['SlutDato'], errors='coerce')
df_finance['InstantDate'] = pd.to_datetime(df_finance['InstantDate'], errors='coerce')
print(df_finance['SlutDato'].min(), df_finance['SlutDato'].max())
print(df_finance['SlutDato'].dt.year.value_counts().sort_index())
print(100*'-')
df_finance.info()



print('Start:', df_finance.shape)
start_rows = len(df_finance)
df_finance = df_finance.drop_duplicates()
print('Efter fjernelse af identiske rækker:', df_finance.shape)

df_finance = (df_finance.sort_values('Value', ascending=False)
            .drop_duplicates(subset=['CVR', 'LocalName', 'SlutDato']))

print('Antal værdier nu:', df_finance.shape)
print(f"Rækker fjernet i alt: {start_rows - len(df_finance)} ({(start_rows - len(df_finance)) / start_rows:.1%})")
print('Dubletter tilbage:', df_finance.duplicated(subset=['CVR', 'LocalName', 'SlutDato']).sum())

print(100*'-')

print(df_finance.info)
print(df_finance['SlutDato'].info())
print(df_finance['InstantDate'].info())
print(df_finance.columns)
print(100*'-')
print(df_finance.isnull().sum())
print(100*'-')
print(df_finance.count())
print(100*'-')
print(df_finance['CVR'].value_counts())
print(df_finance['CVR'].value_counts().describe())
print(df_finance['CVR'].nunique())
print(100*'-')
print(df_finance['LocalName'].value_counts())
print(df_finance['LocalName'].nunique())
print(100*'-')
print(df_finance['DocType'].value_counts())
print(df_finance['DocType'].nunique())
print(100*'-')

#print(f"Andel af CVR der findes i Companies: {df_finance['CVR'].isin(df_companies['Cvr']).mean():.1%}")
#print(f"Virksomheder med regnskab: {df_companies['Cvr'].isin(df_finance['CVR']).mean():.1%}")
print(100*'-')
#print(df_finance.groupby('LocalName')['CVR'].nunique().sort_values(ascending=False).head(15))
print(100*'-')
#print(df_companies['Branche'].value_counts().head(10))
print(100*'-')
wide = df_finance.pivot_table(index=['CVR', 'SlutDato'], columns='LocalName', values='Value').reset_index()
#df = wide.merge(df_companies[['Cvr', 'Branche', 'kommuneNavn']], left_on='CVR', right_on='Cvr')
#print(df.groupby('Branche')[['GrossProfitLoss', 'ProfitLoss', 'AverageNumberOfEmployees']].median().head(10))
print(100*'-')
print(df_finance['SlutDato'].dt.year.value_counts().sort_index())
print(df_finance.groupby('CVR')['SlutDato'].nunique().value_counts())



# # '''---------------------------------------------------------------'''
# # '''==============================================================='''
# # '''RISIKOVURDERING – nøgletal for én virksomhed'''
# # '''==============================================================='''

# '''--- 1. Hent og klargør data ---'''
# def hent_noegletal(cvr, antal_aar=3):
#     d = hent_historik(cvr)
#     if d is None:
#         return None
#     p = d.pivot_table(index='SlutDato', columns='LocalName', values='Value').sort_index()
#     felter = ['Equity', 'Assets', 'CashAndCashEquivalents',
#             'ShorttermLiabilitiesOtherThanProvisions', 'LongtermLiabilitiesOtherThanProvisions',
#             'ProfitLoss', 'ProfitLossFromOrdinaryOperatingActivities',
#             'GrossProfitLoss', 'AverageNumberOfEmployees']
#     p = p.reindex(columns=felter)
#     return p.tail(antal_aar + 1)   # +1 år så udviklingen kan beregnes


# def sikker_division(a, b):
#     return (a / b.where(b > 0)).round(2)


# '''---------------------------------------------------------------'''
# '''Soliditetsgrad'''
# def soliditetsgrad(p):
#     return (sikker_division(p['Equity'], p['Assets']) * 100).rename('Soliditetsgrad (%)')

# '''----------------------------------------------------------------------------------------------'''
# '''Likviditetsgrad'''
# def likviditetsgrad(p):
#     return (sikker_division(p['CashAndCashEquivalents'],
#                             p['ShorttermLiabilitiesOtherThanProvisions']) * 100).rename('Likviditetsgrad (%)')


# '''----------------------------------------------------------------------------------------------'''
# '''Afkastningsgrad'''
# def afkastningsgrad(p):
#     return (sikker_division(p['ProfitLoss'], p['Assets']) * 100).rename('Afkastningsgrad (%)')


# '''----------------------------------------------------------------------------------------------'''
# '''Gældsgrad'''
# def gaeldsgrad(p):
#     gaeld = p['LongtermLiabilitiesOtherThanProvisions'].fillna(0) + \
#             p['ShorttermLiabilitiesOtherThanProvisions'].fillna(0)
#     return sikker_division(gaeld, p['Equity']).rename('Gældsgrad')


# '''----------------------------------------------------------------------------------------------'''
# '''Driftsresultat'''
# def driftsresultat(p):
#     return p['ProfitLossFromOrdinaryOperatingActivities'].rename('Driftsresultat')


# '''----------------------------------------------------------------------------------------------'''
# '''Cash burn'''
# def cash_burn(p):
#     aendring = p['CashAndCashEquivalents'].diff()
#     forbrug = -aendring.where(aendring < 0)
#     aar_tilbage = (p['CashAndCashEquivalents'] / forbrug).round(1)
#     return pd.DataFrame({'Ændring i likvider': aendring,
#                         'År kontanterne rækker': aar_tilbage})


# '''----------------------------------------------------------------------------------------------'''
# '''udvikling_brutto'''
# def udvikling_brutto(p):
#     return (p['GrossProfitLoss'].pct_change(fill_method=None) * 100).round(1) \
#         .rename('Udvikling bruttofortjeneste (%)')

# '''----------------------------------------------------------------------------------------------'''
# '''Udvikling i ansatte'''
# def udvikling_ansatte(p):
#     return p['AverageNumberOfEmployees'].diff().rename('Udvikling ansatte (antal)')


# '''----------------------------------------------------------------------------------------------'''
# '''Saml alle nøgletal'''
# def risikotabel(cvr):
#     p = hent_noegletal(cvr)
#     if p is None:
#         return None
#     tabel = pd.concat([soliditetsgrad(p), likviditetsgrad(p), gaeldsgrad(p),
#                     afkastningsgrad(p), driftsresultat(p), cash_burn(p),
#                     udvikling_brutto(p), udvikling_ansatte(p)], axis=1)
#     return tabel.iloc[1:]

# '''----------------------------------------------------------------------------------------------'''
# '''Kør'''

# # cvr = input("Indtast CVR-nummer: ").strip()
# # if not (cvr.isdigit() and len(cvr) == 8):
# #     print("CVR skal være 8 cifre")
# # else:
# #     tabel = risikotabel(cvr)
# #     if tabel is not None:
# #         pd.set_option('display.width', 200)
# #         print(tabel.T)

# '''----------------------------------------------------------------------------------------------'''
# '''Går du konkurs'''

# # konkurser = ['UNDERKONKURS', 'UNDERTVANGSOPLØSNING', 'UNDERREKONSTRUKTION']
# # df_konkurser = df_fuldcompanies[df_fuldcompanies['Status'].isin(konkurser)]
# # print(df_konkurser)
# # print(df_konkurser['Status'].value_counts())


# '''-------------------------------------------------------------------------'''
# ''''''

# # Sørg for samme datatype på CVR i begge tabeller
# df_companies['Cvr'] = df_companies['Cvr'].astype(int)
# df_finance['CVR'] = df_finance['CVR'].astype(int)

# # 1. Behold kun seneste regnskab pr. virksomhed
# seneste = df_finance.groupby('CVR')['SlutDato'].transform('max')
# df_finance_seneste = df_finance[df_finance['SlutDato'] == seneste]

# # 2. Pivotér: én række pr. CVR, ét nøgletal pr. kolonne
# wide = df_finance_seneste.pivot_table(index='CVR', columns='LocalName', values='Value').reset_index()

# # 3. Kobl på Companies via CVR
# df = wide.merge(df_companies[['Cvr', 'Navn', 'Branche', 'kommuneNavn', 'Status']],
#                 left_on='CVR', right_on='Cvr', how='inner').drop(columns='Cvr')

# print(df.shape)
# print('Dubletter på CVR:', df['CVR'].duplicated().sum())   # skal være 0

# df['Soliditetsgrad (%)']  = soliditetsgrad(df)
# df['Likviditetsgrad (%)'] = likviditetsgrad(df)
# df['Gældsgrad']           = gaeldsgrad(df)
# df['Afkastningsgrad (%)'] = afkastningsgrad(df)

# # 1. Regler (True/False pr. virksomhed)
# df['R_neg_egenkapital'] = df['Equity'] < 0
# df['R_underskud']       = df['ProfitLoss'] < 0

# # 2. Branchebenchmark: soliditet under branchens median
# df['Branche_median_sol'] = df.groupby('Branche')['Soliditetsgrad (%)'].transform('median')
# df['R_under_branche']    = df['Soliditetsgrad (%)'] < df['Branche_median_sol']

# # 3. Graduerede point
# # Soliditet: <10 % = 2 point, 10-30 % = 1 point, ≥30 % = 0
# df['P_soliditet'] = pd.cut(df['Soliditetsgrad (%)'], bins=[-float('inf'), 10, 30, float('inf')],
#                            labels=[2, 1, 0], right=False).astype(float).fillna(0)
# # Likviditet (cash ratio): <10 % = 2 point, 10-20 % = 1 point, ≥20 % = 0
# df['P_likviditet'] = pd.cut(df['Likviditetsgrad (%)'], bins=[-float('inf'), 10, 20, float('inf')],
#                             labels=[2, 1, 0], right=False).astype(float).fillna(0)

# # 4. Samlet score (max 10)
# df['Risikoscore'] = (df['R_neg_egenkapital'].astype(int) * 3
#                      + df['R_underskud'].astype(int) * 2
#                      + df['P_soliditet']
#                      + df['P_likviditet']
#                      + df['R_under_branche'].astype(int) * 1)

# # 5. Rød/gul/grøn
# df['Risiko'] = pd.cut(df['Risikoscore'], bins=[-1, 2, 5, 10], labels=['Grøn', 'Gul', 'Rød'])
# print(df['Risiko'].value_counts())

# df.to_csv(r'C:\Programmering\3_Semester\Eksamen\MergetDatasaet.csv', index=False)

# print(100*'-')

# print(df_companies[df_companies['Branche'] == 'Engroshandel med isenkram, varmeanlæg og tilbehør'].count())






'''-----------------------------------------------------------------------------------------------------'''
'''Opdateret version'''


# import pandas as pd
# from kald_bisview_api import hent_historik

# DATA_DIR = r'C:\Programmering\3_Semester\Eksamen'
# SEP = 100 * '-'
# AKTIVE_STATUSSER = ['NORMAL', 'AKTIV']  # Under rekonstruktion valgt fra

# # ---------- Companies ----------
# df_companies = pd.read_csv(fr'{DATA_DIR}\Companies.csv')
# df_companies.columns = df_companies.columns.str.strip()

# df_companies['Postnummer'] = df_companies['Postnummer'].astype('Int64')
# df_companies.loc[df_companies['Postnummer'] == 0, 'Postnummer'] = pd.NA
# df_companies = df_companies.dropna(subset=['Navn'])
# df_companies['Branche'] = df_companies['Branche'].replace(['Uoplyst', 'Ukendt'], pd.NA)

# # Udfyld manglende kommunenavne via postnummer
# kommunenavn = (df_companies.dropna(subset=['kommuneNavn', 'Postnummer'])
#                .groupby('Postnummer')['kommuneNavn'].first())
# df_companies['kommuneNavn'] = df_companies['kommuneNavn'].fillna(
#     df_companies['Postnummer'].map(kommunenavn))
# df_companies = df_companies.dropna(subset=['kommuneNavn'])
# df_companies['Status'] = df_companies['Status'].str.strip().str.upper()

# print(f"Antal virksomheder før statusfilter: {len(df_companies)}")
# df_companies = df_companies.dropna(subset=['Branche'])
# df_companies = df_companies[df_companies['Status'].isin(AKTIVE_STATUSSER)]
# print(f"Antal virksomheder efter statusfilter: {len(df_companies)}")
# print(f"Antal brancher: {df_companies['Branche'].nunique()}")
# print(SEP)

# # ---------- Finance ----------
# df_finance = pd.read_csv(fr'{DATA_DIR}\Finance.csv', na_values=['NULL'])
# df_finance['SlutDato'] = pd.to_datetime(df_finance['SlutDato'], errors='coerce')
# df_finance['InstantDate'] = pd.to_datetime(df_finance['InstantDate'], errors='coerce')

# start_rows = len(df_finance)
# df_finance = df_finance.drop_duplicates()
# df_finance = df_finance[~df_finance['Context'].str.contains('Retrospective', na=False)]
# # Modstridende værdier: behold rækken med størst absolut værdi
# df_finance = (df_finance.assign(abs_v=df_finance['Value'].abs())
#               .sort_values('abs_v', ascending=False)
#               .drop_duplicates(subset=['CVR', 'LocalName', 'SlutDato'])
#               .drop(columns='abs_v'))
# print(f"Finance: {start_rows} → {len(df_finance)} rækker "
#       f"({(start_rows - len(df_finance)) / start_rows:.1%} fjernet)")
# print(f"Andel af Finance-CVR der findes i Companies: "
#       f"{df_finance['CVR'].isin(df_companies['Cvr']).mean():.1%}")
# print(f"Virksomheder med regnskab: "
#       f"{df_companies['Cvr'].isin(df_finance['CVR']).mean():.1%}")
# print(SEP)

# # ---------- Nøgletal ----------
# def sikker_division(a, b):
#     return (a / b.where(b > 0)).round(2)

# def soliditetsgrad(p):
#     return (sikker_division(p['Equity'], p['Assets']) * 100).rename('Soliditetsgrad (%)')

# def likviditetsgrad(p):
#     return (sikker_division(p['CashAndCashEquivalents'],
#                             p['ShorttermLiabilitiesOtherThanProvisions']) * 100
#             ).rename('Likviditetsgrad (%)')

# def afkastningsgrad(p):
#     return (sikker_division(p['ProfitLoss'], p['Assets']) * 100).rename('Afkastningsgrad (%)')

# def gaeldsgrad(p):
#     gaeld = (p['LongtermLiabilitiesOtherThanProvisions'].fillna(0)
#              + p['ShorttermLiabilitiesOtherThanProvisions'].fillna(0))
#     return sikker_division(gaeld, p['Equity']).rename('Gældsgrad')

# def driftsresultat(p):
#     return p['ProfitLossFromOrdinaryOperatingActivities'].rename('Driftsresultat')

# def cash_burn(p):
#     aendring = p['CashAndCashEquivalents'].diff()
#     forbrug = -aendring.where(aendring < 0)
#     return pd.DataFrame({'Ændring i likvider': aendring,
#                          'År kontanterne rækker': (p['CashAndCashEquivalents'] / forbrug).round(1)})

# def udvikling_brutto(p):
#     return (p['GrossProfitLoss'].pct_change(fill_method=None) * 100).round(1) \
#         .rename('Udvikling bruttofortjeneste (%)')

# def udvikling_ansatte(p):
#     return p['AverageNumberOfEmployees'].diff().rename('Udvikling ansatte (antal)')

# def hent_noegletal(cvr, antal_aar=3):
#     d = hent_historik(cvr)
#     if d is None:
#         return None
#     felter = ['Equity', 'Assets', 'CashAndCashEquivalents',
#               'ShorttermLiabilitiesOtherThanProvisions',
#               'LongtermLiabilitiesOtherThanProvisions',
#               'ProfitLoss', 'ProfitLossFromOrdinaryOperatingActivities',
#               'GrossProfitLoss', 'AverageNumberOfEmployees']
#     p = d.pivot_table(index='SlutDato', columns='LocalName', values='Value').sort_index()
#     return p.reindex(columns=felter).tail(antal_aar + 1)

# def risikotabel(cvr):
#     p = hent_noegletal(cvr)
#     if p is None:
#         return None
#     return pd.concat([soliditetsgrad(p), likviditetsgrad(p), gaeldsgrad(p),
#                       afkastningsgrad(p), driftsresultat(p), cash_burn(p),
#                       udvikling_brutto(p), udvikling_ansatte(p)], axis=1).iloc[1:]

# # ---------- Merge: seneste regnskab + stamdata ----------
# df_companies['Cvr'] = df_companies['Cvr'].astype(int)
# df_finance['CVR'] = df_finance['CVR'].astype(int)

# seneste = df_finance.groupby('CVR')['SlutDato'].transform('max')
# df_finance_seneste = df_finance[df_finance['SlutDato'] == seneste]
# wide = df_finance_seneste.pivot_table(index='CVR', columns='LocalName', values='Value').reset_index()
# df = wide.merge(df_companies[['Cvr', 'Navn', 'Branche', 'kommuneNavn', 'Status']],
#                 left_on='CVR', right_on='Cvr', how='inner').drop(columns='Cvr')
# assert df['CVR'].duplicated().sum() == 0, 'Dubletter på CVR i merged datasæt'

# # ---------- Risikoscore ----------
# df['Soliditetsgrad (%)']  = soliditetsgrad(df)
# df['Likviditetsgrad (%)'] = likviditetsgrad(df)
# df['Gældsgrad']           = gaeldsgrad(df)
# df['Afkastningsgrad (%)'] = afkastningsgrad(df)

# df['R_neg_egenkapital']  = df['Equity'] < 0
# df['R_underskud']        = df['ProfitLoss'] < 0
# df['Branche_median_sol'] = df.groupby('Branche')['Soliditetsgrad (%)'].transform('median')
# df['R_under_branche']    = df['Soliditetsgrad (%)'] < df['Branche_median_sol']

# # Soliditet <10 % = 2 point, 10-30 % = 1, ≥30 % = 0
# df['P_soliditet'] = pd.cut(df['Soliditetsgrad (%)'],
#                            bins=[-float('inf'), 10, 30, float('inf')],
#                            labels=[2, 1, 0], right=False).astype(float).fillna(0)
# # Cash ratio <10 % = 2 point, 10-20 % = 1, ≥20 % = 0
# df['P_likviditet'] = pd.cut(df['Likviditetsgrad (%)'],
#                             bins=[-float('inf'), 10, 20, float('inf')],
#                             labels=[2, 1, 0], right=False).astype(float).fillna(0)

# df['Risikoscore'] = (df['R_neg_egenkapital'].astype(int) * 3
#                      + df['R_underskud'].astype(int) * 2
#                      + df['P_soliditet']
#                      + df['P_likviditet']
#                      + df['R_under_branche'].astype(int))

# df['Risiko'] = pd.cut(df['Risikoscore'], bins=[-1, 2, 5, 10], labels=['Grøn', 'Gul', 'Rød'])
# print(df['Risiko'].value_counts())

# df.to_csv(fr'{DATA_DIR}\MergetDatasaet.csv', index=False)

