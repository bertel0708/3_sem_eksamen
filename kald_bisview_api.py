import base64
import requests
import pandas as pd
 
CLIENT_ID = "39951862-34ab-4b5e-b04b-3e1b0d49bae6"
CLIENT_SECRET = "Qrk8Q~rWVN-tpunbtkaIMdu8M2IbvXQYPGMXjaXC"
 
signin_token = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
 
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

response1 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094",
    headers=headers
)

data1 = response1.json()
print(resp.status_code)
#print(data1)
df1 = pd.DataFrame(data1)
print("single company:", df1.head())
response2 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33",
    headers=headers)

data2 = response2.json()
print(resp.status_code)
#print(data2)
df2 = pd.DataFrame(data2)
print("companies",df2.head())

response3 = requests.get(
    "https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials",
    headers=headers
)
data3 = response3.json()
print(resp.status_code)
#print(data3)
df3 = pd.DataFrame(data3)
print("financial data:", df3.head())

# Data hentes via disse endpoints (brug den allerede definerede api_header)
# GET single company:   https://apim-prd-bisview.azure-api.net/eaaa/companies/DK-11620094
# GET companies:        https://apim-prd-bisview.azure-api.net/eaaa/companies?maxSize=10&offset=33
# GET financial data:   https://apim-prd-bisview.azure-api.net/eaaa/cvr/35669825/financials

