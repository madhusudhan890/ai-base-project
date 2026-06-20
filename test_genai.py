import asyncio
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

async def test_genai():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    
    config = types.GenerateContentConfig(
        system_instruction="You are a helpful science teacher.",
        temperature=0.5,
        max_output_tokens=100
    )
    
    contents = [
        types.Content(role="user", parts=[types.Part.from_text(text="Explain how the internet works.")])
    ]
    
    response = await client.aio.models.generate_content(
        model='gemini-2.5-flash',
        contents=contents,
        config=config
    )
    print("Response:", response.text)

asyncio.run(test_genai())
