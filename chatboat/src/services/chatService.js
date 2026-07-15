import axios from "axios";

const API = axios.create({
    baseURL: "http://127.0.0.1:8000",
    timeout: 60000,
    headers: {
        "Content-Type": "application/json",
    },
});

export const sendMessage = async (message) => {
    const response = await API.post("/chat", {
        message,
    });

    return response.data.response;
};