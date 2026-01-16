from openai import OpenAI
import os
from dotenv import load_dotenv
import json

load_dotenv(".env.local")
openai_api_key = os.environ.get("OPENAI_API_KEY")

client = OpenAI(api_key= openai_api_key)

stock_price_tool = {
    "type":"function",
    "function":{
        "name":"get_company_stock_price",
        "description":"To retrieve the stock price of a particular company",
        "parameters":{
            "type":"object",
            "properties":{
                "company_name":{
                "type":"string",
                "description":"The name of the company"}
            }
        },
        "required":["company_name"]
    }
}

def get_company_stock_price(company_name):
    return f"The stock price of {company_name} is $150"

available_tool = {"get_company_stock_price":get_company_stock_price}



while True:
    user_input = input("Input box:")
    messages = [{"role":"system","content":"You are a helpful financial assistant."}, {"role":"user","content":user_input}]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=[stock_price_tool]
    )

    
    response_message = response.choices[0].message
    if response_message.tool_calls:

        for tool_call in response.choices[0].message.tool_calls[0]

            tool_name = tool_call.function.name

            arguments_json = tool_call.function.arguments
            arguments = json.loads(arguments_json)

            print("Tool:", tool_name)
            print("Args",arguments)

            function_to_call = available_tool[tool_name]

            result = function_to_call(**arguments)

            print("Result:", result)

            messages.append(response.choices[0].message)

            messages.append({
                "role":"tool",
                "tool_call_id":tool_call.id,
                "content":result
            })

        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        print("AI: ", final_response.choices[0].message.content)

    else:
        print("AI: ", response_message)
        
        
        
