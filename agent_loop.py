import ollama

# ---------------------------------------------------------
# 1. DEFINE YOUR TOOLS
# ---------------------------------------------------------
def get_weather(city: str) -> str:
    """Get the current live weather for a specific city."""

    # --- REAL API OPTION ---
    # To use a real API, uncomment the code below and add your API key:
    # import requests
    # url = f"http://api.weatherapi.com/v1/current.json?key=YOUR_KEY&q={city}"
    # try:
    #     data = requests.get(url).json()
    #     return f"{data['current']['temp_c']}°C and {data['current']['condition']['text']}"
    # except Exception:
    #     return "API unavailable."

    # --- MOCK DATA OPTION (Runs instantly without an API key) ---
    mock_database = {
        "delhi": "32°C and sunny",
        "mumbai": "30°C and extremely humid",
        "bengaluru": "24°C and pleasantly breezy",
        "new york": "14°C and raining",
        "london": "9°C and cloudy"
    }

    city_lower = city.lower().strip()
    if city_lower in mock_database:
         return f"It is currently {mock_database[city_lower]} in {city.title()}."
    return f"Live weather data is currently unavailable for {city}."


# ---------------------------------------------------------
# 2. INITIALIZE THE AGENT'S MEMORY
# ---------------------------------------------------------
# We give the agent a system prompt to define its persona and rules.
messages = [
    {
        "role": "system",
        "content": "You are a helpful, autonomous AI assistant. You have access to a weather checking tool. Always use it when a user asks about the weather."
    }
]

print("--- 🤖 AI Agent Started ---")
print("Type your questions below. Type 'exit' to quit.\n")

# ---------------------------------------------------------
# 3. THE INTERACTIVE EXECUTION LOOP
# ---------------------------------------------------------
while True:
    # Ask for user input dynamically
    user_query = input("You (e.g., 'What is the weather in Delhi?'): ")

    if user_query.lower() in ['exit', 'quit']:
        print("Shutting down agent...")
        break

    # Append user question to memory
    messages.append({"role": "user", "content": user_query})

    # Step 1: Send the conversation and available tools to Mistral
    response = ollama.chat(
        model='mistral',
        messages=messages,
        tools=[get_weather]
    )

    # Append the LLM's initial response (or tool request) to memory
    messages.append(response.message)

    # Step 2: Check if the LLM decided to use a tool
    if response.message.tool_calls:

        for tool in response.message.tool_calls:
            if tool.function.name == 'get_weather':

                # Extract the city the LLM found in your prompt
                city_arg = tool.function.arguments.get('city')
                print(f"   [System]: ⚙️ Executing Python function -> get_weather('{city_arg}')")

                # Step 3: Run the Python code
                result = get_weather(city_arg)

                # Step 4: Feed the hard data back into the LLM's memory
                messages.append({
                    'role': 'tool',
                    'content': result,
                    'name': tool.function.name
                })

        # Step 5: Send the updated memory back to the LLM for a final conversational answer
        final_response = ollama.chat(model='mistral', messages=messages)
        messages.append(final_response.message)

        print(f"\nAgent: {final_response.message.content}\n")

    else:
        # If no tool was needed (e.g., you just said "Hello"), print the standard text response
        print(f"\nAgent: {response.message.content}\n")