from fastapi import FastAPI, Query
from job_queue.connection import queue
from job_queue.worker import asyn_process


app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/chat")
def chat(query: str = Query(..., description="The message to send to the chat endpoint")):
    # put the message in the queue
    job = queue.enqueue(asyn_process, query)

    # tell the user that your job is recived
    return {"status":"Queued", "job_id":job.id}


