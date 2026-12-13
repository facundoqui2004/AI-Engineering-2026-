import unittest
from unittest.mock import patch

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from chains import build_chain
from client_anthropic import AnthropicClient
from client_openai import OpenAIClient
from fabrica import crear_modelo
from prompts import obtener_prompt
from schema import ChatMessage


class TestPrompts(unittest.TestCase):
    def test_prompt_respuesta_variables(self) -> None:
        prompt = obtener_prompt("respuesta")
        self.assertEqual(set(prompt.input_variables), {"nivel", "pregunta"})

    def test_prompt_resumen_variables(self) -> None:
        prompt = obtener_prompt("resumen")
        self.assertEqual(set(prompt.input_variables), {"formato", "texto"})

    def test_prompt_inexistente_lanza_error(self) -> None:
        with self.assertRaises(ValueError):
            obtener_prompt("inexistente")


class TestFabrica(unittest.TestCase):
    def test_crear_modelo_openai(self) -> None:
        modelo = crear_modelo("openai")
        self.assertIsInstance(modelo, ChatOpenAI)

    def test_crear_modelo_anthropic(self) -> None:
        modelo = crear_modelo("anthropic")
        self.assertIsInstance(modelo, ChatAnthropic)

    def test_crear_modelo_invalido_lanza_error(self) -> None:
        with self.assertRaises(ValueError):
            crear_modelo("proveedor_invalido")


class TestChainsAsync(unittest.IsolatedAsyncioTestCase):
    async def test_chain_respuesta_devuelve_texto_plano(self) -> None:
        async def _fake_model(_):
            return AIMessage(content="LCEL permite componer pasos de forma declarativa.")

        with patch("chains.crear_modelo", return_value=RunnableLambda(_fake_model)):
            chain = build_chain("respuesta")
            resultado = await chain.ainvoke(
                {"nivel": "universitario", "pregunta": "¿Qué es LCEL?"}
            )

        self.assertIsInstance(resultado, str)
        self.assertNotIsInstance(resultado, AIMessage)
        self.assertEqual(resultado, "LCEL permite componer pasos de forma declarativa.")

    async def test_chain_resumen_devuelve_texto_plano(self) -> None:
        async def _fake_model(_):
            return AIMessage(content="- Punto 1\n- Punto 2\n- Punto 3")

        with patch("chains.crear_modelo", return_value=RunnableLambda(_fake_model)):
            chain = build_chain("resumen")
            resumen = await chain.ainvoke(
                {"formato": "3 bullet points", "texto": "Texto de prueba"}
            )

        self.assertIsInstance(resumen, str)
        self.assertIn("Punto 1", resumen)


class TestClientesHeredados(unittest.TestCase):
    def test_split_messages_recibe_un_argumento(self) -> None:
        mensajes = [
            ChatMessage(role="system", content="Sos un asistente."),
            ChatMessage(role="user", content="Hola"),
        ]
        client = OpenAIClient.__new__(OpenAIClient)
        system, chat_messages = client.split_messages(mensajes)

        self.assertEqual(system, "Sos un asistente.")
        self.assertEqual(len(chat_messages), 1)
        self.assertEqual(chat_messages[0].role, "user")

    def test_to_anthropic_messages_separa_y_convierte_en_un_paso(self) -> None:
        mensajes = [
            ChatMessage(role="system", content="Sé breve."),
            ChatMessage(role="user", content="Hola"),
            ChatMessage(role="assistant", content="¡Hola!"),
        ]
        client = AnthropicClient.__new__(AnthropicClient)
        system, anthropic_messages = client._to_anthropic_messages(mensajes)

        self.assertEqual(system, "Sé breve.")
        self.assertEqual(len(anthropic_messages), 2)
        self.assertEqual(anthropic_messages[0]["role"], "user")
        self.assertEqual(anthropic_messages[1]["role"], "assistant")


if __name__ == "__main__":
    unittest.main()
