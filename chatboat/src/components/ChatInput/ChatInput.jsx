import { useState } from "react";
import "./ChatInput.css";

function ChatInput({ onSend, loading }) {

    const [text, setText] = useState("");

    const handleSend = () => {

        if (text.trim() === "") return;

        onSend(text);

        setText("");
    };

    const handleKeyDown = (e) => {
        if (e.key === "Enter") {
            handleSend();
        }
    };

    return (

        <div className="chat-input">

            <input
                type="text"
                placeholder="Ask anything..."
                value={text}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={loading}
            />

            <button
                onClick={handleSend}
                disabled={loading}
            >
                {loading ? "..." : "Send"}
            </button>

        </div>

    );
}

export default ChatInput;