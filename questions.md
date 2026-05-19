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


### Liveness and Readiness !

Your FastAPI app is the kitchen. Docker/Kubernetes/whatever orchestrates it is the manager.
Liveness = "Is anyone in the kitchen?"
The orchestrator pings /health/live. If your server responds at all — anything — your process is alive. If your server doesn't respond (process crashed, hung, port not listening), the orchestrator concludes the container is dead and kills it and restarts a new one.
The check is dumb on purpose. You don't want it to be smart. If it checked "is the model loaded?" and the model takes 30 seconds to load on startup, then for the first 30 seconds the orchestrator would think your container is dead and kill it — even though it's perfectly fine, just still loading. Infinite restart loop.
So liveness should just return 200 with no real check. If the route runs, the process is alive. That's the entire signal.
Readiness = "Can you actually serve traffic?"
The orchestrator pings /health/ready to decide whether to send real user requests to your container. This is where you check "is the model loaded?". Two states:

Model loaded → ready → 200. Orchestrator routes traffic to you.
Model not loaded → not ready → 503. Orchestrator sees this and does not send user requests yet. But it doesn't kill you. It waits. It pings again in a few seconds.




### Why is the request_failed log at ERROR level, but the Pydantic validation failed → 422 event isn't logged at all by your application?
FastAPI's framework code catches the validation error before your route runs and returns a 422 automatically. uvicorn's access log records that the request happened. Your application logs (loguru) only see things your code does. So validation failures appear in uvicorn's stream but not your structured logs. That's a deliberate division — your logs are for your code's behavior, not for input that never made it to your code.



### What's the principle behind "vague to clients, detailed in logs"? Why don't you send the exception details to the client when predict_text crashes?

There are three reasons combined:

Security. Stack traces reveal internal architecture, file paths, library versions — useful for an attacker probing for vulnerabilities. You named this.
Privacy. Exception messages can sometimes contain user data, internal IDs, or other things you don't want sent back over the wire.
Usefulness. Even if security and privacy weren't issues, clients can't do anything with a Python stack trace. It's noise to them. What they need is "something went wrong, try again." What your operators need is the stack trace.



# Docker

That's a good intuition you got handed — and I want to honor what's right about it before I correct the small piece that's slightly off, because the correction matters for how the rest of milestone 5 will land.

### What's right in your friend's framing

- ✓ Docker creates a *thing* that only contains what you tell it to contain — the OS bits, the environment (Python, libraries), and your app. Nothing else from your laptop.
- ✓ It's isolated. The thing inside doesn't see your laptop's files; your laptop doesn't see the thing's internals.
- ✓ It's reproducible. The Dockerfile is the recipe; anyone running the recipe gets the same thing.
- ✓ The mental model of "a tiny stripped-down machine just for my app" is the right intuition.

### What's slightly off — and it matters

Your friend said: *"after you run the dockerfile you will have something called image — which is the virtual computer you just created."*

Almost. The slip is at the word "image." Let me untangle.

When you run the Dockerfile (`docker build`), you get an **image** — but the image is **not** the running machine. The image is the **snapshot** of what that machine looks like. It's a frozen file on your disk. It doesn't do anything by itself.

To *get* a running machine from an image, you need a second step: `docker run`. That step creates a **container** — which is the actual running, executing, doing-stuff version of the image.

**Image = recipe / snapshot / frozen blueprint.** Sits on disk. Does nothing.

**Container = a live machine started from that recipe.** Runs. Listens on a port. Executes your code.

This distinction is the one your friend collapsed, and it's the single most common confusion for people learning Docker. Let me give you the analogy that's helped a lot of people:

- The **image** is like a class in Python.
- The **container** is like an instance of that class.

You define the class once. You can create many instances. Each instance runs independently. The class itself doesn't *do* anything.

Or another analogy:

- The **image** is like a cookie cutter.
- The **container** is the cookie.

You can stamp out many cookies from one cutter. Each cookie has its own life — gets eaten, drops on the floor, whatever. The cutter doesn't change.

From one image, you can run:
- Zero containers (you built the image but never ran it).
- One container (one running copy of your service).
- A hundred containers (in production, all serving traffic).

### Where the benefit comes in — your real question

Your last question was the important one: *"I don't know how to use this image or what is its benefit."* Let me answer this concretely with your specific project.

Right now, to run your service on your laptop:

1. You have Python 3.11 installed.
2. You have a conda environment called `practice` with `transformers`, `fastapi`, `uvicorn`, `loguru`, `pytorch`, `numpy`, `scipy`, `pydantic`.
3. You have the model files on disk.
4. You have your code.
5. You type `uvicorn app:app --reload`.

Now imagine your friend wants to run your service on their laptop. They have to:
- Install Python 3.11 (the *same* version, because dependencies might differ).
- Create a conda environment.
- Install every library at the right version.
- Get the model files (download them via your script).
- Copy your code.
- Pray nothing on their machine conflicts.

This is the **"works on my machine"** problem. It's the single biggest source of frustration in software engineering. Half the time, after all that setup, something doesn't work — wrong version, wrong OS, wrong CPU architecture, conflicting library, missing system package.

Now imagine you ship them a Docker image instead. They run:

```
docker run your-image
```

That's it. The image already contains the right Python, the right libraries, the right model, the right code, the right OS bits. Your friend doesn't have to install anything (except Docker itself). The container starts, your service runs, identical to how it runs on your machine.

That's the benefit, in one word: **portability.** And it scales:

- **On your laptop**: `docker run` and your service is up.
- **On a teammate's laptop**: `docker run` and *their* service is up, identical to yours.
- **On a server in AWS**: `docker run` and a production copy is up.
- **On a hundred servers**: an orchestrator runs `docker run` a hundred times.

The image is the **unit of shipping** in modern software. You don't ship code anymore — you ship images.

Three more concrete benefits:

1. **Reproducibility.** Anyone, anywhere, gets the exact same environment. No more "works on my machine."
2. **Isolation.** Your service runs in its own little world. Doesn't pollute the host machine; the host doesn't pollute it. You can run ten different services on one machine, each with conflicting Python versions, and they don't interfere.
3. **Deployment.** Production systems run on Docker. To deploy your service to AWS, GCP, Azure, Heroku, Fly.io, or anywhere modern — you hand them an image. They handle the rest.

### So what does "running a container" actually look like?

You'll see the full picture when we do it for real, but a sketch:

1. **Build**: `docker build -t sentiment-api .` — turns your Dockerfile into an image named `sentiment-api`.
2. **Run**: `docker run -p 8000:8000 sentiment-api` — starts a container from that image, maps port 8000 inside the container to port 8000 on your laptop.
3. **Use**: open `http://localhost:8000/docs` in your browser. You see your FastAPI service. Same as before. Except now it's running *inside an isolated container*, not directly on your laptop's Python.
4. **Stop**: Ctrl+C in the terminal, or `docker stop <container-id>`. The container ends.
5. **Re-run**: `docker run` again. New container. Same image. Identical behavior.

When you ship that image to a teammate, step 1 happens once on your side (you build); they skip straight to step 2 (they run). Identical behavior on their machine.

### The mental model to lock in

Three nouns, three verbs:

- **Dockerfile** (a file you write) — `docker build` → produces an **image**.
- **Image** (a file on disk, also pushable to a registry) — `docker run` → produces a **container**.
- **Container** (a running process) — does the work. Can be stopped, restarted, killed, replaced.

You'll see this loop a hundred times during milestone 5. Edit the Dockerfile, build the image, run the container, see if it works, find a problem, edit the Dockerfile, build again. That's the development loop.

### Add this to your glossary

Now's a good moment to add the four core terms to `glossary.md`:

- **Dockerfile** — text file with instructions for building an image.
- **Image** — a packaged snapshot of an app and everything it needs to run.
- **Container** — a running instance of an image.
- **Build vs. run** — `docker build` makes an image from a Dockerfile; `docker run` makes a container from an image.

One sentence each, your own words. Don't write more.


### What is gunicorn, and why would you run multiple uvicorn workers?