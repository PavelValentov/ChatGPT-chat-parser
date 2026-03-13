# Specification: ChatGPT Chat Extractor

## 1. Goal
To extract chat history from the ChatGPT interface (specifically voice chats that are otherwise unexportable) by programmatically scrolling through the conversation, selecting content, and saving it to a local file.

## 2. Requirements
- **Input:** An active ChatGPT window (Browser or Desktop App).
- **Process:**
    1.  Focus the ChatGPT window.
    2.  Identify the chat container.
    3.  Iteratively:
        - Scroll up/down to reveal message blocks.
        - Extract text content (Question/Answer pairs).
        - Handle duplicate detection (to avoid double-saving during scrolling).
    4.  **Output:** A Markdown or Text file saved to:
        `./output/ChatGPT_Export_[Date]_[Time].md`

## 3. Technical Strategy (macOS)
- **Primary Tool:** Python + `PyAutoGUI` (for UI control) + `pyperclip` (for clipboard access).
- **Alternative:** AppleScript for browser-specific DOM extraction (Chrome/Safari).
- **Extraction Method:** 
    - *Method A (UI-based):* Simulating "Cmd+A", "Cmd+C" is risky as it might grab sidebars.
    - *Method B (DOM-based):* Injecting a JS snippet via AppleScript into the browser to find all `div` elements with message classes and join their text. **(Recommended for Browsers)**
    - *Method C (Accessibility-based):* Using `pyobjc` to traverse the UI tree and find text fields. **(Best for Desktop App)**

## 4. Proposed Workflow
1.  **Initialize:** Check for ChatGPT process.
2.  **Navigation:** User provides the name of the chat or script identifies the current active chat.
3.  **Extraction Loop:**
    - Execute JS/UI command to grab current visible messages.
    - Scroll.
    - Append new messages to the buffer.
4.  **Finalize:** Format buffer into Markdown and write to disk.
