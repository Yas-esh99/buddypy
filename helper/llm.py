import os
from dotenv import load_dotenv, dotenv_values
from google import genai


def llm_init():
  global client
  env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
  load_dotenv(dotenv_path=env_path, override=True)
  client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY")) 
  print("LLM Initialized")


async def chat(text:str) -> str:

  response = client.models.generate_content(
  model="gemini-2.0-flash",
  contents=text
  )
  return response.text

