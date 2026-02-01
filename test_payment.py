import requests

url = "http://localhost:8000/create-payment-intent"

response = requests.post(url)

print(response.json())
