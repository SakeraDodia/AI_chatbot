import "./ChatMessage.css";

import ReactMarkdown from "react-markdown";

import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";

import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";

import { FaUserCircle } from "react-icons/fa";
import { BsRobot } from "react-icons/bs";
import { MdContentCopy } from "react-icons/md";

function ChatMessage({ sender, message }) {

    const copyText = () => {

        navigator.clipboard.writeText(message);

    };

    return (

        <div className={`message-row ${sender}`}>

            <div className="avatar">

                {sender === "user"
                    ? <FaUserCircle />
                    : <BsRobot />
                }

            </div>

            <div className="message-box">

                <ReactMarkdown

                    components={{

                        code({ inline, className, children }) {

                            if (inline) {

                                return <code>{children}</code>;

                            }

                            return (

                                <SyntaxHighlighter
                                    style={oneDark}
                                    language="javascript"
                                >
                                    {String(children)}
                                </SyntaxHighlighter>

                            );

                        }

                    }}

                >

                    {message}

                </ReactMarkdown>

                {sender === "bot" && (

                    <button
                        className="copy-btn"
                        onClick={copyText}
                    >
                        <MdContentCopy />
                    </button>

                )}

            </div>

        </div>

    );

}

export default ChatMessage;