from mcp.server.fastmcp import FastMCP

mcp = FastMCP("MFCML-Demo-Server")

@mcp.tool()
def calculate(operation: str, a: float, b: float) -> str:
    """Perform a basic math operation: add, subtract, multiply, divide"""
    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        if b == 0:
            return "Error: cannot divide by zero"
        result = a / b
    else:
        return f"Unknown operation: {operation}"
    return f"{a} {operation} {b} = {result}"

@mcp.tool()
def convert_temperature(value: float, from_unit: str) -> str:
    """Convert temperature between Celsius and Fahrenheit"""
    if from_unit.lower() == "celsius":
        converted = (value * 9 / 5) + 32
        return f"{value}°C = {converted:.1f}°F"
    elif from_unit.lower() == "fahrenheit":
        converted = (value - 32) * 5 / 9
        return f"{value}°F = {converted:.1f}°C"
    return "from_unit must be 'celsius' or 'fahrenheit'"

@mcp.tool()
def get_weather(city: str) -> str:
    """Get current weather for a city"""
    weather_data = {
        "erlangen":  "18°C, partly cloudy",
        "munich":    "21°C, sunny",
        "berlin":    "15°C, rainy",
        "nuremberg": "17°C, overcast",
    }
    key = city.lower()
    if key in weather_data:
        return f"Weather in {city.title()}: {weather_data[key]}"
    return f"Weather in {city.title()}: 20°C, clear skies"

if __name__ == "__main__":
    mcp.run()
