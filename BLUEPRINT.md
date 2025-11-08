### Buddy's Architectural Blueprint (Version 2)

**1. Core Engine:**

*   **API Server (FastAPI):** This will be the central hub and the single entry point for all interactions with Buddy. It will handle incoming requests and send back responses.
*   **Command Processor:** This is the "brain" of Buddy. It will take the raw command from the user, understand the intent, and decide which tool or skill to use.
*   **Tool/Skill Manager:** This will be a registry of all of Buddy's abilities (e.g., web search, calculator, social media control). This modular design will allow us to easily add new skills in the future.
*   **State Manager:** This component will maintain the context of the conversation. It will remember previous interactions, allowing for more natural, multi-turn conversations.

**2. API Server (FastAPI) - Updated:**

*   Instead of multiple endpoints, we'll have a single, more powerful endpoint, let's call it `/process`.
*   This `/process` endpoint will be designed to accept different types of input in a single request:
    *   **Text commands:** A JSON field for text input.
    *   **Audio commands:** An audio file upload (e.g., WAV, MP3).
    *   **Image input:** An image file upload (e.g., PNG, JPG).
    *   **Other files:** A generic file upload for other types of documents or data.
*   The server will intelligently detect the type of input it has received and pass it to the Command Processor.

**3. Data Flow - Updated:**

The data flow will now be more sophisticated to handle the different input types:

```
   User Input (Text, Audio, Image, File)
                  |
                  v
            [API Server]
                  |
                  v
      [Input Pre-processor]  <-- (e.g., Speech-to-Text, Image Analysis)
                  |
                  v
         [Command Processor]
                  |
                  v
        [Tool/Skill Manager]
                  |
                  v
            [Selected Tool]
                  |
                  v
               [Result]
                  |
                  v
         [Command Processor]
                  |
                  v
            [API Server]
                  |
                  v
              User Output
```

1.  The user sends a request to the `/process` endpoint with any combination of text, audio, image, or other files.
2.  The **API Server** receives the request.
3.  An **Input Pre-processor** module will handle the different data types:
    *   If audio is received, it will be transcribed to text using a speech-to-text tool.
    *   If an image is received, it can be analyzed by a computer vision tool.
    *   Text and other files are passed through directly.
4.  The processed input is then sent to the **Command Processor**, which determines the user's intent.
5.  The rest of the flow remains the same: the appropriate tool is selected, executed, and a response is sent back to the user.

**4. Memory and Personal Data Management**

To ensure Buddy has a reliable and comprehensive memory, the **`StateManager`** will be responsible for two layers of memory, capable of handling various data types.

**a. Short-Term Memory (Conversation History):**

*   **Purpose:** To track the immediate back-and-forth of a conversation, allowing Buddy to understand context (e.g., knowing that "he" refers to a person mentioned earlier).
*   **Implementation:** A session-based log of messages, managed by the `StateManager`.

**b. Long-Term Memory (Persistent Knowledge):**

*   **Purpose:** To remember key facts, user preferences, and important information across all conversations.
*   **Implementation:** A persistent, user-specific knowledge base (like a simple database) managed by the `StateManager`.

**c. Multi-modal Memory Integration:**

The long-term memory will be designed to store more than just text. It will create structured data that links information from all input types:

*   **Chat (Text):** The `CommandProcessor` will identify key information in your messages (e.g., "My son's name is Leo") and instruct the `StateManager` to save it as structured data (`{"son_name": "Leo"}`).
*   **Images:** When you upload an image with a description (e.g., "This is my summer house"), Buddy will save a reference to the image file along with the description in your long-term memory.
*   **Files (PDFs, etc.):** Using specialized tools, Buddy can parse uploaded files (like a ticket or a resume), extract key information, and save it to your long-term memory at your request.

This unified memory system will be the key to making Buddy a truly personal and intelligent assistant.
