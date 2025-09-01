from langchain_aws import ChatBedrock
import logging

logging.getLogger("langchain_community.chat_models.bedrock").setLevel(logging.WARNING)

llm = ChatBedrock(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    model_kwargs=dict(temperature=0),
    region="us-east-1"
)
