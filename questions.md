#### What is ASGI, and what role does it play between uvicorn and FastAPI?
    Uvicorn is an ASGI server that runs FastAPI applications. It’s responsible for:

        - Handling HTTP requests: Uvicorn receives incoming HTTP/HTTPS requests and routes them to the application.
        - Asynchronous I/O: Designed to handle asynchronous calls efficiently, making it faster and more scalable than synchronous servers.
        - Protocols Supported:
            . HTTP/1.1, HTTP/2
            . WebSockets
        - Production Readiness: Uvicorn’s speed and lightweight design make it suitable for production environments.

#### why we do -> output = model(**encoded_text)
    dictionary unpacking operator.
    When you run text through a Hugging Face tokenizer, it doesn't just return a single list of numbers. It returns a dictionary-like object (usually a BatchEncoding) that looks something like this:

    encoded_text = {
    'input_ids': [101, 2054, 2003, 102],
    'attention_mask': [1, 1, 1, 1],
    'token_type_ids': [0, 0, 0, 0]
    }

    Most Transformer models have a forward method that expects these specific names as arguments.

    # This is what you'd have to do without the stars
    outputs = model(
        input_ids=encoded_text['input_ids'], 
        attention_mask=encoded_text['attention_mask'],
        token_type_ids=encoded_text['token_type_ids']
    )



#### why we do detach() before numpy ?
        grad_fn=<SelectBackward0> Part
        This is the "umbilical cord" I mentioned.

        Because your tensor says grad_fn, it means it is still part of the live calculation tree.

        If you tried to do .numpy() right now, Python would look at that grad_fn and say: "Wait! This tensor is still connected to the model's brain. I can't turn it into a simple NumPy array until you cut that connection."

        .detach() effectively "deletes" that grad_fn part, leaving you with just the numbers. that can be converted to numpy array using numpy()


### Why does PyTorch require explicit model.eval() instead of auto-detecting?

    PyTorch was built primarily as a research framework. Researchers want full control over training and inference modes — they sometimes want to keep dropout active during inference (for things like Monte Carlo dropout), or run evaluation passes mid-training without leaving training mode. So PyTorch deliberately makes mode a state on the model object that you flip explicitly.
    The model can't "figure out" which mode you want because the input — a tokenized text tensor — looks identical in training and inference. There's no signal in the data that says "this is for inference." It's the intent that differs, and intent is something only the programmer knows.
    So PyTorch's design choice is: default to training mode (since you create the model with the intent to train, usually), and require explicit .eval() when you want inference. Frameworks like Keras with model.predict() hide this from you because they decided to make the call themselves. PyTorch lets you decide. Trade-off: more control, more verbosity.


### Batch Endpoint (list of texts)


### Difference between structured and unstructured logging : 
Structured : JSON ---> Helps with Filtering andd searching for debug purposes
Unstructure: Plain Text String .. readable format for humans 

Sturctured is better 


### Events List used in this project : 

| Event | Level | When |
|---|---|---|
| Server startup beginning | INFO | uvicorn starts, lifespan entered |
| Model loaded | INFO | After `load_model_tokenizer` completes |
| Server ready | INFO | After `yield`, accepting traffic |
| Request handled | INFO | One per request, with full context |
| Request failed | ERROR | A request raised an exception |
| Critical startup failure | CRITICAL | Model file missing, can't load |
| Server shutdown | INFO | Post-yield code runs |



### How to intercept Pydantic validation errors with FastAPI's exception handlers, e.g., to log them.
