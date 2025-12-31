
from pymongo import MongoClient
from env import mongodb_url,api_key
import re
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from datetime import datetime
import json
import traceback

Mongodb_url=mongodb_url
client=MongoClient(Mongodb_url)
db=client['memory_database']
collection=db['Users']

client_ai = OpenAI(api_key=api_key)


def extract_wiki_to_mongo(name: str, entity_type: str):
    """
    entity_type: 'state' or 'district'
    """

    if entity_type == "state":
        wiki_slug = name.replace(" ", "_")
    elif entity_type == "district":
        wiki_slug = name.replace(" ", "_") + "_district"
    else:
        raise ValueError("entity_type must be 'state' or 'district'")

    url = f"https://en.wikipedia.org/wiki/{wiki_slug}"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    content = soup.get_text(separator=" ", strip=True)

    prompt = f"""
    You are an information extraction assistant.

    Extract structured factual information from the following Wikipedia text.

    Rules:
    - Use ONLY the given text
    - Do NOT guess
    - If missing, set value as null
    - Return ONLY valid JSON

    Sections:
    1. Basic Information
    2. History
    3. Geography
    4. Administration
    5. Demographics
    6. Culture
    7. Education
    8. Economy (if present)

    Text:
    \"\"\"{content}\"\"\"
    """

    response = client_ai.chat.completions.create(
      model="gpt-4o-mini",
      messages=[
         {"role": "system", "content": "You extract structured data and return JSON only."},
         {"role": "user", "content": prompt}
      ],
      temperature=0.3
   )

    raw = response.choices[0].message.content
    clean = re.sub(r"^```.*?\n|```$", "", raw.strip(), flags=re.DOTALL)

    try:
        json_data = json.loads(clean)
    except json.JSONDecodeError:
        json_data = {"raw_text": clean}

    result = collection.update_one(
        {
            "name": name,
            "type": entity_type
        },
        {
            "$set": {
                "wiki_url": url,
                "content": json_data,
                "updated_at": datetime.utcnow()
            },
            "$setOnInsert": {
                "created_at": datetime.utcnow()
            }
        },
        upsert=True
    )
    print(result)
    return result


data1=collection.find_one({})


for state_name ,district_list in data1.items():
    if state_name == "_id":
        continue
    for district_name in district_list:
        extract_wiki_to_mongo(district_name, "district")