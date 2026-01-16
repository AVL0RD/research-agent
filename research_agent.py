# Define functions
# - scrape website
# - extract linkedin profile
# - extract instagram
from openai import OpenAI
from firecrawl import Firecrawl
import json
import os
from dotenv import load_dotenv
import requests

load_dotenv(".env.local")

openai_api_key = os.environ.get("OPENAI_API_KEY")
firecrawl_api_key = os.environ.get("FIRECRAWL_API_KEY")
serper_api_key = os.environ.get("SERPER_API_KEY")
rapid_api_key = os.environ.get("RAPID_API_KEY")
apify_api_key = os.environ.get("APIFY_API_KEY")

openai_client = OpenAI(api_key=openai_api_key)

firecrawl = Firecrawl(api_key=firecrawl_api_key)

def scrape_website(url):
    scrape_result = firecrawl.scrape(url,formats=['markdown'])
    
    return scrape_result

def google_search(query):
    headers = {
        'X-API-KEY': serper_api_key,
        'Content-Type':'application/json'
    }

    payload = {
        "q":query
    }

    response = requests.post("https://google.serper.dev/search",headers=headers,json=payload)

    return response.text

def extract_linkedin_profile(linkedin_url):
    headers={
        'X-rapidapi-key': rapid_api_key,
        "x-rapidapi-host": "fresh-linkedin-profile-data.p.rapidapi.com"
    }

    params = {
        'linkedin_url':linkedin_url
    }

    response = requests.get("https://fresh-linkedin-profile-data.p.rapidapi.com/enrich-lead",headers=headers,params=params)

    return response.json()

def extract_instagram(instagram_url):
    headers={
        "Authorization":f'Bearer {apify_api_key}',
        'Content-type':"application/json"
    }

    payload={
        "directUrls":[instagram_url],
        "resultsLimit":5,
        "searchType":"hashtag",
        "searchLimit":1,
        "addParentData":False
    }

    response = requests.post(f'https://api.apify.com/v2/acts/apify~instagram-scraper/run-sync-get-dataset-items?token={apify_api_key}',json=payload)
    return response.json()

def reflection(drafted_answer,reflection,next_steps):
    return "Reflection completed. Next step: " + next_steps

tools = [
{
    "type": "function",
    "function": {
        "name": "scrape_website",
        "description": "Scrape the contents of a website at the given URL and return results in markdown format.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL of the website to scrape."
                }
            },
            "required": ["url"],
            "additionalProperties": False
        }
    }
},

{
    "type":"function",
    "function":{
        "name":"extract_linkedin_profile",
        "description":"Retrieve linkedin profile information",
        "parameters":{
            "type":"object",
            "properties":{
                "linkedin_url":{
                    "type":"string",
                    "description":"url of the linkedin profile to scrape"
                }
            },
            "required":["linkedin_url"]
        }
    }
},

{
    "type":"function",
    "function":{
        "name":"google_search",
        "description":"Retrieve google search results from query",
        "parameters":{
            "type":"object",
            "properties":{
                "query":{
                    "type":"string",
                    "description":"the desired search result to be extracted"
                }
            },
            "required":["query"]
        }
    }
},

{
    "type":"function",
    "function":{
        "name":"extract_instagram",
        "description":"Retrieve instagram profile information",
        "parameters":{
            "type":"object",
            "properties":{
                "instagram_url":{
                    "type":"string",
                    "description":"url of the instagram profile to scrape"
                }
            },
            "required":["instagram_url"]
        }
    }
},

{
    "type":"function",
    "function":{
        "name":"reflection",
        "description":"Reflect on response before giving an answer",
        "parameters":{
            "type":"object",
            "properties":{
                "next_step":{
                    "type":"string",
                    "description":"the next step to take in the workflow"
                },
                "drafted_answer":{
                    "type":"string",
                    "description":"the initial response given"
                },
                "reflection":{
                    "type":"string",
                    "description":"the thought process of current step, next step and appropiate final response"
                }
            },
            "required":["next_step","drafted_answer","reflection"]
        }
    }
}
]

tool_map = {
    "scrape_website":scrape_website,
    "extract_linkedin_profile":extract_linkedin_profile,
    "google_search":google_search,
    "extract_instagram":extract_instagram,
    "reflection":reflection
}

def run_research_agent(user_input, tool_map):
    messages = [{"role":"developer","content":"You are an internet researcher, you always use tools to find latest internet data based on research topic and give detailed & conprehensive result; Never make up information"},
    {"role":"user","content":user_input}]

    while True:
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        # Extract message and append to messages array
        response_message = response.choices[0].message
        messages.append(response_message)


        # Determine if AI wants to call tool
        if not response_message.tool_calls:
            return response_message.content

        # Handle tool calls (could be multiple)
        for tool in response_message.tool_calls:
            function_name = tool.function.name
            function_args = json.loads(tool.function.arguments)

            print(f"[CALLING TOOL] {function_name}")
            print(f"[TOOL ARGS] {function_args}")

            function_to_call = tool_map[function_name]
            try:
                function_result = function_to_call(**function_args)
            except Exception as e:
                function_result = f"Error calling {function_name}:{str(e)}"


            print(f"[TOOL RESULT] {function_name} returned successfully")

            messages.append({"tool_call_id":tool.id,"role":"tool","name":function_name,"content":json.dumps(function_result)})

if __name__ == "__main__":
    user_input = input("Your question: ")
    result = run_research_agent(user_input, tool_map)
    print("\n--- FINAL ANSWER ---")
    print(result)









