import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from pymongo import MongoClient
from datetime import datetime
from env import api_key,mongodb_url
import json
import traceback

def extract_wiki_to_mongo(state:str):
   url="https://en.wikipedia.org/wiki/"+ state.replace(" ","_")
   headers = {
      "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
   }

   response = requests.get(url, headers=headers)

   soup = BeautifulSoup(response.text, "html.parser")
   content=soup.get_text()

   client = OpenAI(
      api_key=api_key
   )
   prompt=f"""
   You are an information extraction system.

Your task is to carefully analyze the provided text and extract structured information ONLY if it explicitly appears in the content.

For EACH main section, include:
- A short descriptive summary (2–3 lines maximum) strictly based on the text.
- Structured fields listed under that section.

If any field or section is missing in the text, set its value as null.

DO NOT:
- Add external knowledge
- Guess or assume information
- Rewrite creatively
- Include explanations outside JSON

------------------------------------
1. Basic Information
------------------------------------
Description: A brief overview describing what the place is and its general identity (as mentioned in the text).

Fields:
- Name of the state / city / country
- Coordinates
- Country
- Region
- Previous name(s)
- Formation date
- Capital(s)
- Largest city
- Largest metropolitan area
- Number of districts
- Government body
- Governor
- Chief Minister / Head of Government
- Total area (km²)
- Population (latest available)
- Official languages

------------------------------------
2. History
------------------------------------
Description: Short summary of the historical background mentioned in the text.

Fields:
- Key historical events
- Kingdoms or empires that ruled
- Important timelines (2–5 concise bullet points, only if present)

------------------------------------
3. Geography
------------------------------------
Description: Short summary describing the physical location and natural features.

Fields:
- Location description
- Major rivers
- Mountain ranges
- Climate details
- Water supply sources
- Major lakes

------------------------------------
4. Tourism
------------------------------------
Description: Brief summary of tourism significance based on the text.

Fields:
- Important tourist places
- UNESCO World Heritage Sites (if mentioned)
- Famous temples, forts, beaches, or monuments

------------------------------------
5. Political Status / Administration
------------------------------------
Description: Short overview of the political or administrative structure.

Fields:
- Type of government
- Legislature details
- Major political parties
- Administrative divisions

------------------------------------
6. Culture
------------------------------------
Description: Brief summary of cultural identity mentioned in the text.

Fields:
- Cuisine
- Festivals
- Art, music, and dance forms
- Traditional clothing
- Religion distribution (short factual summary)

------------------------------------
7. Education
------------------------------------
Description: Short summary of the educational landscape mentioned.

Fields:
- Literacy rate
- Major universities or institutions
- Educational reputation or importance

------------------------------------
Output Rules:
- Output must be ONLY valid JSON
- Use consistent key naming
- Use null for missing values
- Do not include markdown, comments, or explanations

------------------------------------
Text to analyze:


   \"\"\"{content}\"\"\"

   """



   response = client.chat.completions.create(
      model="gpt-4o-mini",
      messages=[
         {"role": "system", "content": "You extract structured data and return JSON only."},
         {"role": "user", "content": prompt}
      ],
      temperature=0.3
   )
   import re
   data=response.choices[0].message.content
   data_clean = re.sub(r"^```.*\n|```$", "", data.strip(), flags=re.MULTILINE)

   try:
      json_data = json.loads(data_clean)  # convert string to Python dict
   except json.JSONDecodeError:
      json_data = {"raw": data}
   # with open('dataa.txt','w' ,encoding='utf-8') as f:
   #    f.write(data)
   Mongodb_url=mongodb_url
   client=MongoClient(Mongodb_url)
   db=client['memory_database']
   collection=db['memory_items_data']
   
   result=collection.update_one(
      {'state_name':state},{
         '$set':{
            'wiki_url':url,
            'content':json_data,
            'updated_at':datetime.now()
         },
         '$setOnInsert':{
            'created_at':datetime.now()
         }
      },
      upsert=True
   )
   return result



