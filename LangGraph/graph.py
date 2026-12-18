from typing_extensions import TypedDict

from langgraph.graph import StateGraph,START,END
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()


client = OpenAI()

class State(TypedDict):
    query: str
    result: str | None


# start user query 
# node to call llm api so first we have to create a node 

def chat_bot(state:State):
    response = client.chat.completions.create(
           model="gpt-4.1-nano",
           messages=[{"role":"user" , "content":state["query"]}]
       )

    state["result"] = response.choices[0].message.content
    

    return state


graph_builder = StateGraph(State)


graph_builder.add_node("chat_bot", chat_bot)
graph_builder.add_edge(START,"chat_bot")
graph_builder.add_edge("chat_bot",END)


graph_result = graph_builder.compile()


def main():
    user_input = input("Enter something please : ")

    input_formate_state = {
        "query": user_input,
        "result": None
    }
    
    final_result = graph_result.invoke(input_formate_state)

    print("this is final result ", final_result)

# end the game


main()


