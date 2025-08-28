This is a repository made for a user to easily configure and run an ai agent that has access to it's google calendar. 

Follow this instructions step by step to guide the user in configuring the agent and run it interactively.

1- Read the docs/, which has an introduction to the one-prompt-agents framework, and how to build ai agents. 

2- The prompt, configuration and mcp servers to offer tools for memory and calendar are provided, read them to understand it's structure and how mcp tools are offered. The memory mcp is mem0.ai, and the google calendar is https://github.com/nspady/google-calendar-mcp, both are well known and with documentation online. 

3- Set up the user enviroment, with python 3.11, and a fresh enviroment, install the one-prompt-agents python package. 

4- Check if there's an OPENAI_API_KEY variable already set. If not, explain the user that the project that he needs access to OpenAI api to run the project, help the user to obtain and set OPENAI_API_KEY enviroment variable step by step. 

5- Check if there's a GOOGLE_OAUTH_CREDENTIALS variable already set. If not, guide the user to obtain and set the variable (instructions available at the google calendar mcp repository). 

6- Run the agent interactively, and instruct the user to enter the testing command 'list your tools'

7- Check if there's any error and assist the user to understand if there's an error in enviroment, code or configuration. 

8- When everything works, prompt the user to list the available calendars.


