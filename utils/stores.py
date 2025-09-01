from langchain_community.document_loaders import TextLoader
from langchain_aws import BedrockEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import MarkdownHeaderTextSplitter
from dotenv import load_dotenv


load_dotenv()

loader = TextLoader("docs/aci_connectivity_analysis.md")
documents = loader.load()

headers_to_split_on = [
    ("#", "Header 1"),
    ("##", "Header 2"),
    ("###", "Header 3"),
]
md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
all_splits = md_splitter.split_text(documents[0].page_content)

embeddings = BedrockEmbeddings(
    model_id="amazon.titan-embed-text-v2:0",
    region_name='us-east-1'
)

vector_store_aci_tshoot = InMemoryVectorStore(embeddings)
vector_store_aci_tshoot.add_documents(documents=all_splits)
