from agents import build_reader_agent, build_search_agent, writer_chain, crtic_chain

def run_research_pipeline(topic : str) -> dict:

    state = {}

    # Step 1 - Search Agent Calling
    print("\n" + " ="*50)
    print("Search Agent is Working...")
    print("="*50)

    search_agent = build_search_agent()

    search_result = search_agent.invoke({
        "messages" : [("user", f"return recent, reliable and detailed information about : {topic}")]
    })
    state["search_result"] = search_result['messages'][-1].content

    print("\n search result \n", state["search_result"])

    # Step 2 - Reader Agent Calling
    # is scraping top resources
    print("\n" + " ="*50)
    print("Reader Agent Calling is scraping top resources")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages" : [("user", 
            f"Based on the following search result about : '{topic}',"
            f"Pick the most relevant URLs and scrape it for deeper content.\n\n"
            f"Search Result: \n{state["search_result"][:800]}"
            )]
    })

    state["scraped_content"] = reader_result['messages'][-1].content

    print("\n Scraped Content \n", state["scraped_content"])

    # Step 3 - Writer Chain
    print("\n" + " ="*50)
    print("Writer is drafting a report")
    print("="*50)

    research_combined = (
        f"SEARCH RESULT : \n {state['search_result']} \n"
        f"SCRAPED CONTENT : \n {state['scraped_content']} \n"
    )

    state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    print("\n Final Report \n")
    print(state["report"])

    # Step 4 - Critic Report
    print("\n" + " ="*50)
    print("Critic reviewing the report")
    print("="*50)   

    state["feedback"] = crtic_chain.invoke({
            "report" : state["report"]
    })

    print("\n Critic Report \n")
    print(state["feedback"])   

    return state


if __name__ == "__main__":
    topic = input("\n Enter Research Topic: ")
    run_research_pipeline(topic)

