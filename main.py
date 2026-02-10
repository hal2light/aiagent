import os
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function

def main():
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")
    
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    generate_content(client, messages, args.verbose)

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents= messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0,
        ),
    )
    
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    print("Response:")

    if not response.function_calls:
        print(response.text)
        return

    function_results = []
    for function_call in response.function_calls:
        function_call_result = call_function(function_call,verbose=verbose)
        if not function_call_result.parts:
            raise Exception("Error: Should be a non-empty list")
        if not function_call_result.parts[0].function_response:
            raise Exception("Error: FunctionResponse should exist")
        if function_call_result.parts[0].function_response.response == None:
            raise Exception("Error: Must have response")
        function_results.append(function_call_result.parts[0])
        tool_resp = function_call_result.parts[0].function_response.response

        if "result" in tool_resp:
            print(tool_resp["result"])
        elif "error" in tool_resp:
            print(tool_resp["error"])
        else:
            raise Exception("Error: tool response missing 'result'/'error'")

        if verbose:
            print(f"-> {tool_resp}")

if __name__ == "__main__":
    main()
