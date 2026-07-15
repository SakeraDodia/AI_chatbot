import axios from "axios";

const API = axios.create({
    baseURL: "https://i57hiflwwtsc3w-8000.proxy.runpod.net/",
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