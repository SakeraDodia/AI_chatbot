import "./Sidebar.css";

function Sidebar() {

    return (

        <aside className="sidebar">

            <button className="new-chat">

                + New Chat

            </button>

            <h3>Recent Chats</h3>

            <div className="history">

                <div className="chat-item">

                    React Interview

                </div>

                <div className="chat-item">

                    AI Notes

                </div>

                <div className="chat-item">

                    Python Questions

                </div>

            </div>

        </aside>

    );

}

export default Sidebar;