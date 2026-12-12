.gitignore, .env y .env.example: Configurá tus API keys y asegurate de que .env y .venv/ estén ignorados por Git antes de escribir código.

config.py: Cargá las variables de entorno y parámetros base (model_name, temperature, provider) usando pydantic-settings o python-dotenv.

factory.py: Creá la función que lee config.py y devuelve la instancia configurada de ChatOpenAI o ChatAnthropic.

prompts.py: Definí el ChatPromptTemplate.from_messages con los roles (system y human) y tu variable (por ejemplo, {pregunta}).

chains.py: Importá el prompt y el modelo de la factory para armar la cadena con LCEL (prompt | model | StrOutputParser()).

main.py: Escribí el async def main() que ejecuta await chain.ainvoke({"pregunta": "..."}) e imprime el texto plano.

requirements.txt y README.md: Una vez que el script corra sin errores, congelá las dependencias y documentá cómo ejecutarlo.