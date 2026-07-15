import { useEffect, useRef } from "react";

import "./ChatWindow.css";

import ChatMessage from "../ChatMessage/ChatMessage";
import TypingIndicator from "../TypingIndicator/TypingIndicator";

function ChatWindow({ messages, loading }) {

    const bottomRef = useRef(null);
    
    useEffect(() => {

        bottomRef.current?.scrollIntoView({

            behavior: "smooth"

        });

    }, [messages, loading]);

    return (

        <section className="messages">

            {messages.map((msg, index) => (

                <ChatMessage

                    key={msg}

                    sender={msg.sender}

                    message={msg.message}

                />

            ))}

            {loading && <TypingIndicator />}

            <div ref={bottomRef}></div>

        </section>

    );

}

export default ChatWindow;