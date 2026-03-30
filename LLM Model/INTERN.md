## Design Decisions
- The LLAMA3 model was selected for this project because it provides a good balance between performance and resource consumption. Compared to other Ollama-supported LLMs, LLAMA3 requires less disk space and can run efficiently in a local environment, which aligns with the project's offline and containerized architecture goals.

- Flask was chosen as the web framework due to its lightweight nature and simplicity, making it suitable for building small, independent microservices with clear REST endpoints.

- Explicit error handling mechanisms were added across services to prevent system crashes and to provide meaningful error responses, improving system robustness and debuggability.

## System implementation and structure
- Dockerfiles are used for each service to ensure environment consistency and reproducibility across different machines. This guarantees that the application behaves identically regardless of the host system.

- Docker Compose is utilized to orchestrate multiple services, including the schema service, values service, message handler service, and the Ollama LLM service. The `docker compose up` command initializes all services and exposes the required ports for inter-service communication.

- Each microservice is implemented as an independent Flask application, with its logic contained in a single `app.py` file for simplicity and maintainability.

- Ollama runs locally and is accessed from within Docker containers using `host.docker.internal`, allowing the system to interact with the LLAMA3 model without external API dependencies.

## Service Communication
- The system sends a structured prompt to the LLAMA3 model to interpret the user’s natural language input and determine the target service and configuration changes.

- The LLM returns a generated response, which is then parsed and validated by the message handler service before being applied to the configuration.

- Regular expression (Regex) filtering is applied to LLM outputs to extract valid JSON content. This is necessary because LLMs may generate additional explanatory text (e.g., “Here is your answer”), which could corrupt JSON parsing or file updates.

- Service names are validated against a predefined list to avoid invalid or unintended service access.

## End-to-End FLow
1. The user sends a natural language request to the system via the `/message` endpoint.

2. The message handler service receives the request and forwards a prompt to the LLaMA3 model to identify the target service .

3. Based on the extracted service name, the system retrieves the corresponding schema from the schema service and the current configuration values from the values service.

4. A second prompt is sent to the LLaMA3 model, instructing it to update only the relevant fields while preserving the existing JSON structure.

5. The LLM-generated response is parsed using Regex to extract a valid JSON object.

6. The updated configuration is sent to the values service, which overwrites the corresponding `.value.json` file on disk.

7. The system returns the updated JSON configuration to the user as a confirmation response.
