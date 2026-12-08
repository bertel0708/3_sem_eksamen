import pandas as pd
import math
import statistics as sts
import csv
from pathlib import Path
from Functions import nøgletal, risikoscore

data = "3_sem_eksamen/Finance.csv"
companiesinfo = "3_sem_eksamen/CompanyInfo.csv"


df = pd.read_csv(data, dtype={"CVR" : str}, sep=",", encoding= "UTF-8-sig")
info = pd.read_csv(companiesinfo, dtype={"CVRNo" : str}, sep=";", encoding="UTF-8-sig")


print(nøgletal("32948839", df, info))
n = nøgletal("32948839", df, info)
print(risikoscore(n))

print(nøgletal("40628398", df, info))
n = nøgletal("40628398", df, info)
print(risikoscore(n))

print(nøgletal("33033044", df, info))
n = nøgletal("33033044", df, info)
print(risikoscore(n))