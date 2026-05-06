import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    try:
        load_dotenv()
        api_key = os.environ.get("GEMINI_API_KEY")
    except RuntimeError():
        raise RuntimeError("environment variable not found")
    
    parser = argparse.ArgumentParser(description = "Chatbot")
    parser.add_argument("user_prompt", type = str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key = api_key)
    model = "gemini-2.5-flash-lite"

    for _ in range(20):
        response = client.models.generate_content(model=model, 
                                                contents= messages,
                                                config=types.GenerateContentConfig(tools=[available_functions],
                                                                                    system_instruction=system_prompt,
                                                                                    temperature=0))
        if response.usage_metadata == None:
            raise RuntimeError("failed API request")

        ptc = response.usage_metadata.prompt_token_count
        ctc = response.usage_metadata.candidates_token_count

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {ptc} \nResponse tokens: {ctc}")
        
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if response.function_calls:
            function_results = []
            for call in response.function_calls:
                function_call_result = call_function(call)
                if not function_call_result.parts:
                    raise Exception("Empty .parts list in returned function_call object")
                if not function_call_result.parts[0].function_response:
                    raise Exception("Empty FunctionResponse object")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("Empty function result")
                
                function_results.append(function_call_result.parts[0])
                
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

        else:
            print(response.text)
            break
        
        messages.append(types.Content(role="user", parts=function_results))

    else:
        print("Loop ended before response was made")
        sys.exit(1)


if __name__ == "__main__":
    main()
