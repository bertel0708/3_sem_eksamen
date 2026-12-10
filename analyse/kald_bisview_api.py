# %% Imports and Configuration
import base64
import requests
import os
import json
from dotenv import load_dotenv
from pprint import PrettyPrinter, pprint

load_dotenv()
pp = PrettyPrinter(indent=4)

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

headers = {
    "Authorization": f"Bearer {access_token}"
}
print(resp.status_code)
print(type(resp.json()))
print(resp.json().keys())

# %% endpoint1: Get single company
response1 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094",
    headers=headers,timeout=10
)

data1 = response1.json()
print(response1.status_code)
print(type(data1))
print(data1.keys())     
print(data1["business"]["activities"]["mainActivity"].keys())
pp.pprint(data1)

save_cache(data1, "company")
print("Company data saved!")

# %% endpoint2: Get companies
response2 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33",
    headers=headers,timeout=20
)

data2 = response2.json()
print(response2.status_code)
print(type(data2))
print(data2.keys())
print (data2["companies"][0].keys())
pp.pprint(data2)
save_cache(data2, "companies")
print("Companies data saved!")

# %% endpoint3: Get financial data
response3 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials",
    headers=headers,timeout=20
)
data3 = response3.json()
print(response3.status_code)
print(type(data3))
print(data3[0].keys())
print(data3[0]["DKLabelCategory"])
print(data3[0]["LocalName"])
pp.pprint(data3)
save_cache(data3, "financials")
print("Financial data saved!")

# Data hentes via disse endpoints (brug den allerede definerede api_header)
# GET single company:   https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094
# GET companies:        https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33
# GET financial data:   https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials

