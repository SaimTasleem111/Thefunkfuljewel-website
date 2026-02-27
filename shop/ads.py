import requests
from dashboard.models import Product, Category
url = "https://graph.facebook.com/v20.0/act_1718068158627947/ads"
params = {
    "name": "Funkful Jewel Necklace Campaign",
    "adset_id": "23860147862360010",
    "creative": {
        "object_story_spec": {
            "page_id": "114217785080159",
            "link_data": {
                "message": "Shop our waterproof, tarnish-free jewelry collection 💎",
                "link": "https://thefunkfuljewel.com/shop/",
                "image_hash": "abcd1234efgh5678"
            }
        }
    },
    "status": "PAUSED",
    "access_token": "EAAQTyCveQGQBPjD8vPFvrLERNxM6uGzf21JEk6ZAwiLs5Dzl7BtpvplRnlm1ojV8gua9AoedcZCLvwhVi0quxTBLhgrO96Uko0ZBcHgRhHKTAzgrvzMwp9CRUuMdbI6eQslAqoyPmUG6T0ZCMshEWEfo8J2OIBJNZBwp3YBntnm3CkGiVcMqRPeZCwCTJL5nHYwcD7Q9ZB7F244I4dZCDw37moT3v4Kg6vOjjN9sRqr6lIvfLH0ZD"
}

response = requests.post(url, json=params)
print(response.json())
