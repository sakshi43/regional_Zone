from django.shortcuts import render
from django.http import HttpResponse,JsonResponse
from pymongo import MongoClient
from .env import mongodb_url,api_key
import re,traceback
Mongodb_url=mongodb_url
client=MongoClient(Mongodb_url)
db=client['memory_database']

def home(request):
    return render(request,'home.html')
def zone_overview(request,zone_name):
    return render(request,'state.html',{
        'zone_name': zone_name
    })


def state_data(request,state_name):
    return render(request,'state_detail.html',{
        'state_name': state_name
    })
def distric_name(request,state_name):
    try:
        print(f"Fetching districts for state: {state_name}")
        districts=db.Users.find_one({state_name:{"$exists":True}},{state_name:1,'_id':0})
        if districts:
            district_list = districts[state_name]  # ← Just districts[state_name]
            print(f"Found {len(district_list)} districts for {state_name}")
            
            return JsonResponse({
                'state_name':state_name,
                'districts':district_list
            })
    except Exception as e:
        print(traceback.format_exc())
        return JsonResponse({
            'error':str(e)
        },status=500)
def state_details(request):
    try:
        state_name=request.GET.get('state_name')
        print(f"Fetching details for state: {state_name}")
        state_doc=db.memory_items_data.find_one({'state_name':state_name})
        if state_doc:
            content=state_doc['content']
            return JsonResponse({
                'state_name':state_name,
                'content':content
            })
    except Exception as e:
        print(traceback.format_exc())
        return JsonResponse({
            'error':str(e)
        },status=500)
def zone_detailed_info(request):
    
    try:
        zone_name = request.GET.get('zone_name')
        print(f"Fetching detailed info for zone: {zone_name}")
        zone_doc=db.Memory_items.find_one({'zone_name':zone_name})
        if zone_doc:
            content=zone_doc['content']
            return JsonResponse({
                'zone_name':zone_name,
                'content':content
            })
    except Exception as e:
        print(traceback.format_exc())
        return JsonResponse({
            'error':str(e)
        },status=500)
        
def zone_overview_data(request):
    
    try:
        zone_docs = db.Memory_items.find({})
        if zone_docs:

            results = []

            for zone in zone_docs:
                basic_info = zone["content"]["Basic Information"]

                states = basic_info.get("States/UTs included", [])
                population = basic_info.get("Approx Population")
                gdp = basic_info.get("Nominal GDP (USD billions)")

                results.append({
                    "zone_name": zone["zone_name"],
                    # "tagline": "The Crown of India",  
                    "stats": {
                        "states_count": len(states),
                        "population": population,
                        "gdp_usd_billion": gdp
                    }
                })
            else :
                result=[]
        return JsonResponse({
        "result": results
    })
    except Exception as e:
        print(traceback.format_exc())


    

