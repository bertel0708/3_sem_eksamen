# %% Imports and Configuration
import base64
import requests
import pandas as pd 
import os
import json
from dotenv import load_dotenv

load_dotenv()

client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")
 
signin_token = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()

# %% Function to save data to cache
def save_cache(data, filename):
    os.makedirs("cache", exist_ok=True)

    with open(f"cache/{filename}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
 # %% endpoint1: Signin and Get Access Token
resp = requests.post("https://apim-prd-bisview.azure-api.net/eaaa/signin", 
                     headers={"Authorization": f"Basic {signin_token}", 
                              "Content-Type": "applicationx-www-form-urlencoded"}, 
                     data={"grant_type": "client_credentials"},
                     timeout = 5)

access_token = resp.json()['access_token']
api_header = {"Authorization": f"Bearer {access_token}"}
print(resp.status_code)
print(type(resp.json()))
print(resp.json().keys())
headers = {
    "Authorization": f"Bearer {access_token}"
}
print("Client ID loaded:", client_id is not None)
print("Client Secret loaded:", client_secret is not None)
print("Signin token generated:", signin_token is not None)
# %% endpoint1: Get single company
response1 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094",
    headers=headers,timeout=10
)

data1 = response1.json()
print(response1.status_code)
#print(data1)
df1 = pd.DataFrame(data1)
print("single company:", df1.head())
save_cache(data1, "company")
print("Company data saved!")
# %% endpoint2: Get companies
response2 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33",
    headers=headers,timeout=20
)

data2 = response2.json()
print(response2.status_code)
#print(data2)
df2 = pd.DataFrame(data2)
print("companies",df2.head())
save_cache(data2, "companies")
print("Companies data saved!")
# %% endpoint3: Get financial data
response3 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials",
    headers=headers,timeout=20
)
data3 = response3.json()
print(response3.status_code)
#print(data3)
df3 = pd.DataFrame(data3)
print("financial data:", df3.head())
save_cache(data3, "financials")
print("Financial data saved!")
# Data hentes via disse endpoints (brug den allerede definerede api_header)
# GET single company:   https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094
# GET companies:        https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33
# GET financial data:   https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials

