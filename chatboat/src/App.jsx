import { useState } from "react";

import "./App.css";

import Sidebar from "./components/Sidebar/Sidebar";
import Navbar from "./components/Navbar/Navbar";
import ChatWindow from "./components/ChatWindow/ChatWindow";
import ChatInput from "./components/ChatInput/ChatInput";

import { sendMessage } from "./services/chatService";

function App() {

    const [messages, setMessages] = useState([
        {
            id: crypto.randomUUID(),
            sender: "bot",
            message: "Hello 👋 How can I help you today?",
        },
    ]);

    const [loading, setLoading] = useState(false);

    const handleSend = async (text) => {

        if (!text.trim()) return;

        setMessages(prev => [
            ...prev,
            {
                id: crypto.randomUUID(),
                sender: "user",
                message: text,
            },
        ]);

        setLoading(true);

        try {

            const response = await sendMessage(text);

            setMessages(prev => [
                ...prev,
                {
                    id: crypto.randomUUID(),
                    sender: "bot",
                    message: response,
                },
            ]);

        } catch (error) {

            console.error(error);

            setMessages(prev => [
                ...prev,
                {
                    id: crypto.randomUUID(),
                    sender: "bot",
                    message: "Unable to contact the AI server.",
                },
            ]);

        } finally {

            setLoading(false);

        }

    };

    return (

        <div className="app">

            <Sidebar />

            <main className="chat-container">

                <Navbar />

                <ChatWindow
                    messages={messages}
                    loading={loading}
                />

                <ChatInput
                    onSend={handleSend}
                    loading={loading}
                />

            </main>

        </div>

    );

}

export default App;