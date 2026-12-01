import statistics as st
import pandas as pd
import json

df_companies = pd.read_csv(r'C:\Programmering\3_Semester\Eksamen\Companies.csv')
#print(df_companies.head())
#df_companies.info()
#print(df_companies.describe(include='all'))
print(df_companies.isnull().sum())
print(100*'-')
'''-------------------------------------------------------------------------------'''
#Fjerner mellemrum, fordi der er mellemrum foran Postnummer, CVR og Status
df_companies.columns = df_companies.columns.str.strip()
# Laver Brancher uden en branche om til ukendt istedet for at have et tomt felt
df_companies["Branche"] = df_companies["Branche"]
#Laver postnummer om til Int64, ellers kommer der .0 bag postnumre
df_companies['Postnummer'] = df_companies['Postnummer'].astype('Int64')
#Fjerner alle null værdier i navn rækken
df_companies = df_companies.dropna(subset=['Navn'])
#Laver uoplyst om til ukendt
df_companies['Branche'] = df_companies['Branche'].replace(['Uoplyst', 'Ukendt'], pd.NA)
# Kommuner uden postnummer kan få et kommunenavn ved hjælp af postnummeret
kommunenavn = df_companies.dropna(subset=['kommuneNavn', 'Postnummer']).groupby('Postnummer')['kommuneNavn'].first()
df_companies['kommuneNavn'] = df_companies['kommuneNavn'].fillna(df_companies['Postnummer'].map(kommunenavn))
#Sletter kommunenavne uden værdier
df_companies = df_companies.dropna(subset=['kommuneNavn'])
#Fjerner entires hvor opløstefterfusion og opløstefterfrivilliglikvidation er med
df_companies['Status'] = df_companies['Status'].str.strip().str.upper()

'''--------------------------------------------------------------'''
'''Det der printes'''

#print(df_companies['Status'].unique())
listeaffjern = ['NORMAL', 'AKTIV'] #Vi har valgt disse to, der var en anden man kunne inkludere (Under rekonstruktion), men vi valgte den fra
print(f"Antal virksomheder før statusfilter: {len(df_companies)}")
df_companies = df_companies.dropna(subset=['Branche'])
df_companies = df_companies[df_companies['Status'].isin(listeaffjern)]
print(f"Antal virksomheder efter statusfilter: {len(df_companies)}")
print(100*'-')


#Tjekker postnumre - Linje 37 fjerner postnumre der er =0
print('Postnumre')
df_companies.loc[df_companies['Postnummer'] == 0, 'Postnummer'] = pd.NA
print(f'Det mindste postnummer er {df_companies['Postnummer'].min()} og det største postnummer er {df_companies['Postnummer'].max()}')
print(f'Der er {(df_companies['Cvr'].astype(str).str.len() != 8).sum()} CVR numre der ikke har 8 cifre')
print(f'Der er {(df_companies['Postnummer'] < 1000).sum()} postnumre der er under 1000, men disse er lovlige')
print()
print(f'Der er {len(df_companies[df_companies['Postnummer'] < 1000])} virksomheder med CVR mindre end 1000, men det går nok fordi det er københavn C')

print(100*'-')


print(df_companies.dtypes)
print(100*'-')
print(df_companies.isnull().sum())
# print(df_companies[df_companies['kommuneNavn'].isnull()].head())
# print(df_companies[df_companies['Postnummer'].isnull()].head())
#print(df_companies[df_companies['Branche'].isnull()].head())
#print(df_companies['Status'].unique())


print(100*'-')
print(df_companies['Branche'].count())
print(df_companies['kommuneNavn'].count())
print(df_companies.duplicated().sum())
print(100*'-')
print((df_companies.isnull().mean() * 100).round(2))
print(100*'-')


'''---------------------------------------------------------------------------'''
'''Finance'''

df_finance = pd.read_csv(r'C:\Programmering\3_Semester\Eksamen\Finance.csv')
#print(df_finance.info)
print(df_finance.columns)
print(100*'-')
print(df_finance.isnull().sum())
print(100*'-')
print(df_finance.count())
#Enten mangler der nogle CVR ellers har de slettet nogle
print(100*'-')


print(df_finance['CVR'].nunique())
print(df_finance['LocalName'].value_counts())
print(100*'-')
print(df_finance['DocType'].value_counts())


