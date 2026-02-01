import requests

url = "http://localhost:8000/create-paypal-order"

response = requests.post(url)

print(response.json())
