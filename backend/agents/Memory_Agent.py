from langchain.memory import ConversationBufferMemory
from langchain_ollama import ChatOllama
from Understand_Context import pipeline
import spacy

memory=ConversationBufferMemory(
    memory_key="history",
    input_key="user_input"
)
def memory_agent(user_input:str,generated_diagram:str)->str:
    memory.save_context(
        {"user_input":user_input},
        {"output":generated_diagram}
    )
    history=memory.load_memory_variables({})["history"]
    print(history)
    
def search_in_memory():

    pass
def search_if_exist():
    nlp = spacy.load("en_core_web_sm")
    pipeline("Donne-moi un diagramme de user_case pour une application de gestion de stock")
    pass
if __name__=="__main__":
    memory_agent("hellssso","bla bla bla")
    history=memory.load_memory_variables({})["history"]
    print(history)
    

    
 


