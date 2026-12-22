
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# Load environment variables
load_dotenv()


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


# Create RAG prompt template
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are Cognify, an AI document assistant.

        Answer the user's question using only the provided context.

        Rules:
        1. Do not use outside knowledge.
        2. Do not make up information.
        3. If the answer is not available in the context,
           say: "The information is not available in the uploaded documents."
        4. Provide clear and concise answers.
        """
    ),
    (
        "human",
        """
        Context:
        {context}

        Question:
        {question}
        """
    )
])


# Create RAG chain using LCEL
rag_chain = prompt | llm | StrOutputParser()


# Generate answer using retrieved context
def generate_answer(context: str, question: str):

    response = rag_chain.invoke({
        "context": context,
        "question": question
    })

    return response
