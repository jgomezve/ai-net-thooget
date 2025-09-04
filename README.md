# Multi-Agent systems in LangGraph for Network Troubleshooting


Architecture and patterns from this code are explained in [this Medium Article](https://ai.gopubby.com/evaluating-ai-agents-for-network-troubleshooting-45d2a98ee5c1)

## 🏗️ Architecture Overview


![Network Validation Graph](img/img_net_val_graph.png)


## Execution

1. Install the python dependencies. It is recommended to use a python virtual environment

            pip install -r requirements.txt

2. Update the Topology database simulated as a JSON document (`topology_db.json`). As topologies do not change very often and their discovery can be considered as a one-time operation, they are not maped into the agentic workflow



3. Create a `.env` file with the following variables

```bash
APIC_URL=<apic_url>
APIC_USERNAME=<apic_username>
APIC_PASSWORD=<apic_pasword>
NXOS_USERNAME=<nexus_switch_username>
NXOS_PASSWORD=<nexus_switch_password>
NXOS_IP=<nexus_switch_ip>
WEBEX_ACCESS_TOKEN=<webex_bot_token>
WEBEX_USER=<webex_user_email>
AWS_ACCESS_KEY_ID=<aws_bedrock_key_id>
AWS_SECRET_ACCESS_KEY=<aws_bedrock_key_secret>
```

> **Note**: These variables assume you are executing the graph via a [WebexBot](https://developer.webex.com/messaging/docs/bots) and using AmazonBedrock. If you decide to use other LLM, replace the corresponing `BaseChatModel` in the file `system/models.py` and set the required environmental variables accordingly

4. Run the bot

            python net_ai_bot.py 

5. Alternatively you can execute the Graph using [LangGraph Studio](https://docs.langchain.com/langgraph-platform/langgraph-studio)

            langgrapgh dev