from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI,Query
from .client.rq_client import task_queue
from .queues.worker import process_query
app = FastAPI()

@app.get("/")
 
def root():
    return {"message": "RAG Queue Server is running."}

@app.post("/chat")
def chat(query: str = Query(..., description="User query to process")):
    
    job = task_queue.enqueue(process_query, query)
    return {"status": "queued", "job_id": job.id}   


@app.get("/job_status")
def get_job_result(job_id: str = Query(..., description="Job ID to check status for")):
    job = task_queue.fetch_job(job_id)
    print(f"Checking status for job_id: {job_id}, found job: {job}")
    if job is None:
        return {"status": "error", "message": "Job not found."}
    elif job.is_finished:
        return {"status": "finished", "result": job.result}
    elif job.is_failed:
        return {"status": "failed", "message": str(job.exc_info)}
    else:
        return {"status": "processing"}
    