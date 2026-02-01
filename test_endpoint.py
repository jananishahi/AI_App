import requests

url = "http://localhost:8000/generate-video"

data = {"text": "Once upon a time, there was a brave knight who fought a dragon."}

response = requests.post(url, json=data)

print(response.json())
