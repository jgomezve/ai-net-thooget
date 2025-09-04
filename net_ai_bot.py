from webex_bot.websockets.webex_websocket_client import WebexWebsocketClient
from dotenv import load_dotenv
from webexpythonsdk import WebexAPI
from graphs.graph_root import validator_graph
from langchain_core.messages import HumanMessage
import os


def message_handler(teams_message, activity):
    print(activity)
    if activity['actor']['type'] != 'PERSON':
        return
    if activity['actor']['id'] != os.getenv("WEBEX_USER"):
        return f"User {activity['actor']['displayName']} is not allowed to use this bot."

    response = validator_graph.invoke({'messages': [HumanMessage(teams_message.text)]})
    client.messages.create(teams_message.roomId, text=response['messages'][-1].content)


if __name__ == "__main__":

    load_dotenv()
    client = WebexAPI(access_token=os.getenv("WEBEX_ACCESS_TOKEN"))

    bot = WebexWebsocketClient(access_token=os.getenv("WEBEX_ACCESS_TOKEN"),
                            on_message=message_handler)
    bot.run()
