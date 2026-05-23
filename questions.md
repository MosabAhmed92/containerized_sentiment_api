#### What is ASGI, and what role does it play between uvicorn and FastAPI?
Uvicorn is an ASGI server that runs FastAPI applications. It’s responsible for:

- Handling HTTP requests: Uvicorn receives incoming HTTP/HTTPS requests and routes them to the application.

- Asynchronous I/O: Designed to handle asynchronous calls efficiently, making it faster and more scalable than synchronous servers.  

- Protocols Supported:

	. HTTP/1.1, HTTP/2

  

	. WebSockets

- Production Readiness: Uvicorn’s speed and lightweight design make it suitable for production environments.
  

### why we do -> output = model(**encoded_text)
dictionary unpacking operator.

When you run text through a Hugging Face tokenizer, it doesn't just return a single list of numbers. It returns a dictionary-like object (usually a BatchEncoding) that looks something like this:

	encoded_text = {
	'input_ids': [101, 2054, 2003, 102], 
	'attention_mask': [1, 1, 1, 1],
	'token_type_ids': [0, 0, 0, 0]
	}

Most Transformer models have a forward method that expects these specific names as arguments.

#### This is what you'd have to do without the stars

	outputs = model(
	input_ids=encoded_text['input_ids'],
	attention_mask=encoded_text['attention_mask'],
	token_type_ids=encoded_text['token_type_ids']
	)


### why we do detach() before numpy ?

  

grad_fn=<SelectBackward0> Part


This is the "umbilical cord" I mentioned.
Because your tensor says grad_fn, it means it is still part of the live calculation tree. 
If you tried to do .numpy() right now, Python would look at that grad_fn and say: "Wait! This tensor is still connected to the model's brain. I can't turn it into a simple NumPy array until you cut that connection."
  
.detach() effectively "deletes" that grad_fn part, leaving you with just the numbers. that can be converted to numpy array using numpy()


### Why does PyTorch require explicit model.eval() instead of auto-detecting?
 
PyTorch was built primarily as a research framework. Researchers want full control over training and inference modes — they sometimes want to keep dropout active during inference (for things like Monte Carlo dropout), or run evaluation passes mid-training without leaving training mode. So PyTorch deliberately makes mode a state on the model object that you flip explicitly.

The model can't "figure out" which mode you want because the input — a tokenized text tensor — looks identical in training and inference. There's no signal in the data that says "this is for inference." It's the intent that differs, and intent is something only the programmer knows.

So PyTorch's design choice is: default to training mode (since you create the model with the intent to train, usually), and require explicit .eval() when you want inference. Frameworks like Keras with model.predict() hide this from you because they decided to make the call themselves. PyTorch lets you decide. Trade-off: more control, more verbosity.

  

### Batch Endpoint (list of texts) - As input from the user (PATCH)

  

  

### Difference between structured and unstructured logging :

  

- Structured : JSON ---> Helps with Filtering and searching for debug purposes

- Unstructured: Plain Text String .. readable format for humans

Structured is better

  

### Events List used in this project :

 
| Event                    | Level    | When                                           |
|--------------------------|----------|------------------------------------------------|
| Server startup beginning | INFO     | uvicorn starts, lifespan entered               |
| Model loaded             | INFO     | After `load_model_tokenizer` completes         |
| Server ready             | INFO     | After `yield`, accepting traffic               |
| Request handled          | INFO     | One per request, with full context             |
| Request failed           | ERROR    | A request raised an exception                  |
| Critical startup failure | CRITICAL | Model file missing, can't load                 |
| Server shutdown          | INFO     | Post-yield code runs                           |
  
### How to intercept Pydantic validation errors with FastAPI's exception handlers, e.g., to log them.

  

#### Liveness and Readiness !

  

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

  

  

-  **On your laptop**: `docker run` and your service is up.

  

-  **On a teammate's laptop**: `docker run` and *their* service is up, identical to yours.

  

-  **On a server in AWS**: `docker run` and a production copy is up.

  

-  **On a hundred servers**: an orchestrator runs `docker run` a hundred times.

  

  

The image is the **unit of shipping** in modern software. You don't ship code anymore — you ship images.

  

  

Three more concrete benefits:

  

  

1.  **Reproducibility.** Anyone, anywhere, gets the exact same environment. No more "works on my machine."

  

2.  **Isolation.** Your service runs in its own little world. Doesn't pollute the host machine; the host doesn't pollute it. You can run ten different services on one machine, each with conflicting Python versions, and they don't interfere.

  

3.  **Deployment.** Production systems run on Docker. To deploy your service to AWS, GCP, Azure, Heroku, Fly.io, or anywhere modern — you hand them an image. They handle the rest.

  

  

### So what does "running a container" actually look like?

  

  

You'll see the full picture when we do it for real, but a sketch:

  

  

1.  **Build**: `docker build -t sentiment-api .` — turns your Dockerfile into an image named `sentiment-api`.

  

2.  **Run**: `docker run -p 8000:8000 sentiment-api` — starts a container from that image, maps port 8000 inside the container to port 8000 on your laptop.

  

3.  **Use**: open `http://localhost:8000/docs` in your browser. You see your FastAPI service. Same as before. Except now it's running *inside an isolated container*, not directly on your laptop's Python.

  

4.  **Stop**: Ctrl+C in the terminal, or `docker stop <container-id>`. The container ends.

  

5.  **Re-run**: `docker run` again. New container. Same image. Identical behavior.

  

  

When you ship that image to a teammate, step 1 happens once on your side (you build); they skip straight to step 2 (they run). Identical behavior on their machine.

  

  

### The mental model to lock in

  

  

Three nouns, three verbs:

  

  

-  **Dockerfile** (a file you write) — `docker build` → produces an **image**.

  

-  **Image** (a file on disk, also pushable to a registry) — `docker run` → produces a **container**.

  

-  **Container** (a running process) — does the work. Can be stopped, restarted, killed, replaced.

  

  

You'll see this loop a hundred times during milestone 5. Edit the Dockerfile, build the image, run the container, see if it works, find a problem, edit the Dockerfile, build again. That's the development loop.

  

  

### Add this to your glossary

  

  

Now's a good moment to add the four core terms to `glossary.md`:

  

  

-  **Dockerfile** — text file with instructions for building an image.

  

-  **Image** — a packaged snapshot of an app and everything it needs to run.

  

-  **Container** — a running instance of an image.

  

-  **Build vs. run** — `docker build` makes an image from a Dockerfile; `docker run` makes a container from an image.

  
  
  

One sentence each, your own words. Don't write more.

  
  
  
  

### What is gunicorn, and why would you run multiple uvicorn workers?

- uvicorn -- concurrency -->> one processor handles all the requests 

- gunicorn -- parallelism -->> multiple processors (uvicorn workers) handles the requests under the supervision of the gunicorn. each worker loads its own copy of the model into memory. That's the trade-off you learned (2 workers = 2× model RAM)

  
  
  

### when do i need to have a root user and a non root user in docker ?

- root is the default; it can do anything in the container.
- you switch to non-root deliberately to limit damage.
- if the app is compromised, a non-root attacker is boxed into low privileges instead of controlling everything.



### Multi-Stage in Docker !

  

#### The problem multi-stage solves

  

Think about what's currently inside your image. To _install_ your Python packages, you needed `pip`, the package downloads, build tools, compilers in some cases, caches, temporary files. All of that machinery was necessary at **build time** — pip had to do its work.

  

But once the packages are installed, do you still need pip's download cache? The build tools? The temporary files pip created while unpacking torch? No. They're construction equipment. Once the building is built, the scaffolding, the cement mixers, the cranes — none of that belongs in the finished building. But right now, your image keeps all of it.

  

Here's the analogy. Imagine you hire a construction crew to build a house. They bring trucks, scaffolding, power tools, spare lumber, a porta-potty. They build the house. Then they _leave_ — they take their equipment with them. What you're left with is the house: clean, finished, just the thing you wanted to live in.

  

A normal single-stage Dockerfile is like hiring the crew, building the house, and then... letting all the trucks and scaffolding and porta-potties stay parked in your living room forever. The house works, but it's cluttered with construction equipment you'll never use again.

  

A **multi-stage build** is the proper version: build the house in one stage (with all the equipment), then move _only the finished house_ into a fresh, empty lot — leaving every truck and tool behind. The final image is just the house.

  

#### How it actually works — two FROMs

  

A multi-stage Dockerfile has **more than one `FROM` statement**. Each `FROM` starts a new "stage" — think of it as a separate workspace. Stages are numbered or named.

  

The trick is the final stage can **copy specific things out of an earlier stage** and ignore everything else from it. Whatever you don't explicitly copy forward gets thrown away when the build finishes. Only the last stage becomes your actual image.

  

So the structure becomes:

  

```

# Stage 1: the build stage — has all the construction equipment

FROM python:3.11-slim AS builder

... install everything, with all the build machinery ...

  

# Stage 2: the final stage — fresh empty lot

FROM python:3.11-slim

... copy ONLY the finished packages from the builder stage ...

... copy your code ...

... run as nonroot, set CMD ...

```

  

The `AS builder` names the first stage so the second stage can reference it. The second `FROM` starts completely fresh — a brand-new `python:3.11-slim` with nothing extra. Then you reach back into the `builder` stage and pull forward only the installed packages, leaving pip's cache, build tools, and temporary clutter behind in the discarded builder stage.

  

#### The hard part — where do installed packages actually live?

  

To copy "only the finished packages" forward, you need to know **where pip puts them**. This is the part you'll need to understand, because it's the crux of multi-stage for Python.

  

When pip installs a package, it goes into Python's "site-packages" directory. On your slim image, that's somewhere like `/usr/local/lib/python3.11/site-packages/`. The executables (like the `gunicorn` and `uvicorn` commands) go into `/usr/local/bin/`.

  

So in your final stage, you'd copy those two locations from the builder:

  

- The site-packages directory (the libraries themselves).

- The bin directory (the command-line entry points like `gunicorn`).

  

This is where multi-stage for Python gets fiddly. If you copy site-packages but forget the bin directory, your packages are installed but the `gunicorn` command isn't found. If paths don't match between stages, things break.

  

There's an important subtlety: **the Python version and base image must match between stages.** If your builder uses `python:3.11-slim` and your final stage uses `python:3.12-slim`, the site-packages paths won't line up (`python3.11` vs `python3.12` directories) and you'll get import errors. Keep both stages on the exact same base.

  

#### A cleaner approach — virtual environments

  

There's a tidier pattern that sidesteps the "copy site-packages AND bin separately" fiddliness. Instead of installing into the system Python, you create a **virtual environment** in the builder stage, install everything into it, then copy the _entire venv directory_ forward as one unit.

  

A venv is a self-contained folder that holds both the libraries and the executables together. Copy that one folder, set your PATH to use it, done. One COPY instead of two, and no path-matching headaches.

  

The pattern:

  

```

# Builder stage

FROM python:3.11-slim AS builder

... create a venv at /opt/venv ...

... install requirements into the venv ...

  

# Final stage

FROM python:3.11-slim

COPY --from=builder /opt/venv /opt/venv

... set PATH so the venv's python/gunicorn are used ...

... copy code, set user, CMD ...

```

  

`COPY --from=builder` is the key new syntax. It says "copy from the stage named builder, not from my laptop." That's how the finished house moves to the fresh lot.

  

#### What you actually gain

  

Be honest about the payoff for _your_ project, because it's smaller than you might expect:

  

For a service dominated by **torch** (~2GB) and your **model** (~500MB), the construction-equipment savings (pip cache, build tools) are real but proportionally small — maybe a few hundred MB off a 2.5GB image. You won't see the image shrink to a tenth its size. Torch and the model dominate, and those have to be in the final image regardless.

  

Where multi-stage _really_ pays off is projects that need heavy build tooling — compiling C extensions, build-time-only dependencies (compilers, dev headers, npm for a frontend build) — that would otherwise bloat the runtime image. For those, multi-stage can cut image size dramatically and reduce attack surface (no compilers sitting in production).

  

So why do it for your project at all? **To learn the pattern.** It's everywhere in real production Dockerfiles, and this is a controlled, low-risk place to learn it. You'll see modest size savings, and more importantly you'll understand multi-stage when you hit a project where it matters enormously.

  

### Design questions (Multi-Stage concept) before you write

  

Don't write anything yet. Answer these in your own words — they'll tell me whether the concept landed:

  

1.  **Why does the final stage start with a fresh `FROM` instead of continuing from the builder stage?** What's the point of starting clean?

  

start clean so the cruft from `pip install` (download caches, build temporaries) doesn't ride along into the final image. Precise version: it's not that the files get _installed_ — it's that pip generates a lot of _intermediate_ junk during installation (cached downloads, wheels, build artifacts) that you don't need once the packages are in place. Starting fresh and copying only the finished packages leaves that junk behind in the discarded builder stage.

  

2.  **What's the minimum you must carry forward from the builder stage into the final stage for your service to run?** Think about both the libraries and your application code.

"Carry all the important libraries" — yes. But name _what_ you carry and _how_. Two things must move from builder to final stage:

  

-  **The installed packages** (the venv, or site-packages + bin) — via `COPY --from=builder`.

-  **Your application code** (`app.py`, `predict.py`, `loader.py`, `schemas.py`, the model directory) — this comes from your _laptop_, not the builder, via a normal `COPY . .`.

  

Important distinction: the libraries come _from the builder stage_; your code comes _from your laptop_. Two different sources, two different COPY forms. Don't install requirements again in the final stage — that would defeat the whole point. You install once (in builder), copy the result forward.

  

3.  **Where in the final stage do the non-root user and the gunicorn CMD go?** You already did those in the single-stage version — do they live in the builder stage, the final stage, or both? Why?

  

Non-root user and CMD live in the **final stage**, because that's the stage that becomes the running image. The builder stage is throwaway scaffolding — it doesn't need a non-root user or a CMD; nobody ever _runs_ the builder stage. Good.

  

One subtlety to hold: the `useradd` and `USER` go in the final stage, _after_ you've copied everything in as root (you need root to copy and to place files), then switch to nonroot before CMD. Same ordering logic as the single-stage version.

  
  

4.  **Honest one: given what I just told you about torch and your model dominating the image size — do you expect a big size reduction or a small one? Why?**

  

You said "small reduction because my app is small compared to production apps." The _conclusion_ is right (small reduction) but the _reason_ is wrong.

  

It's not about your app being small. Your image is **2.5GB** — that's not small. The reason the reduction is small is specific: **torch (~2GB) and your model (~500MB) dominate the image, and both must be in the final stage no matter what.** Multi-stage only removes the _build cruft_ (pip caches, build tools) — maybe a few hundred MB. It can't remove torch or the model, because your service genuinely needs them at runtime.

  

So the precise reasoning is: _"Small reduction, because the two biggest things in my image — torch and the model — are runtime requirements that must be carried forward regardless. Multi-stage only strips the build-time cruft, which is a small fraction of my total size."_

  

The distinction matters because it tells you _when_ multi-stage gives a big win: when build-time stuff is large relative to runtime stuff (heavy compilers, dev headers, frontend build chains). Your project is the opposite — runtime-heavy, build-light. So small win. Get the reasoning right and you'll know when to reach for this technique in future.

  
  

### Final Questions :

  

#### a. Multi-stage: Why does the builder stage get thrown away, and what specifically survives into the final image? What does the discarding actually save you?

the main purpose behind the builder stage is to get the environemt ready without its residual so thrwoing it a way and get to buld a clean (less size) image we need to build the evronment in one stage and have the application running on the other stage - what survives is the environment with the necessary librearies needed to run the application.

  
  
  

#### b. The PATH bug: In your own words now — why did '/opt/venv/bin:$PATH' (single quotes) break useradd, when useradd was present in the image the whole time?

  

With single quotes, '/opt/venv/bin:$PATH', the shell does not expand $PATH. It treats $PATH as five literal characters. So your PATH becomes the literal string:

/opt/venv/bin:$PATH

The real system folders — /usr/sbin, /usr/bin, /bin — are gone from the list entirely. When you type useradd, the shell looks only in /opt/venv/bin (and in a folder literally named $PATH, which doesn't exist), doesn't find useradd, and says "not found" — even though the file is sitting in /usr/sbin the whole time.

The one-sentence version: single quotes stopped $PATH from expanding, so the system folders got erased from the search list, so the shell couldn't find useradd even though it existed.

Restate that in your own words — but get the mechanism in there: single quotes → $PATH didn't expand → system folders dropped out of the search list → shell couldn't find the tool. Not "it was confused."

  
  

#### c. The three hardening changes together (non-root user, gunicorn workers, multi-stage): for each one, name the single production concern it addresses. One phrase each is fine.

  

##### non-root user :

By default, the process inside a container runs as root — the all-powerful user. The risk: if your app has a security hole (a crafted input that tricks it into running attacker code), that code runs as root inside the container. Root can read/write/delete anything in the container, install software, and — if the container is misconfigured — potentially escape to attack the host machine.

Running as nonroot is damage limitation. If an attacker breaks in, they're an unprivileged user: they can't tamper with system files, can't install things, and have a much harder time escalating to attack the host. The break-in is contained.

The one-phrase version: non-root user → limits the blast radius if the app is compromised (an attacker who breaks in has minimal privileges instead of full root).

  

##### gunicorn :

splitting the work between multiple uvocorn workers -- so parallelism

  
  
  

##### multi=-stage :

reduce the size of the final image (makes sense for production size application)

  


## Automated Testing

  

### Why do automated tests matter more as a project grows? (You answered a version of this early — restate it now that you've actually built the suite.)

Automated testing works by setting testing points for a specific endpoints or functions within the application, the bigger the project you might get lost where does the error comes from..

  

### What are the three beats of a test, and what is each beat in your test_classify_valid_response?

ARRANGE, ACT , ASSERT ..

ARRANGE --> setting the client

ACT ---> sending a request (json)

ASSERT ---> where we get to know the endpoint works as it should - checking the reponse

  

### Why did you test that label is one of three allowed values and score is between 0 and 1, rather than testing that a specific sentence returns a specific label? (The contract-vs-fragile-value distinction.)

  

becasue as per the reponse schema we defines and what the model returns we just run the test on the reponse to make sure the reponse we get is as per the contract , but if we define the for a specific sentence and a specific label this will be fragile

  

### What does the client fixture do, and how does a test "ask for" it? (Mention dependency injection — the parameter-name wiring.)

  

The client fixture helps with broadcasting the same client fornall the testing functions.

  

### What's the trade-off between function scope and session scope, and why is session scope safe for your suite specifically?

  

as i mentioned on the previous answer