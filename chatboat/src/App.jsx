import { useState } from "react";
import axios from "axios";

import "./App.css";

import Sidebar from "./components/Sidebar/Sidebar";
import Navbar from "./components/Navbar/Navbar";
import ChatWindow from "./components/ChatWindow/ChatWindow";
import ChatInput from "./components/ChatInput/ChatInput";

function App() {

    const [messages, setMessages] = useState([
        {
            sender: "bot",
            message: "Hello 👋 How can I help you today?"
        }
    ]);

    const [loading, setLoading] = useState(false);

    const sendMessage = async (text) => {

        const userMessage = {

            sender: "user",

            message: text

        };

        setMessages((prev) => [...prev, userMessage]);

        setLoading(true);

        try {

            const res = await axios.post(
                "http://127.0.0.1:8000/chat",
                {
                    message: text
                }
            );

            const botMessage = {

                sender: "bot",

                message: res.data.response

            };

            setMessages((prev) => [...prev, botMessage]);

        } catch (err) {

            setMessages((prev) => [

                ...prev,

                {

                    sender: "bot",

                    message: "Something went wrong."

                }

            ]);

        }

        setLoading(false);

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
                    onSend={sendMessage}
                    loading={loading}
                />

            </main>

        </div>

    );

}

export default App;