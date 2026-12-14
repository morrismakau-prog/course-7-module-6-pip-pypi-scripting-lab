import requests

API_URL = "https://jsonplaceholder.typicode.com/posts/1"


def fetch_data(url=API_URL, timeout=10):
    """Return the JSON body of `url`, or {} if the request fails."""
    try:
        response = requests.get(url, timeout=timeout)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}")
        return {}
    if response.status_code == 200:
        return response.json()
    return {}


if __name__ == "__main__":
    post = fetch_data()
    print("Fetched Post Title:", post.get("title", "No title found"))
