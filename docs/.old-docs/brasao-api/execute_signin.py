import json

import requests

url = "https://fed-gateway.mercafacil.com/graphql"

headers = {"Content-Type": "application/json", "x-custom-origin": "brasao.com.br"}

query = """
mutation login($username: String!, $password: String!) {
  login(username: $username, password: $password) {
    accessToken
    refreshToken {
      token
    }
    consumer {
      id
      name
      email
      phone
    }
  }
}
"""

variables = {"username": "<CPF>", "password": "<senha>"}

payload = {"query": query, "variables": variables}

try:
    response = requests.post(url, headers=headers, json=payload)

    print("Status Code:", response.status_code)
    print("Response Headers (Set-Cookie):")
    if "set-cookie" in response.headers:
        print(response.headers["set-cookie"])
    else:
        print("No set-cookie header found.")

    print("\nResponse Body:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)

except Exception as e:
    print(f"Error: {e}")
